#!/usr/bin/env python3
"""
User Agent Manager - A lightweight per-user daemon for testbed control.

Listens on /queue/agent_control.<username> for commands from MCP:
- start_testbed: Start agents and workflow runner
- stop_testbed: Stop all agents
- status: Report current status

Sends periodic heartbeats so MCP can check if it's alive.
"""

import getpass
import json
import os
import signal
import subprocess
import sys
import threading
import time
import tomllib
from datetime import datetime
from pathlib import Path

import stomp
from swf_common_lib.config_utils import testbed_namespace
from swf_common_lib.rest_logging import setup_rest_logging

# Heartbeat interval in seconds
HEARTBEAT_INTERVAL = 30

# STOMP heart-beating with the broker, milliseconds each way
STOMP_HEARTBEAT_MS = 30000

# Socket timeout in seconds: bounds a connect attempt (TCP, TLS handshake, the
# wait for CONNECTED). Twice the STOMP heart-beat, so a healthy connection,
# which hears from the broker at least every heart-beat, never times out idle.
MQ_SOCKET_TIMEOUT = 2 * STOMP_HEARTBEAT_MS / 1000

# Supervisord config for agents
AGENTS_CONF = 'agents.supervisord.conf'

# Map testbed.toml agent names to supervisord program names
AGENT_PROGRAM_MAP = {
    'data': 'example-data-agent',
    'processing': 'example-processing-agent',
    'fastmon': 'example-fastmon-agent',
    'fast_processing': 'fast-processing-agent',
    'stf-data': 'stf-data-agent',
    'stf-processing': 'stf-processing-agent',
    'snakemake': 'snakemake-agent',
}


class UserAgentManager(stomp.ConnectionListener):
    """
    Lightweight agent manager for a single user.

    Manages the user's testbed agents via supervisord.
    """

    def __init__(self, testbed_dir: Path = None):
        self.username = getpass.getuser()
        self.control_queue = f'/queue/agent_control.{self.username}'
        self.testbed_dir = testbed_dir or Path(__file__).parent.parent.parent

        # ActiveMQ connection settings from environment
        self.mq_host = os.getenv('ACTIVEMQ_HOST', 'localhost')
        self.mq_port = int(os.getenv('ACTIVEMQ_PORT', 61612))
        self.mq_user = os.getenv('ACTIVEMQ_USER', 'admin')
        self.mq_password = os.getenv('ACTIVEMQ_PASSWORD', 'admin')
        self.use_ssl = os.getenv('ACTIVEMQ_USE_SSL', 'false').lower() == 'true'
        self.ssl_ca_certs = os.getenv('ACTIVEMQ_SSL_CA_CERTS', '')

        # Monitor API for heartbeats (use production monitor)
        self.monitor_url = os.getenv('SWF_MONITOR_URL', 'https://pandaserver02.sdcc.bnl.gov/swf-monitor')
        self.api_token = os.getenv('SWF_API_TOKEN')

        # Set up API session with auth token (like BaseAgent)
        import requests
        self.api = requests.Session()
        if self.api_token:
            self.api.headers.update({'Authorization': f'Token {self.api_token}'})
        self.api.verify = False  # Allow self-signed certs

        # State
        self.running = True
        self.last_heartbeat = None
        self.agents_running = False
        self.mq_connected = False  # True only while subscribed to the control queue; read via _mq_ok()
        self._connect_thread = None  # the one connect attempt in flight, if any
        self.namespace = None  # Set when config is loaded
        self.config = None  # Current testbed config

        # Set up REST logging (must be before anything that uses self.logger)
        self.instance_name = f'agent-manager-{self.username}'
        base_url = os.getenv('SWF_MONITOR_HTTP_URL', 'http://localhost:8002')
        self.logger = setup_rest_logging('agent_manager', self.instance_name, base_url)

        # Auto-load config from SWF_TESTBED_CONFIG env var on startup
        env_config = os.getenv('SWF_TESTBED_CONFIG')
        if env_config:
            self.load_config(env_config)

        self.conn = self._new_connection()

        # Signal handling
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGUSR1, self._sigusr1_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"\nReceived signal {signum}, shutting down...")
        self.running = False

    def _sigusr1_handler(self, signum, frame):
        """SIGUSR1 triggers immediate heartbeat refresh."""
        self.send_heartbeat()

    def _new_connection(self):
        """Build a STOMP connection with this manager as its listener."""
        # Matching BaseAgent configuration
        conn = stomp.Connection(
            host_and_ports=[(self.mq_host, self.mq_port)],
            vhost=self.mq_host,
            try_loopback_connect=False,
            heartbeats=(STOMP_HEARTBEAT_MS, STOMP_HEARTBEAT_MS),
            auto_content_length=False,
            timeout=MQ_SOCKET_TIMEOUT
        )

        # Configure SSL if enabled
        if self.use_ssl and self.ssl_ca_certs:
            import ssl
            conn.transport.set_ssl(
                for_hosts=[(self.mq_host, self.mq_port)],
                ca_certs=self.ssl_ca_certs,
                ssl_version=ssl.PROTOCOL_TLS_CLIENT
            )

        conn.set_listener('', self)
        return conn

    def connect(self):
        """Connect to ActiveMQ and subscribe to control queue."""
        self.logger.info(f"Connecting to ActiveMQ at {self.mq_host}:{self.mq_port}...")
        self.conn.connect(self.mq_user, self.mq_password, wait=True)

        self.logger.info(f"Subscribing to {self.control_queue}...")
        self.conn.subscribe(destination=self.control_queue, id='control', ack='auto')
        self.mq_connected = True

        self.logger.info(f"User Agent Manager ready for {self.username}")

    def _mq_ok(self):
        """Subscribed and the transport still up.

        A disconnect that lands between SUBSCRIBE and the flag being set is
        overwritten by it; checking the transport here clears such a stale
        flag, so the main loop reconnects instead of trusting a dead connection.
        """
        if self.mq_connected and not self.conn.is_connected():
            self.mq_connected = False
        return self.mq_connected

    def _start_reconnect(self):
        """Start a connect attempt on its own thread unless one is in flight.

        Off the main loop, so heartbeats keep flowing while a connect stalls;
        never two attempts at once.
        """
        if self._connect_thread is not None and self._connect_thread.is_alive():
            return
        self._connect_thread = threading.Thread(
            target=self._reconnect, name='mq-reconnect', daemon=True)
        self._connect_thread.start()

    def _reconnect(self):
        """Connect to ActiveMQ and subscribe on a fresh connection; one attempt.

        Reconnecting the old connection races its exiting receiver thread (bad
        file descriptor, or a CONNECT that never completes), so the old one is
        detached first, keeping its late disconnect event from being ours. The
        socket timeout (MQ_SOCKET_TIMEOUT) bounds a stalled attempt.
        """
        try:
            old = self.conn
            if old.get_listener('') is not None:
                old.remove_listener('')
            try:
                if old.is_connected():
                    old.disconnect()
            except Exception as e:
                self.logger.warning(f"Closing old ActiveMQ connection: {e}")
            self.conn = self._new_connection()
            self.connect()
            self.logger.info("Connected to ActiveMQ")
        except Exception as e:
            self.logger.error(f"ActiveMQ connect failed, retrying in {HEARTBEAT_INTERVAL}s: {e!r}")

    def disconnect(self):
        """Disconnect from ActiveMQ."""
        if self.conn.is_connected():
            self.conn.disconnect()

    def on_message(self, frame):
        """Handle incoming control messages."""
        try:
            message = json.loads(frame.body)
            command = message.get('command')

            self.logger.info(f"Received command: {command}")

            if command == 'start_testbed':
                config_name = message.get('config_name')
                if not self.handle_start_testbed(config_name):
                    self.logger.error(f"start_testbed FAILED (config: {config_name or 'default'})")
            elif command == 'stop_testbed':
                if not self.handle_stop_testbed():
                    self.logger.error("stop_testbed FAILED")
            elif command == 'restart':
                self.handle_restart()
            elif command == 'status':
                self.handle_status(message.get('reply_to'))
            elif command == 'ping':
                self.handle_ping(message.get('reply_to'))
            else:
                self.logger.info(f"Unknown command: {command}")

        except Exception as e:
            self.logger.error(f"Error processing message: {e}")

    def on_error(self, frame):
        """Handle connection errors."""
        self.logger.error(f"STOMP error: {frame.body}")

    def on_disconnected(self):
        """Handle disconnection. The main loop reconnects; this only records it."""
        self.mq_connected = False
        if self.running:
            self.logger.error("Disconnected from ActiveMQ; reconnecting from the main loop")

    def load_config(self, config_name: str = None) -> dict:
        """Load testbed config and update namespace.

        Args:
            config_name: Config file name (default: from SWF_TESTBED_CONFIG env var,
                         or workflows/testbed.toml). Can be just name (looked up
                         in workflows/) or relative path.

        Returns:
            Parsed config dict
        """
        if config_name is None:
            config_name = os.getenv('SWF_TESTBED_CONFIG', 'workflows/testbed.toml')

        if '/' in config_name:
            config_path = self.testbed_dir / config_name
        else:
            if not config_name.endswith('.toml'):
                config_name = f'{config_name}.toml'
            config_path = self.testbed_dir / 'workflows' / config_name

        if not config_path.exists():
            self.logger.error(f"Config not found: {config_path}")
            return {}

        self.logger.info(f"Loading config: {config_path}")
        with open(config_path, 'rb') as f:
            self.config = tomllib.load(f)

        # Update namespace from config (unset: the user's own name)
        self.namespace = testbed_namespace(self.config)
        self.logger.info(f"Namespace: {self.namespace}")

        return self.config

    def get_enabled_agents(self) -> list:
        """Get list of supervisord program names for enabled agents."""
        if not self.config:
            return []

        agents_config = self.config.get('agents', {})
        enabled = []

        for agent_name, agent_conf in agents_config.items():
            if agent_conf.get('enabled', False):
                program_name = AGENT_PROGRAM_MAP.get(agent_name)
                if program_name:
                    enabled.append(program_name)
                else:
                    self.logger.warning(f"Unknown agent '{agent_name}' - no program mapping")

        return enabled

    def handle_start_testbed(self, config_name: str = None):
        """Start the testbed agents and workflow runner.

        Refuses to start if agents are already running. User must call
        stop_testbed first to ensure clean slate.
        """
        self.logger.info(f"Starting testbed (config: {config_name or 'current'})...")

        # Load config if specified, otherwise use already-loaded config
        if config_name:
            self.load_config(config_name)
        elif not self.config:
            self.load_config()

        # Check if any agents are already running - refuse if so
        # Do this BEFORE restarting supervisord
        running_agents = self._get_running_agents()
        if running_agents:
            self.logger.error(
                f"Cannot start: agents already running: {running_agents}. "
                "Run stop_testbed first to ensure clean slate."
            )
            return False

        # Restart supervisord to pick up current env vars and config
        if not self._restart_supervisord():
            self.logger.error("Failed to restart supervisord")
            return False

        # Start workflow runner
        if not self._start_program('workflow-runner'):
            self.logger.error("Failed to start workflow-runner")
            return False

        # Start enabled agents from config
        enabled_agents = self.get_enabled_agents()
        if not enabled_agents:
            self.logger.warning("No agents enabled in config")

        failed = []
        for agent in enabled_agents:
            if not self._start_program(agent):
                failed.append(agent)

        if failed:
            self.logger.error(f"Failed to start agents: {failed}")
            return False

        self.agents_running = True
        self.logger.info("Testbed started")
        return True

    def handle_stop_testbed(self):
        """Stop all testbed agents."""
        self.logger.info("Stopping testbed...")
        supervisorctl = self._get_venv_bin('supervisorctl')

        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'stop', 'all'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode not in [0, 4]:  # 4 = can't connect (already stopped)
            self.logger.error(f"Error stopping testbed: {result.stderr}")
            return False

        self.agents_running = False
        self.logger.info("Testbed stopped")
        return True

    def handle_restart(self):
        """Restart the agent manager with fresh code."""
        self.logger.info("Restarting agent manager...")
        self.handle_stop_testbed()

        # Spawn new agent manager process
        testbed = self._get_venv_bin('testbed')
        subprocess.Popen(
            ['nohup', testbed, 'agent-manager'],
            stdout=open('/tmp/agent-manager.log', 'a'),
            stderr=subprocess.STDOUT,
            cwd=self.testbed_dir,
            start_new_session=True
        )

        self.logger.info("New agent manager spawned, exiting")
        # Clean disconnect before exit
        self.running = False
        try:
            self.disconnect()
        except Exception:
            pass
        os._exit(0)

    def handle_status(self, reply_to: str = None):
        """Get status of testbed agents."""
        supervisorctl = self._get_venv_bin('supervisorctl')
        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        status = {
            'username': self.username,
            'agents_running': self.agents_running,
            'supervisord_status': result.stdout,
            'timestamp': datetime.now().isoformat()
        }

        if reply_to:
            self.conn.send(destination=reply_to, body=json.dumps(status))

        return status

    def handle_ping(self, reply_to: str = None):
        """Respond to ping (liveness check)."""
        response = {
            'status': 'alive',
            'username': self.username,
            'timestamp': datetime.now().isoformat()
        }

        if reply_to:
            self.conn.send(destination=reply_to, body=json.dumps(response))

        return response

    def _get_venv_bin(self, cmd: str) -> str:
        """Get full path to command in venv bin directory."""
        venv_bin = self.testbed_dir / '.venv' / 'bin' / cmd
        if venv_bin.exists():
            return str(venv_bin)
        # Fallback to bare command (may work if venv is activated)
        return cmd

    def _ensure_supervisord(self) -> bool:
        """Start supervisord if not running."""
        conf_path = self.testbed_dir / AGENTS_CONF
        supervisorctl = self._get_venv_bin('supervisorctl')
        supervisord = self._get_venv_bin('supervisord')

        if not conf_path.exists():
            self.logger.error(f"{AGENTS_CONF} not found in {self.testbed_dir}")
            return False

        # Check if already running
        result = subprocess.run(
            [supervisorctl, '-c', str(conf_path), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode == 4:  # Can't connect - not running
            self.logger.info("Starting supervisord...")
            start_result = subprocess.run(
                [supervisord, '-c', str(conf_path)],
                capture_output=True,
                text=True,
                cwd=self.testbed_dir
            )
            if start_result.returncode != 0:
                self.logger.error(f"Error starting supervisord: {start_result.stderr}")
                return False
            time.sleep(1)

        return True

    def _restart_supervisord(self) -> bool:
        """Restart supervisord to pick up current environment and config.

        Always restarts to ensure fresh env vars (like SWF_TESTBED_CONFIG) are available.
        Called after verifying no agents are running.
        """
        conf_path = self.testbed_dir / AGENTS_CONF
        supervisorctl = self._get_venv_bin('supervisorctl')
        supervisord = self._get_venv_bin('supervisord')

        if not conf_path.exists():
            self.logger.error(f"{AGENTS_CONF} not found in {self.testbed_dir}")
            return False

        # Check if supervisord is running
        result = subprocess.run(
            [supervisorctl, '-c', str(conf_path), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode != 4:  # Connected - shutdown first
            self.logger.info("Restarting supervisord to pick up current environment...")
            subprocess.run(
                [supervisorctl, '-c', str(conf_path), 'shutdown'],
                capture_output=True,
                cwd=self.testbed_dir
            )
            time.sleep(1)

        # Start fresh
        self.logger.info("Starting supervisord...")
        start_result = subprocess.run(
            [supervisord, '-c', str(conf_path)],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if start_result.returncode != 0:
            self.logger.error(f"Error starting supervisord: {start_result.stderr}")
            return False

        time.sleep(1)

        # Verify supervisord is actually responding
        verify = subprocess.run(
            [supervisorctl, '-c', str(conf_path), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )
        if verify.returncode == 4:
            self.logger.error(
                f"Supervisord started (exit 0) but not responding. "
                f"stderr: {start_result.stderr.strip()}"
            )
            return False

        return True

    def _start_program(self, program_name: str) -> bool:
        """Start a supervisord program."""
        supervisorctl = self._get_venv_bin('supervisorctl')
        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'start', program_name],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode == 0 or 'already started' in result.stdout.lower():
            self.logger.info(f"  {program_name}: started")
            return True
        else:
            self.logger.error(f"{program_name}: failed - {result.stderr.strip()}")
            return False

    def _get_running_agents(self) -> list:
        """Get list of currently running agent program names."""
        supervisorctl = self._get_venv_bin('supervisorctl')
        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode == 4:  # Can't connect - supervisord not running
            return []

        running = []
        for line in result.stdout.strip().split('\n'):
            if 'RUNNING' in line:
                # Line format: "program-name   RUNNING   pid 12345, uptime 0:00:05"
                program_name = line.split()[0]
                running.append(program_name)

        return running

    def _reread_supervisord_config(self) -> bool:
        """Reread supervisord config to pick up changes."""
        supervisorctl = self._get_venv_bin('supervisorctl')
        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'reread'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode == 0:
            if result.stdout.strip():
                self.logger.info(f"Config changes detected: {result.stdout.strip()}")
            return True
        else:
            self.logger.warning(f"Config reread failed: {result.stderr.strip()}")
            return False

    def _check_supervisord_health(self) -> dict:
        """Verify supervisord health: responding, genuinely idle, or zombie."""
        supervisorctl = self._get_venv_bin('supervisorctl')
        result = subprocess.run(
            [supervisorctl, '-c', str(self.testbed_dir / AGENTS_CONF), 'status'],
            capture_output=True,
            text=True,
            cwd=self.testbed_dir
        )

        if result.returncode == 4:
            # Not responding — check for a zombie process of this user's own;
            # other users' testbed supervisords on a shared host are not ours
            try:
                check = subprocess.run(
                    ['pgrep', '-u', str(os.getuid()), '-f', f'supervisord.*{AGENTS_CONF}'],
                    capture_output=True, text=True
                )
                if check.returncode == 0 and check.stdout.strip():
                    pid = check.stdout.strip().split()[0]
                    return {'healthy': False, 'error': f'not responding but stale process exists (PID {pid})'}
                if check.returncode > 1:
                    self.logger.error(f"Stale supervisord check failed: pgrep exit {check.returncode}: {check.stderr.strip()}")
            except OSError as e:
                self.logger.error(f"Stale supervisord check failed: {e}")
            return {'healthy': True, 'state': 'idle'}

        running = [
            line.split()[0] for line in result.stdout.strip().split('\n')
            if 'RUNNING' in line
        ]
        return {'healthy': True, 'state': 'running', 'running_agents': running}

    def send_heartbeat(self):
        """Send heartbeat to monitor API (using authenticated session like BaseAgent)."""
        try:
            sv_health = self._check_supervisord_health()

            desc_parts = [f'Agent manager for {self.username}']
            if self.namespace:
                desc_parts.append(f'namespace: {self.namespace}')
            mq_ok = self._mq_ok()
            desc_parts.append(f"MQ: {'connected' if mq_ok else 'disconnected'}")

            if sv_health['healthy']:
                status = 'OK' if mq_ok else 'WARNING'
                state = sv_health.get('state', 'running')
                desc_parts.append(f"supervisord: {state}")
            else:
                status = 'ERROR'
                desc_parts.append(f"supervisord: {sv_health['error']}")
                self.logger.error(f"Supervisord health check failed: {sv_health['error']}")

            data = {
                'instance_name': f'agent-manager-{self.username}',
                'agent_type': 'agent_manager',
                'status': status,
                'operational_state': 'READY',
                'namespace': self.namespace,
                'pid': os.getpid(),
                'hostname': os.uname().nodename,
                'description': '. '.join(desc_parts),
                'mq_connected': mq_ok,
                'metadata': {
                    'supervisord_healthy': sv_health['healthy'],
                    'agents_running': bool(sv_health.get('running_agents')),
                },
            }

            response = self.api.post(
                f"{self.monitor_url}/api/systemagents/heartbeat/",
                json=data,
                timeout=5,
            )

            if response.ok:
                self.last_heartbeat = datetime.now()

        except Exception as e:
            self.logger.error(f"Heartbeat failed: {e}")

    def run(self):
        """Main run loop."""
        self._start_reconnect()

        # Send immediate heartbeat so MCP can detect us quickly
        self.send_heartbeat()
        last_heartbeat_time = time.time()

        self.logger.info(f"Listening for commands on {self.control_queue}")
        self.logger.info("Press Ctrl+C to stop")

        while self.running:
            try:
                # Send periodic heartbeat
                now = time.time()
                if now - last_heartbeat_time >= HEARTBEAT_INTERVAL:
                    if not self._mq_ok():
                        self._start_reconnect()
                    self.send_heartbeat()
                    last_heartbeat_time = now

                time.sleep(1)

            except KeyboardInterrupt:
                break

        self.logger.info("Shutting down...")
        self._send_exit_heartbeat()
        self.disconnect()

    def _send_exit_heartbeat(self):
        """Send final heartbeat marking this agent as EXITED."""
        try:
            data = {
                'instance_name': f'agent-manager-{self.username}',
                'agent_type': 'agent_manager',
                'status': 'EXITED',
                'operational_state': 'EXITED',
                'namespace': self.namespace,
                'pid': os.getpid(),
                'hostname': os.uname().nodename,
                'description': f'Agent manager for {self.username}. Shut down.',
            }
            self.api.post(
                f"{self.monitor_url}/api/systemagents/heartbeat/",
                json=data,
                timeout=5,
            )
            self.logger.info("Exit heartbeat sent")
        except Exception as e:
            self.logger.error(f"Failed to send exit heartbeat: {e}")


def main():
    """Entry point."""
    # Load environment
    from pathlib import Path
    env_file = Path.home() / '.env'
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    if line.startswith('export '):
                        line = line[7:]
                    key, value = line.split('=', 1)
                    os.environ[key] = value.strip('"\'')

    manager = UserAgentManager()
    manager.run()


if __name__ == '__main__':
    main()
