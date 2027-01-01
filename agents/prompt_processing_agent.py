import os, time, json, re, logging, threading, shutil
from datetime import datetime
from pandaclient import PrunScript, panda_api
from swf_common_lib.base_agent import BaseAgent
from swf_common_lib.rest_logging import RestLogHandler
from swf_agent_lib.config_helpers import (
    DecisionDatasetNamingMixin,
    PromptProcessingConfigMixin,
    merge_prompt_processing_config,
)

from swf_agent_lib.prompt_processing_polling import PromptProcessingPollingMixin
from swf_testbed_decision_box.models import Decision, FileDID

logger = logging.getLogger(__name__)

#################################################################################
class PROCESSING(
    PromptProcessingPollingMixin,
    PromptProcessingConfigMixin,
    DecisionDatasetNamingMixin,
    BaseAgent,
):
    ''' The PROCESSING class is the main task management class.
        It receives MW messages from the DAQ simulator and handles them.
        Main functionality is to manage PanDA tasks for the testbed.
    '''

    def __init__(self, config_path=None, verbose=False, test=False):
        super().__init__(agent_type='PROCESSING', subscription_queue='/topic/epictopic',
                         debug=verbose, config_path=config_path)

        self.verbose      = verbose
        if self.verbose:
            self.logger.setLevel(logging.DEBUG)
            logger.setLevel(logging.DEBUG)
        # Limit monitor traffic while retaining DEBUG output via the root console handler.
        for handler in self.logger.handlers:
            if isinstance(handler, RestLogHandler):
                handler.setLevel(logging.INFO)
        self.test         = test
        self.run_id       = None  # Current run number
        self.inDS         = None  # Input dataset name
        self.outDS        = None  # Output dataset name
        self.panda_status = {}    # PanDA submission status

        self.active_processing = {}  # Track files being processed
        self.processing_stats = {'total_processed': 0, 'failed_count': 0}
        self.prun_lock = threading.Lock()
        self.data_ready_lock = threading.Lock()
        self.prun_work_root = os.getcwd()
        self.prun_payload_script = os.path.join(self.prun_work_root, "payload.sh")
        prompt_config = self._load_prompt_processing_config()
        self._initialize_processed_stf_polling(**self._panda_polling_settings(prompt_config))
        self.background_stf_ready = self._config_bool(
            prompt_config,
            "background_stf_ready",
            "SWF_PROMPT_PROCESSING_BACKGROUND",
            False,
        )
        self.panda_vo = os.getenv(
            "SWF_PANDA_VO",
            str(prompt_config.get("panda_vo", "epic")),
        ).strip()
        self.payload_script = os.getenv(
            "SWF_PROMPT_PROCESSING_PAYLOAD_SCRIPT",
            str(prompt_config.get("payload_script", "scripts/dummy_stf_processing.sh")),
        ).strip()
        self.payload_container = os.getenv(
            "SWF_PROMPT_PROCESSING_CONTAINER_IMAGE",
            str(prompt_config.get("payload_container", "")),
        ).strip()
        try:
            self.panda_memory = int(os.getenv(
                "SWF_PROMPT_PROCESSING_MEMORY",
                str(prompt_config.get("panda_memory", 0)),
            ))
        except ValueError:
            self.panda_memory = 0
        self.panda_outputs = os.getenv(
            "SWF_PROMPT_PROCESSING_OUTPUTS",
            str(prompt_config.get("panda_outputs", "myout.txt")),
        ).strip()
        self.non_decision_box_site = os.getenv(
            "SWF_NON_DECISION_BOX_SITE",
            str(prompt_config.get("non_decision_box_site", "E1_BNL")),
        ).strip()
        self.decision_box_enabled = self._config_bool(
            prompt_config,
            "decision_box_enabled",
            "SWF_DECISION_BOX_ENABLED",
            False,
        )
        self.decision_box_sites = self._config_list(
            prompt_config,
            "decision_box_sites",
            "SWF_DECISION_BOX_SITES",
            ["E1_BNL", "E1_JLAB"],
        )
        self.decision_box_rucio_scope = os.getenv(
            "SWF_DECISION_BOX_RUCIO_SCOPE",
            str(prompt_config.get("decision_box_rucio_scope", "group.daq")),
        ).strip()
        self.decision_box_site_dataset_template = os.getenv(
            "SWF_DECISION_BOX_SITE_DATASET_TEMPLATE",
            str(prompt_config.get("decision_box_site_dataset_template", "")),
        ).strip() or None

        if self.verbose:
            self.logger.debug(f'Initialized the PROCESSING class, test mode is {self.test}')


    def _decision_box_context_for_run(self, run_id):
        return self.active_processing.get(str(run_id)) or self.panda_status.get(str(run_id)) or {}


    def _safe_path_component(self, value):
        """Return a filesystem-safe token for generated prun work directories."""
        token = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value or "unknown")).strip("._")
        return token or "unknown"


    def _prepare_prun_workdir(self, run_number, site_name):
        """Create an isolated minimal work directory for one prun sandbox."""
        run_token = self._safe_path_component(run_number)
        site_token = self._safe_path_component(site_name)
        unique_token = f"{time.time_ns()}-{threading.get_ident()}"
        workdir = os.path.join(
            self.prun_work_root,
            "prun-submissions",
            f"run-{run_token}-{site_token}-{unique_token}",
        )
        os.makedirs(workdir, exist_ok=False)
        if os.path.exists(self.prun_payload_script):
            shutil.copy2(self.prun_payload_script, os.path.join(workdir, "payload.sh"))
        else:
            self.logger.warning(
                f"Payload script {self.prun_payload_script} does not exist; prun sandbox may be incomplete",
                extra=self._log_extra(run_id=run_number),
            )
        return workdir


    def _build_prun_params(self, prun_args, run_number=None, site_name=None):
        """Run PrunScript.main from an isolated directory.

        PrunScript changes the process cwd while creating the sandbox, so this
        section is serialized even when stf_ready handlers run in background.
        """
        workdir = self._prepare_prun_workdir(run_number, site_name)
        with self.prun_lock:
            previous_cwd = os.getcwd()
            try:
                os.chdir(workdir)
                return PrunScript.main(True, prun_args)
            finally:
                os.chdir(previous_cwd)

    # ---
    def _prun_args(self, in_ds, out_ds, site):
        """Build the prun argument list for a prompt-processing task.

        Single source for both the decision-box and non-decision-box
        submission paths. The payload knobs (script, container image,
        memory, outputs) come from [prompt_processing] config / their
        SWF_PROMPT_PROCESSING_* environment overrides.
        """
        args = [
            "--exec", "./payload.sh %IN",
            "--inDS", in_ds,
            "--outDS", out_ds,
            "--nJobs", "1",
            "--vo", self.panda_vo,
            "--site", site,
            "--prodSourceLabel", "test",
            "--workingGroup", "EIC",
        ]
        if self.payload_container:
            args += ["--containerImage", self.payload_container]
        if self.panda_memory > 0:
            args += ["--memory", str(self.panda_memory)]
        args += [
            "--noBuild",
            "--expertOnly_skipScout",
            "--outputs", self.panda_outputs,
        ]
        return args

    # ---
    def test_panda(self, inDS, outDS, output):
        '''
        Simple test of PanDA submission with given input and output datasets,
        essentailly static.
        '''
        # Construct the full list of arguments for PrunScript.main
        # I/O datasets examples: inDS="group.daq:swf.101871.run", outDS="user.potekhin.test1"
        # Note there is only one name of the payload, which gets overwritten each time if needed
        # in the driver script.
        
        prun_args = [
        "--exec",   "./payload.sh",
        "--inDS",   inDS,
        "--outDS",  outDS,
        "--nJobs",  "1",
        "--vo",     self.panda_vo,
        "--site",   "E1_BNL",
        "--prodSourceLabel",    "test",
        "--workingGroup",       "EIC",
        "--noBuild",
        "--expertOnly_skipScout",
        "--outputs", output
        ]

        #  Call PrunScript.main to get the task parameters dictionary
        try:
            params = self._build_prun_params(prun_args, self.run_id, "test")
        except Exception as e:
            self.logger.error(f'PRUN CRITICAL: - {str(e)}')
            return None

        # Important: to process input files as they are added to the dataset
        params['runUntilClosed'] = False # for testing, set to False
        #params['taskType'] = "stfprocessing"

        status, msg = self.panda_submit_task(params)
        self.panda_status[self.run_id] = {'status': status, 'message': msg}

        return None
   

    # ---
    def name_current_datasets(self):
        self.inDS   = f'''swf.{self.run_id}.run'''          # INput dataset name based on the run number
        self.outDS  = f'''swf.{self.run_id}.processed'''    # Output dataset
        
        if self.verbose:
            self.logger.debug(f'Named datasets for run {self.run_id}')
            self.logger.debug(f'inDS: {self.inDS}')
            self.logger.debug(f'outDS: {self.outDS}')


    # ---
    def panda_submit_task(self, params):
        if self.verbose:
            self.logger.debug('PANDA PARAMS')
            for k in params.keys():
                v = params[k]
                self.logger.debug(f'{k:<20}: {v}')
            self.logger.debug('********************')

        # Get the PanDA API client
        if self.verbose:
            self.logger.debug('Getting PanDA API client...')
        my_api = panda_api.get_api()

        # Submit the task
        # print(f"Submitting task to PanDA with output dataset: {outDS} ...")
        status, result_tuple = my_api.submit_task(params)

        # Check the submission status
        if status == 0:
            self.logger.debug(str(result_tuple))
        else:
            self.logger.error(f'Task submission failed. Status: {status}, Message: {result_tuple}')

        return status, result_tuple


    def _extract_panda_task_id(self, submit_result):
        """Return jediTaskID from common PanDA submission result shapes."""
        if isinstance(submit_result, (list, tuple)):
            for item in reversed(submit_result):
                task_id = self._extract_panda_task_id(item)
                if task_id:
                    return task_id
        elif isinstance(submit_result, dict):
            for key in ("jediTaskID", "jeditaskid", "taskID", "task_id"):
                if submit_result.get(key):
                    return str(submit_result[key])
        elif submit_result is not None:
            match = re.search(r"(?:jediTaskID|task[_ ]?id)\D+(\d+)", str(submit_result), re.IGNORECASE)
            if match:
                return match.group(1)
        return None


    def _output_dataset_did(self, run_number):
        username = os.getenv('PANDA_NICKNAME', os.getenv('USER', 'unknown'))
        return f"user.{username}.swf.{run_number}.processed"


    def _output_dataset_did_for_site(self, run_number, site_name, output_suffix=None):
        output_dataset = f"{self._output_dataset_did(run_number)}.{site_name}"
        if output_suffix:
            safe_suffix = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(output_suffix).strip())
            if safe_suffix:
                output_dataset = f"{output_dataset}.{safe_suffix}"
        return output_dataset


    def _decision_from_stf_file(self, run_number, stf_file):
        """Read the data-agent decision from an STF monitor row."""
        metadata = stf_file.get("metadata") or {}
        file_did_value = metadata.get("decision_box_file_did")
        site_datasets = tuple(metadata.get("decision_box_site_datasets") or ())
        if not file_did_value or not site_datasets:
            return None
        try:
            file_did = FileDID.parse(file_did_value, default_scope=self.decision_box_rucio_scope)
        except ValueError:
            return None
        run_dataset = self._run_dataset_did(run_number)
        return Decision(
            run_dataset=run_dataset,
            full_dataset=run_dataset,
            file_did=file_did,
            site_datasets=site_datasets,
            reason=metadata.get("decision_box_reason", "data-agent decision"),
        )


    def _decision_from_filename(self, run_number, filename, execution_id=None):
        stf_file = self._monitor_stf_file_by_filename(
            filename,
            run_number=run_number,
            execution_id=execution_id,
        )
        if not stf_file:
            return None
        return self._decision_from_stf_file(run_number, stf_file)


    def run(self):
        """Recover unfinished polling state before entering the normal MQ loop."""
        try:
            recovered = self.recover_active_panda_polling()
            self.logger.info(
                f"Recovered {recovered} active PanDA polling run(s)",
                extra=self._log_extra()
            )
        except Exception as e:
            self.logger.warning(
                f"Failed to recover active PanDA polling state: {e}",
                extra=self._log_extra()
            )
        try:
            return super().run()
        finally:
            self.stop_processed_stf_polling()


    # ---
    def on_message(self, msg):
        """
        Handles incoming messages.
        """

        try:
            message_data = json.loads(msg.body)

            # Capture execution and run IDs if provided, preserving existing context
            exec_id = message_data.get("execution_id")
            if exec_id:
                self.current_execution_id = exec_id

            run_id = message_data.get("run_id")
            if run_id:
                self.current_run_id = run_id

            msg_type = message_data.get("msg_type")
            msg_namespace = message_data.get("namespace")
             
            if msg_namespace == self.namespace:
                if msg_type == 'stf_ready':
                    if self.background_stf_ready:
                        run_key = str(message_data.get("run_id") or "unknown")
                        site_key = str(message_data.get("site") or "all-sites")
                        self.run_in_background(
                            self.handle_data_ready,
                            dict(message_data),
                            label=f"stf_ready run={run_key} site={site_key}",
                        )
                    else:
                        self.handle_data_ready(message_data)
                elif msg_type == 'stf_gen':
                    self.handle_stf_gen(message_data)
                elif msg_type == 'run_imminent':
                    self.handle_run_imminent(message_data)
                elif msg_type == 'start_run':
                    self.handle_start_run(message_data)
                elif msg_type == 'end_run':
                    self.handle_end_run(message_data)
                else:
                    logger.debug(f'Ignoring unknown message type {msg_type}')
            else:
                logger.debug(f'Ignoring other namespaces {msg_namespace}')
        except Exception as e:
            self.logger.error(f'CRITICAL: Message processing failed - {str(e)}')


    # ---
    def handle_data_ready(self, message_data):
        """Serialize data_ready handling while keeping MQ callbacks responsive."""
        with self.data_ready_lock:
            return self._handle_data_ready(message_data)


    def _handle_data_ready(self, message_data):
        """Handle data_ready message"""
        
        run_id = message_data.get('run_id')
        
        logger.debug(f'MQ: data ready for run {run_id}')
        
        self.run_id = str(run_id)
        self.name_current_datasets()
        username = os.getenv('PANDA_NICKNAME', os.getenv('USER', 'unknown'))
        decision_box_enabled = self._decision_box_enabled_for_message(message_data, run_id=self.run_id)
        non_decision_box_site = self._non_decision_box_site_for_message(message_data, run_id=self.run_id)

        if decision_box_enabled:
            task_info = self.active_processing.get(self.run_id) or self.panda_status.get(self.run_id) or {}
            site_tasks = dict(task_info.get("site_tasks") or {})
            requested_site = message_data.get("site")
            requested_sites = [requested_site] if requested_site else list(self.decision_box_sites)
            primary_task_id = task_info.get("task_id")
            primary_status = task_info.get("status")
            primary_msg = task_info.get("message")

            for site_name in requested_sites:
                if site_name not in self.decision_box_sites:
                    self.logger.warning(
                        f"Ignoring stf_ready for unknown decision-box site {site_name}",
                        extra=self._log_extra(run_id=self.run_id, execution_id=message_data.get("execution_id"))
                    )
                    continue
                force_resubmit = self._message_bool(message_data, "force_resubmit", False)
                if not force_resubmit and site_name in site_tasks and site_tasks[site_name].get("task_id"):
                    self.logger.info(
                        f"PanDA task for {site_name} already exists for run {self.run_id}; skipping duplicate stf_ready",
                        extra=self._log_extra(run_id=self.run_id, panda_task_id=site_tasks[site_name].get("task_id"))
                    )
                    continue
                input_dataset = message_data.get("input_dataset") or self._input_dataset_did_for_site(self.run_id, site_name)
                output_dataset = self._output_dataset_did_for_site(
                    self.run_id,
                    site_name,
                    output_suffix=message_data.get("output_suffix"),
                )
                prun_args = self._prun_args(input_dataset, output_dataset, site_name)
                try:
                    params = self._build_prun_params(prun_args, self.run_id, site_name)
                except Exception as e:
                    self.logger.error(f'PRUN CRITICAL for site {site_name}: - {str(e)}')
                    site_tasks[site_name] = {
                        "site": site_name,
                        "task_id": None,
                        "status": 1,
                        "message": f"PRUN parameter build failed: {e}",
                        "input_dataset": input_dataset,
                        "output_dataset": output_dataset,
                    }
                    if primary_status is None:
                        primary_status = 1
                        primary_msg = site_tasks[site_name]["message"]
                    continue

                params['runUntilClosed'] = True
                params['processingType'] = "stfprocessing"
                params['nFilesPerJob'] = 1
                params['nChunksToWait'] = 1

                status, msg = self.panda_submit_task(params)
                panda_task_id = self._extract_panda_task_id(msg)
                site_tasks[site_name] = {
                    "site": site_name,
                    "task_id": panda_task_id,
                    "status": status,
                    "message": msg,
                    "input_dataset": input_dataset,
                    "output_dataset": output_dataset,
                }
                if primary_task_id is None:
                    primary_task_id = panda_task_id
                    primary_status = status
                    primary_msg = msg
                if status == 0 and panda_task_id:
                    self.start_processed_stf_polling(
                        self.run_id,
                        panda_task_id,
                        execution_id=message_data.get("execution_id"),
                        site_name=site_name,
                        input_dataset=input_dataset,
                        output_dataset=output_dataset,
                        decision_box_enabled=True,
                    )
                else:
                    self.logger.error(
                        f"PanDA task submission for {site_name} did not return a usable task ID. status:{status}, message:{msg}",
                        extra=self._log_extra(run_id=self.run_id)
                    )

            self.panda_status[self.run_id] = {
                'status': primary_status,
                'message': primary_msg,
                'task_id': primary_task_id,
                'site_tasks': site_tasks,
                "decision_box_enabled": True,
                "non_decision_box_site": non_decision_box_site,
            }
            self.active_processing[self.run_id] = {
                "task_id": primary_task_id,
                "site_tasks": site_tasks,
                "started_at": datetime.now(),
                "input_dataset": self._run_dataset_did(self.run_id),
                "site_input_datasets": {site: info["input_dataset"] for site, info in site_tasks.items()},
                "site_output_datasets": {site: info["output_dataset"] for site, info in site_tasks.items()},
                "execution_id": message_data.get("execution_id"),
                "decision_box_enabled": True,
                "non_decision_box_site": non_decision_box_site,
            }
            decided = 0
            marked = 0
            for stf_file in self._monitor_stf_files_for_run(self.run_id):
                filename = stf_file.get("stf_filename")
                if not filename:
                    continue
                decision = self._decision_from_stf_file(self.run_id, stf_file)
                if decision:
                    decided += 1
                    marked += self.mark_stf_processing_for_decision(
                        filename,
                        self.run_id,
                        decision,
                        site_tasks,
                        execution_id=message_data.get("execution_id"),
                    )
            self.logger.info(
                f"Decision-box PanDA tasks submitted for run {self.run_id}: {site_tasks}; "
                f"read {decided} existing data-agent decisions and marked {marked} site-task claims",
                extra=self._log_extra(run_id=self.run_id, panda_task_id=primary_task_id)
            )
            return None

        #  Construct the full list of arguments for PrunScript.main
        prun_args = self._prun_args(
            f"group.daq:{self.inDS}", f"user.{username}.{self.outDS}", non_decision_box_site
        )
        #  Call PrunScript.main to get the task parameters dictionary
        try:
            params = self._build_prun_params(prun_args, self.run_id, non_decision_box_site)
        except Exception as e:
            self.logger.error(f'PRUN CRITICAL: - {str(e)}')
            return None

        # to process input files as they are added to the dataset
        params['runUntilClosed'] = True
        params['processingType'] = "stfprocessing"

        status, msg = self.panda_submit_task(params)
        panda_task_id = self._extract_panda_task_id(msg)
        self.panda_status[self.run_id] = {
            'status': status,
            'message': msg,
            'task_id': panda_task_id,
            "input_dataset": f"group.daq:{self.inDS}",
            "output_dataset": f"user.{username}.{self.outDS}",
            "decision_box_enabled": False,
            "non_decision_box_site": non_decision_box_site,
        }
        if status != 0 or not panda_task_id:
            self.logger.error(
                f"PanDA task submission did not return a usable task ID. status:{status}, message:{msg}",
                extra=self._log_extra(run_id=self.run_id)
            )
            return None
        self.active_processing[self.run_id] = {
            "task_id": panda_task_id,
            "started_at": datetime.now(),
            "input_dataset": f"group.daq:{self.inDS}",
            "output_dataset": f"user.{username}.{self.outDS}",
            "execution_id": message_data.get("execution_id"),
            "decision_box_enabled": False,
            "non_decision_box_site": non_decision_box_site,
        }
        self.mark_run_stfs_processing(
            self.run_id,
            panda_task_id,
            execution_id=message_data.get("execution_id"),
            decision_box_enabled=False,
        )
        self.start_processed_stf_polling(
            self.run_id,
            panda_task_id,
            execution_id=message_data.get("execution_id"),
            input_dataset=f"group.daq:{self.inDS}",
            output_dataset=f"user.{username}.{self.outDS}",
            decision_box_enabled=False,
        )

        self.logger.info(
            f"New task submitted to PanDA. status:{status}, task_id:{panda_task_id}, message:{msg}",
            extra=self._log_extra(run_id=self.run_id, panda_task_id=panda_task_id)
        )

        return None


    # ---
    def handle_stf_gen(self, message_data):
        """Handle stf gen message"""
        fn = message_data.get('filename')
        run_id = str(message_data.get('run_id')) if message_data.get('run_id') is not None else None
        logger.debug(f'MQ: stf_gen {fn}')

        if run_id:
            task_info = self.active_processing.get(run_id) or self.panda_status.get(run_id) or {}
            if self._decision_box_enabled_for_message(message_data, run_id=run_id):
                execution_id = message_data.get("execution_id") or task_info.get("execution_id")
                decision = self._decision_from_filename(run_id, fn, execution_id=execution_id) if fn else None
                site_tasks = task_info.get("site_tasks") or {}
                if decision and site_tasks:
                    self.mark_stf_processing_for_decision(
                        fn,
                        run_id,
                        decision,
                        site_tasks,
                        execution_id=execution_id,
                    )
                return
            panda_task_id = task_info.get("task_id")
            if panda_task_id and fn:
                self.mark_stf_processing_by_filename(
                    fn,
                    run_id,
                    panda_task_id,
                    execution_id=message_data.get("execution_id") or task_info.get("execution_id")
                )


    # ---
    def handle_run_imminent(self, message_data):
        """Handle run imminent message"""
        run_id = message_data.get('run_id')

        self.logger.info(
            "Processing run_imminent message",
            extra=self._log_extra(simulation_tick=message_data.get('simulation_tick'))
        )
        
        # Report agent status for run preparation
        self.report_agent_status('OK', f'Preparing for run {run_id}')

        # TODO: Initialize processing resources for this run
        
        # Simulate preparation
        self.logger.info("Prepared processing resources for run", extra=self._log_extra())
    

    # ---
    def handle_start_run(self, message_data):
        """Handle start_run message"""
        run_id = message_data.get('run_id')
        if self.verbose:
            logger.debug(f'MQ: start_run message for run_id: {run_id}')

        # Agent is now actively processing this run
        # self.set_processing()

        # Send enhanced heartbeat with run context
        self.send_processing_agent_heartbeat()

        # TODO: Start monitoring for stf_ready messages
        self.logger.info("Ready to process data for run", extra=self._log_extra())


    # ---
    def handle_end_run(self, message_data):
        """Handle end_run message"""
        run_id = message_data.get('run_id')
        if self.verbose:
            logger.debug(f'MQ: end_run message for run_id: {run_id}')

        if run_id is None:
            self.logger.warning(
                "Ignoring end_run message without run_id",
                extra=self._log_extra(execution_id=message_data.get("execution_id"))
            )
            return

        run_key = str(run_id)
        task_info = self.active_processing.get(run_key) or self.panda_status.get(run_key) or {}
        decision_box_enabled = self._decision_box_enabled_for_message(message_data, run_id=run_key)
        if decision_box_enabled and task_info.get("site_tasks"):
            for site_name, site_task in task_info.get("site_tasks", {}).items():
                self.start_processed_stf_polling(
                    run_key,
                    site_task.get("task_id"),
                    execution_id=message_data.get("execution_id") or task_info.get("execution_id"),
                    site_name=site_task.get("site") or site_name,
                    input_dataset=site_task.get("input_dataset"),
                    output_dataset=site_task.get("output_dataset"),
                    decision_box_enabled=True,
                )
            return
        self.start_processed_stf_polling(
            run_key,
            task_info.get("task_id"),
            execution_id=message_data.get("execution_id") or task_info.get("execution_id"),
            input_dataset=task_info.get("input_dataset"),
            output_dataset=task_info.get("output_dataset"),
            decision_box_enabled=False,
        )
        

    def send_processing_agent_heartbeat(self):
        """Send enhanced heartbeat with processing agent context."""
        workflow_metadata = {
            'active_tasks': len(self.active_processing),
            'completed_tasks': self.processing_stats['total_processed'],
            'failed_tasks': self.processing_stats['failed_count']
        }

        return self.send_enhanced_heartbeat(workflow_metadata)


if __name__ == "__main__":
    import  argparse, shutil
    from    pathlib import Path

    # Example of inputDS for the static test: group.daq:swf.101871.run

    # Get the absolute path of the current file
    current_path = Path(__file__).resolve()

    # Get the directory above one containing the current file
    top_directory = current_path.parent.parent
   
    # pandaclient expects to work in workdir so tarball is not too big for pandacache
    workdir = top_directory / "workdir"
    workdir.mkdir(exist_ok=True)
    os.chdir(workdir)

    # The default script path; note that any script will be copied to "payload.sh" and only then executed.
    # Resolved through the same shared loader and precedence the agent class
    # uses (workflow defaults, then the active config override): the
    # [prompt_processing] payload_script key selects the payload, the
    # SWF_PROMPT_PROCESSING_PAYLOAD_SCRIPT env var takes precedence, and
    # relative paths resolve against the repository root. --script on the
    # command line still wins over all of them.
    prompt_config = merge_prompt_processing_config(
        str(top_directory / "workflows" / "prompt_processing.toml"),
        os.getenv("SWF_TESTBED_CONFIG"),
    )
    default_script = os.getenv(
        "SWF_PROMPT_PROCESSING_PAYLOAD_SCRIPT",
        str(prompt_config.get("payload_script", "scripts/dummy_stf_processing.sh")),
    ).strip()
    if not os.path.isabs(default_script):
        default_script = str(top_directory / default_script)

    # Fix the peculiarity of the path in the testbed environment
    if '/direct/eic+u' in default_script: default_script = default_script.replace('/direct/eic+u', '/eic/u')

    # Copy the payload script from source path to current directory
    shutil.copy(default_script, './payload.sh')

    # ---
    parser = argparse.ArgumentParser()

    parser.add_argument("-v", "--verbose",  action='store_true',    help="Verbose mode")
    parser.add_argument("-t", "--test",     action='store_true',    help="Test mode")
    parser.add_argument("-i", "--inDS",     type=str,               help='Input dataset (if testing standalone)',  default='')
    parser.add_argument("-o", "--outDS",    type=str,               help='Output dataset (if testing standalone)', default='user.potekhin.test1')
    parser.add_argument("-s", "--script",   type=str,               help='Payload script', default=default_script)

    args        = parser.parse_args()
    verbose     = args.verbose
    test        = args.test
    inDS        = args.inDS
    outDS       = args.outDS
    script      = args.script

    if verbose:
        logger.info(f'{"Verbose mode":<20} {verbose:>25}')
        logger.info(f'{"Test mode":<20} {test:>25}')
        if inDS == '':
            logger.info("No input dataset provided, test mode is dynamic, using upstream data")
        else:
            logger.info(f'{"inDS (for static testing)":<20} {inDS:>25}')

        logger.info(f'Top directory:    {top_directory}')
        logger.info(f'Test script path: {script}')

    processing = PROCESSING(verbose=verbose, test=test)

    if inDS != '': # Static test mode, with a provided input dataset
        if verbose:
            logger.info(f'Running in the static test mode with inDS: {inDS}, outDS: {outDS}')
        processing.test_panda(inDS, outDS, "myout.txt")
        exit(0)

    processing.run()
