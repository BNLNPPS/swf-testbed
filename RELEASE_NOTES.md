# Release Notes

## v49 (2026-12-17)

v49 covers the 13 days since v48 (2026-12-04): the next campaign, 26.12, assembled on the campaign plan and
instanced from it; storage-token refusals caught at job start and held as CILogon holds; Event Service fixes
at Perlmutter and Google; trials of any size. The first 26.12.0 task entered production at JLab on
17 December. 19 What's new items were added in the period.

### Campaign 26.12 (swf-epicprod, swf-monitor)

- 26.09 is renamed 26.12, with its plan proposals and a campaign narrative.
- Conveners recommend keep, defer or retire per row; the PAC accepts agreed rows in bulk, with a preview and
  a one-step undo.
- Instancing follows the applied plan rows and mints editions in the campaign's first release (26.12.0), with
  stage tags and configurations taken from each configuration's last successful edition.
- The plan shows completion by edition and every row's identity, links the status grids, and names the
  login's roles.

### Requests and trials (swf-epicprod, swf-monitor, swf-remote)

- One convener status: any convener may review any working group's request. Reviews carry the reviewer's
  name, and every signed-in account carries a name.
- The request form records that the simulation was requested before or passed test production.
- A trial of any size runs as a task of jobs; the Trial dialog sets its event count and site.

### Storage tokens (swf-epicprod, site-canary)

- A job checks for its storage token before any work (exit 90; 91 at upload; payload 0.25.47). Pauses caused
  by token refusals are CILogon holds, released when a watch over every token door finds CILogon issuing
  again.

### Event Service (swf-epicprod)

- A range that fails every time is reported fatal and not dispatched again (payload 0.25.46).
- Perlmutter's pilot works in node memory and makes its job log on the node; a log had taken 31 minutes on
  /pscratch.
- The batch pilot no longer stops after its first job (PanDAWMS/pilot3#236), at Perlmutter and Google.

### Sites and platform

- A canary probe that no pilot starts within 12 hours fails its queue (site-canary).
- OSG production runs the epic5 pilot build, and its pilots serve the 26.12.0 image.
- The MCP relay serves every registered tool (swf-remote).
- The stash drain raises an alarm for each entry it gives up; the nightly file inventory reads only new
  files.
- A stopped agent reports EXITED reliably (swf-monitor, swf-testbed, swf-common-lib).
- swfDialog is the house in-page dialog.
- Review revisions (swf-monitor): the stash give-up alarm keeps its events when the drain's record cannot
  be read, and counts an entry retried by hand without an answer; an agent restarted into its row is not
  marked EXITED; swfDialog names the dialog and its fields for screen readers.

### PanDA services (distcomp-services)

- HSF/harvester#327 merged; HTCondor on osgsub01 is the 25.0.17 security release; the PanDA server's
  token-authentication configuration is updated.

### Acknowledgments

- **Sakib Rahman**: convener recommendations, bulk decisions and plan and grid improvements (swf-epicprod
  #52, #54 to #68); instancing from the plan (#69, #70); the signing-in slides.
- **Xin Zhao**: osgsub01 and PanDA server configuration (distcomp-services).

## v48 (2026-12-04)

v48 covers the 10 days since v47 (2026-11-24). The production request form and request list are reworked
with the physics analysis coordinators: complete working-group requests, a list laid out for the
coordinators with every state a filter, priorities, targets and issues set by the coordinators and
operations, a convener review that warns without gating, and requests revised or deleted on the form.
Event Service canaries and trials run in the production
Event Service shape, and any task over registered EVGEN input qualifies for Event Service at Perlmutter
and Google. EVGEN jobs copy their own events to local disk before any work. An Event Service job no longer
starts a close it cannot finish before its deadline, Perlmutter's batch pilot waits for a job's last
closes, and the events already registered twice in eight Event Service datasets are removed. The OSG
harvester ends the pilots it has killed once the batch system has forgotten them. An Event
Service job's CPU use is measured from the harness record on Site compute usage and in the daily
assessment. A delivered count in a status grid opens the datasets and files behind it, Find data links
each configuration to its cell, the delivery record counts a row by its latest try, and the nightly
delivery rebuild takes 11 minutes in place of an hour. A segfault finding can be delegated to a person or
a working group. swf-testbed and swf-common-lib carry no changes of their own. Contributor work is
credited below. These notes cover the coordinated baseline repositories, the relevant `main` work in
their peer repositories and the PanDA service changes recorded in distcomp-services since the v47 notes.

### Production requests (swf-epicprod, swf-monitor)

- The production request form and the request list are reworked over the cycle with the physics analysis
  coordinators (Charlotte Van Hulse and colleagues), from their trials of each change and their feedback.
  The list warns and does not prevent: a missing field, an open issue or a missing convener review is
  shown on the request and gates nothing.
- A request naming a working group gives its generator version, input files and configuration repository
  with tag or commit, and may name several working groups; the background choice offers only overlays
  made for the request's beams, with the sources each mixes.
- A request is revised on the request form, filled in from the request, by its submitter, the physics
  analysis coordinators or operations; saving keeps each changed field's earlier value in the request's
  revision history. The same people can delete a request that no production task names, after a
  confirmation.
- The request list (`/pcs/requests/`, both Request list entries in the menu) is laid out for the physics
  coordinators. At the top, side by side, Requests chooses old form, new form or all, the choice filled,
  and Status gives the choice's full state in four rows: production (complete, below target, not
  started), priority, needs attention (missing information, open issue, possible duplicates) and convener
  review (awaiting, with review, no working group). A Group row filters by group. Every count is a filter,
  taken within the other filters in force, so a working group's choice gives that group's. The list opens
  without completed requests, which a Show completed requests toggle brings back.
- Each request shows its working groups, what needs attention (a red Missing label naming what a form
  request lacks, and its issue), priority, events requested, events delivered against the campaign target
  with a link to the files counted, and the physics of its configuration. A generator version given in a
  request's generator text is read as given, and the campaign sheet's group codes as their working groups.
- The physics analysis coordinators and operations set a request's priority, its target events on the
  campaign plan, and its issue, what needs settling before it goes ahead, shown as a red label until
  cleared; approving and undoing a campaign-plan AI proposal, which sets a target and a priority, take
  the same role.
- A convener role, granted on the User admin page, records an informational review of its groups' form
  requests. A working group's form request without a convener's approval carries an amber warning in the
  list; a request naming several working groups needs one approval, from a convener of any of them.

### Event Service canaries, trials and eligibility (swf-epicprod, swf-monitor, site-canary)

- A queue's scheduled payload canary can be an Event Service job over a set number of a feeder's
  gun-sample events in the queue's production shape (probe block `es_events`). Its verdict is read from
  the harness summary and PanDA's credited events: harness exit, units, every close registered, events
  closed and credited against those offered, and the closes' files in the catalog. A whole-node queue's
  payload canary runs once a day; on NERSC_Perlmutter_epic_es it is one job of 80,000 events on a
  26.07.3 task, about ten minutes. `canary-probe-config.py` sets or disables a queue's scheduled canary
  from a session.
- A trial of an Event Service task runs as Event Service: one job in the task's own shape over its own
  input at the trial's event count, its RECO registered under the trial root with the trial lifetime. A
  trial of a production sample carries the sample's record. `mark-test-sample.py` records a
  production-sample edition as a test and takes it out of the campaign; `did-lifetime.py` sets or, with
  `--clear`, removes a JLab Rucio DID's lifetime, which is a deletion and is set only on explicit approval.
- A task whose registered EVGEN input was set on the compose page or through the API qualifies for
  Perlmutter and Google Event Service as a registered-sample intake's task does.
- Submission admission takes Perlmutter's and npps0's readings afresh, so a submission after a quiet
  interval is not refused on a stale reading. The Event Service spec builder matches a task's per-file
  event counts to its input files by name. The NERSC input check lists the staging directory once instead
  of calling the API per file, which had held the pressure front's cycles past their limit on 29 November.

### Event Service duplicates (swf-epicprod)

- An Event Service job no longer starts a close it cannot finish before its deadline: a close needs the
  time of the job's slowest close that stood, a quarter more and a minute, and the units still waiting go
  back to PanDA unreported for a later job (payload 0.25.44; on by default in 0.25.45 for Event Service
  tasks submitted from 3 December, 16:11 ET; `EPICPROD_SWITCH_ES_CLOSE_BUDGET=0` turns it off). A close the
  pilot stopped while it registered had left its events registered and their ranges returned, so a later
  job registered them again (28,600 events in task 42271).
- Perlmutter's batch pilot keeps its range exchange open after "No more events" while the payload runs,
  within the harness's deadline, in place of 30 minutes (Perlmutter jobs from 3 December, 14:46 ET). A
  job's last closes, still reconstructing and merging past that, had registered without being reported
  (104,270 of task 42271's 132,870 duplicated events).
- `es-duplicate-check.py` reports, from each job's harness record, PanDA's credit and the output dataset
  at JLab Rucio, the events registered more than once, the jobs that share them and each copy's status.
  `es-dedup.py plan-task` makes the cleanup decision for a task over several input files, PanDA's credit
  choosing the copy that stands; `detach` removes whole duplicates with the production account's
  PanDA-issued token; `fetch` and `home` rewrite a partly duplicated file at its own storage through token
  doors, BNL-XRD's included, and register the copy in place before the original is detached;
  `es-dedup-rewrite.sh` runs a decision's rewrites only when its dry run matches the decision. Task 42271's
  132,870 duplicated events (34 files detached, one rewritten) and 121,789 in seven older Event Service
  datasets are removed.

### EVGEN input and the pilot (swf-epicprod, site-canary)

- An EVGEN job copies its own events from the JLab door into a HepMC3 file on the job's disk before any
  work, each event checked against the source, in up to three attempts; three failures exit 89 with
  nothing started (payload 0.25.42, on by default from 0.25.43 for tasks submitted from 1 December). A
  streamed read that failed minutes into a job had left npsim to crash on the unread tree (finding f-20:
  2,309 crashes, nearly all on SU-ITS hosts). `EPICPROD_SWITCH_INPUT_COPY=0` streams as before.
- The EVGEN range check hashes each distinct generator entry once, so Event Service units over a source
  whose run information names a generator no longer fail (payload 0.25.41; Perlmutter task 42226).
- The direct pilot uploads every file by the storage's best protocol with a write priority above zero, so
  a pilot-uploaded output (prun `-o`) on GREX or JLab registers in PanDA. site-canary's
  `spec-output.json` probe exercises the pilot's upload and its registration.
- In a nested launch the direct pilot also binds the directory a linked credential resolves to, so at JLab,
  where the proxy is a link to the batch job's copy, a job in an image other than the pilot's own finds the
  pilot's proxy. Every job of task 42319 (26.07.4 on a 26.07.3 pilot) had failed registration with exit
  78; tasks 42321 and 42322 verify the fix. `harvester-kill-workers-before.py` kills a queue's Harvester
  workers submitted before a given time through Harvester's own kill, so a superseded template's pilots go
  and the live template's stay.

### Delivery record and status grids (swf-epicprod)

- A row delivered by more than one try counts by the latest try's copy; two copies in one try are settled
  by registration. A copy registered on the build day, a copy at an unmapped location and an unmeasured
  copy behind a measured one do not displace the copy already counted. `check_try_duplicates.py` follows
  the same try order.
- A delivered count in a status grid cell opens the datasets and files behind it: the copies left out and
  why, the EVGEN input of the tasks behind the count, and CSV and root:// address lists (the addresses for
  signed-in readers). The nightly rebuild writes the store behind the page, the delivery basis.
- The nightly rebuild takes each known file's registration time and size from the previous basis and reads
  Rucio only for new files, four requests at a time: 11 minutes in place of 58, against the agent's
  60-minute limit.
- A background-mixed task, whose outputs carry a path prefix, is keyed by row with its prefix in the
  residual rerun, the delivery record and the try-duplicate check, so its residual can be rerun and a row
  delivered by two attempts counts once.
- Status grids leave production samples out by their record rather than a name rule, leave out paths under
  a production sample's prefix, and join sibling families under one generator version into one grid.
- On the Find data page each produced dataset's row and each configuration Jev ranks link the
  configuration's status-grid cell, outlined (`pc=` on the grids page), and, where events are delivered,
  the delivery basis with its root:// list. A cell is outlined only on the campaign the link names, and
  the find page links only the campaigns the grids serve. In the user view the find page's links, the status grids
  and the delivery basis page keep the user view.

### PCS: physics identity and outputs (swf-epicprod, swf-monitor)

- pythia6-eic samples carry their release as the generator version, so 1.0.0, 1.2.0 and 1.3.0 are separate
  identities; a dotted version in a direct PanDA task name is read whole. An edition rebind carries a
  moving configuration's requestors to its successor, and `rebind-evgen-tag.py` moves a family's editions
  to the EVGEN tag their source supports and retires the emptied tag (e55, replaced by e112 and e113).
- Standalone SYNRAD and BEAMGAS EVGEN samples are signal samples of the Background category (6) with
  physics tags of their own: SYNRAD with its beam-pipe coating as an identity axis, BEAMGAS with the beam,
  the scattering beam, the mechanism and the machine setting. The EVGEN sweep admits a dataset to a record
  only for the coating its tag names.
- A production sample owns every dataset under its prefix in the Rucio match, the output ranking and the
  campaign reconcile; a trial of the sample, which writes under its trial root, owns none.
- The campaign plan's Additional details column names each identity axis of a configuration's physics tag
  that has no column of its own, such as a SYNRAD sample's coating or a beam-gas sample's settings, so two
  standalone background configurations of one process and beams are told apart. The EVGEN sweep reads a
  SYNRAD coating in any case; a registered dataset under a SYNRAD release path
  (`EVGEN/BACKGROUNDS/SYNRAD/<release>/`) takes EIC_SR_Geant4 at that release as its generator, so it can
  be a task's EVGEN input; and the EVGEN candidates include single-beam samples, so a ring's beam-gas
  datasets are offered.

### Accounting and task monitoring (swf-monitor, swf-epicprod)

- An Event Service job's used core-hours on Site compute usage (`panda_resource_usage`) and in the daily
  assessment are its allocation times the harness's measured saved-processing share. PanDA's CPU time
  covers only the pilot's own process, which put Perlmutter Event Service at 27 of 15,044 core-hours; it
  reads 81% in the 3 December assessment. The share is kept in the store `es_saved_fraction:v1`, which
  the hourly compute-efficiency producer fills for every ended Event Service job, trials and canaries
  included.
- A task's job-level failure rate counts an Event Service job that finished with no event done as failed.
- A task page's Event Service lines are counted in the database and served as a cached product, so a large
  fine-grained task's page loads within the proxy's limit.
- Job diagnosis reads Condor hold and removal reasons, and an eviction from the captured event log. One
  batch-log fetch accepts the submit host's compressed logs, which the nightly capture had been refused
  since 24 November; `batch-log-capture.py --retry-failed` fetches the refused ones again.

### Failure diagnosis (swf-monitor, swf-epicprod, site-canary)

- A segfault finding can be delegated to an epicprod account or a group (SysConfig
  `segfault_delegate_groups`) with what is asked; the delegate accepts, answers or returns it on the
  Delegated to me tab, and the reply is kept on the finding. The findings page and the catalog gain a
  Delegated column and facet. MCP tools `panda_segfault_delegate`, `panda_segfault_delegation_reply` and
  `panda_segfault_delegations`, and REST under `/api/segfaults/`; delegations and answers reach their
  subscribers through notice routing.
- The nightly notice lists bad-input and Hilog signatures no finding reads, with the reading a finding is
  written from. The segfault inventory reads the short job-metric names, and a job study cuts a multi-job
  pilot's log to the job's own part.
- The node guard sets aside a failed job whose peak memory exceeded its own request, as it does glidein
  loss. `node-guard-set.py` records a person's node decision from a session.

### Platform (swf-monitor, swf-epicprod)

- The storage probe reads Lancaster's door (`xgate.hec.lancs.ac.uk`) with a token.
- A SysConfig setting's first-read seed no longer posts to epicprod-live.
- EPICPROD_RETRIES states the memory-retry limits: above a queue's maxrss a raised limit includes the
  pilots' memory request, or the work is moved.

### PanDA services (distcomp-services)

- The OSG harvester (osgsub01) ends as cancelled a pilot it has killed once the scheduler no longer knows
  it: the monitor reads the kill order from Harvester's database. The 4 November change read it from the
  FIFO's stored copy of the worker, which never carries it, so pilots killed after 48 hours of queuing
  stayed counted against the queue's limits while the sweeper repeated the kill; 431 of them were ended
  on 4 December. Installed 4 December; upstream as HSF/harvester#327, since the 4 November change merged
  with #321.
- The PanDA server leaves a fine-grained Event Service range that a job reports fatal with that job, so a
  range that fails every time no longer costs its input file an attempt at each job end (task 42271;
  local patch installed 3 December, its upstream branch prepared). The payload and pilot that report such
  a range are under canary.
- The Harvester instances on pandaharvester01 (GREX and JLab) and the Perlmutter launcher carry the pilot
  runtimes above: the write-protocol upload, the linked-credential bind, and the wait after "No more
  events".

### Documentation (epic-wfms-docs)

- The WFMS documentation describes Perlmutter Event Service taking registered EVGEN input by either route
  and its daily ten-minute canary, the delegation of segfault findings, and the Event Service CPU
  efficiency measure.

### Review fixes (swf-monitor)

- From Copilot's review of the release PRs: an Event Service task page shows its job counts in the Jobs
  header and draws its harness plots again, both broken since its Event Service lines became a cached
  product on 29 November; the segfault delegation API records the account a call authenticated as, and
  refuses a body that is not a JSON object; a job's saved-processing share read from an unsettled record
  is measured again rather than kept; a refused combined rights update leaves the account unchanged;
  `submit-evgen-task.py` refuses `--trial` on an Event Service task that PCS did not compose as a trial,
  which would have run its full production workload.

### Acknowledgments

Contributor work merged during the cycle:

- **Sakib Rahman**: the delivery record's latest-try rule (swf-epicprod #41); the delivered-count page with
  its file lists and EVGEN input (#40, #43); production-sample output ownership (#35); SYNRAD and BEAMGAS
  as Background-category signal samples (#39); the pythia6-eic version from its path segment (#33);
  status grids that leave production samples out by record and prefix and join sibling families (#34,
  #36, #37); residual reruns of tasks whose outputs carry a path prefix (#30); Find data's links to each
  configuration's status-grid cell and delivered files (#44); the SYNRAD coating read in any case and
  single-beam EVGEN candidates (#45, #46); the generator of a SYNRAD release path (#47); the campaign
  plan's Additional details column (#48).
- **Anil Panta**: Lancaster's door as a token door (swf-epicprod #32).

## v47 (2026-11-24)

v47 covers the 25 days since v46 (2026-10-30). Event Service tasks over registered EVGEN input read
every input file to its last event, ordinary EVGEN tasks read every event of each file, and the events
earlier Event Service tasks left unread are recovered as new attempts of their tasks. The JLab farm queue
JLAB_PanDA_1 is in production on the direct pilot. The pressure front feeds idle and new queues from
their first cycle, and a healthy canary turns a switched-off feed back on. The crash catalog gains the
Hilog kind. A Help menu with a What's new page lists the developments users, operators and developers
should know about; a queue's downtime is declared on its page, and each person can hold their own API
token. In the testbed, prompt processing takes a configurable payload and can run EICrecon on STF files,
and a configuration that names no namespace runs in the user's own login name. Contributor
work is credited below. These notes cover the coordinated baseline repositories and the relevant `main`
work in their peer repositories since the v46 notes.

### EVGEN input read in full (swf-epicprod, swf-monitor)

- Event Service tasks over a registered EVGEN sample read every input file to its last event, at its
  catalog event count, a file's last range short. Tasks set up before 18 November read each file only to
  the smallest file's count.
- The events those tasks left unread are recovered as new attempts of their task, one per unread stretch
  of a file (p4495 .try4 to .try15 from 19 November). Each attempt's credit is shifted by its input
  offset (payload 0.25.39), and the readback reads disk replicas only.
- Ordinary EVGEN tasks cut each file into jobs of the per-job event count, the last job taking what
  remains, and the dispatcher passes each row's first event to the payload. Tasks submitted before
  19 November cut files into equal chunks, which left up to one event per job of each file unread.
- An Event Service task whose setup predates catalog input is refused on a Move as well as on submission.
  A tail task goes to the ops agent as its own attempt, deduplicated per attempt, and is queued again if
  it never reached PanDA. `es-output-sources` lists each registered Event Service output with the EVGEN
  file it came from.

### The JLab farm and the direct pilot (swf-epicprod, site-canary)

- JLAB_PanDA_1 is a production queue from 18 November, fed by the pressure front like the other
  production queues, after JLab opened the farm's route to the BNL PanDA server on 17 November.
- JLab's launcher runs the direct pilot, one pilot per batch job, rendered from GREX's direct-pilot
  runtime, with pilots at the queue's 6,000 MB. The retired BNL_OSG_EPIC_PROD_1 names BNL_OSG_PanDA_1's
  direct-pilot template.
- The direct pilot no longer holds a payload that ends at once for ten minutes while it looks for the
  process to monitor; site-canary's instant-payload probe measures how long a pilot takes to see a
  payload end. A job's scratch peak is read from the payload's own report, with no per-minute sampler.

### Regulation and placement (swf-epicprod, swf-monitor, site-canary)

- The pressure front feeds a queue with no measured hours, gives an empty queue its first task whatever
  its hours, and restarts a queue that has been quiet for weeks at the capacity it last ran at.
- The queue census keeps a 90-day memory of every queue: a queue's ceiling is the most it ran at once in
  that time, and a queue with no finished production job in 14 days is read at its 90-day walltimes. A
  queue's calibration no longer needs 20 jobs.
- A feed switched off with an automatic return comes back on when a canary probe submitted after the
  switch-off returns healthy. site-canary reads probe health in one place for the canary page and the
  feed guard.
- A person declares a queue's downtime (start, end, reason) on its queue page or with the MCP tool
  `epicprod_declare_downtime`. Shortly before and during the window production assigns the queue no new
  tasks, and failures in it are attributed to the downtime.
- The node guard sets glidein loss aside before judging a node: a job whose batch worker went away under
  it (taskbuffer 300, with no pilot, payload or transformation code) is counted but no longer weighs
  against the node, so OSG evictions and expired reconnect leases do not exclude hosts.

### PCS and campaign delivery (swf-epicprod, swf-monitor)

- EVGEN registration in Rucio and EVGEN input reads use JLab's `/cache` door area (`/cache/eic/EPIC`),
  which EIC-XRD serves in place of `/volatile`; jobs submitted from 24 November read their input there
  (payload 0.25.40). PCS reads a catalog path under `/cache` or `/volatile` alike.
- A dataset's sample variant is set on the compose page and through the API. LFV samples carry their
  channel in the path reader, and LFV and ALP tags number in the EW_BSM category (7).
- A status grid cell reads its latest delivered edition and names it.
- A trial drops its source's Event Service, Google, placement and recorded output-dataset overrides, so
  it submits to the site it was composed for and is not counted as the producer of the source's
  datasets. `compose-site-trial.py` composes a trial for one site and output RSE and submits it through
  PCS Submit.
- A tag with N/A beam energies gives the payload no beams. Payload versions 0.25.34 to 0.25.40; in
  0.25.34 npsim reads the copied steering file.

### Failure diagnosis (swf-monitor, swf-epicprod, epic-wfms-docs)

- The crash catalog gains a fourth kind, Hilog: tasks whose jobs wrote 100 MB or more of stage logs, with
  the programs that wrote the volume. Jobs report their full stage-log size and short job-metric names
  (on by default from payload 0.25.37), and the readers take short and long names alike.
- A pilot out-of-memory report (1212) counts as a memory kill only when the payload exited 137, and a
  memory reproduction settles with the kills and the measured peak against the request. A finding's
  totals count each crash it names once.
- A reproduction of a crash at a closed queue runs on the open queue that shares its slots, and an OSG
  reproduction of an older task runs OSG's copy of its image. Reference runs on npps0 ask for the whole
  node. epicprod-live posts a reproduction's settled result, not its request.
- The WFMS operations page describes the crash catalog and its kinds (Segfault, Himem, Bad input, Hilog).

### The dashboard, epicprod-live and alarms (swf-monitor, swf-epicprod)

- Production now grows downward without scrolling, gives rounded quantities in GB, and boxes its line
  numbers and the site citations that name them; a person can post an informational line that stands
  for a set number of hours. A site's TASKS hover lists its tasks.
- Production counts leave trials out, and the JLab Rucio reading and the 24-hour arrivals count Event
  Service output as each close stands.
- epicprod-live posts and recorded reasons are brief by rule, and `post-finding` posts a production
  finding or resolution. A failed testbed workflow run, a node-guard expiry and a rule proposal no longer
  post to it.
- The certificate-expiry alarm watches the BNL_PROD_DISK_1 door nodes one by one. The combined CA bundle
  trusts InCommon RSA IGTF Server CA 4, so pandamon01's certificate verifies again.
- The action log and the retry window keep 90 days.

### Help, What's new and accounts (swf-monitor, swf-epicprod, swf-remote)

- A Help menu stands in the epicprod menu bar. Its What's new page lists the developments users, operators
  and developers should know about, newest first, with tags, importance, comments, votes and an RSS
  feed, and DISpatcher answers questions from it. An item is added with the task that ships its change,
  and each addition posts to epicprod-live. swf-remote proxies the Help pages to epic-devcloud.org.
- The Account tab shows, creates, regenerates and revokes the person's own API token, issued only to
  accounts that may act on the production system; the PCS API's `/pcs/api/my-token/` does the same in
  JSON, on the external face as well.

### Platform and operations (swf-monitor, swf-epicprod, swf-remote)

- JLab Rucio: a refused token is tried once more before the proxy fallback, and the file-event reader
  retries a dropped connection. XRootD clients get a private mode-0600 copy of a grid proxy.
- TeamComms: an AI session with no turn for two hours goes dormant, and the swf-remote relay releases its
  database connection before streaming.
- The production host's certificate is renewed through SDCC's Puppet and held on InCommon. The watcher
  reads a time without an offset as ET and refuses one at the writer.

### Testbed and workspace (swf-testbed, swf-common-lib, swf-monitor)

- A testbed whose configuration names no namespace runs in the user's own login name; the committed
  `testbed.toml` and `fast_processing_default.toml` no longer name one. `swf_start_workflow` with no
  namespace uses the caller's own.
- `swf_kill_agent` kills only the caller's own agents, and marks an agent exited only when the kill
  succeeded or the process was already gone. The agent manager looks only for its own user's stale
  supervisord.
- Workflow commands wait for the broker's receipt before exiting, so they are delivered under stomp.py 9
  over TLS (on `main` since 13 November as a v46 fix). The integration test binds the host's
  `/tmp/rucio_rse`, as panda-compose does, and gives the decision-box variant more time.
- TF slices record a processing result and an error, each viewable from the TF slices list (migration
  `0017_tfslice_result_error`).
- Prompt-processing tasks take their payload from the `[prompt_processing]` section of
  `prompt_processing.toml`, with `SWF_PROMPT_PROCESSING_*` overrides: the payload script, its container
  image, memory per core and outputs. The defaults keep the dummy payload, and
  `scripts/eicrecon_stf_processing.sh` runs EICrecon on each input STF file in the `eicweb/eic_xl` image.

### Documentation (epic-wfms-docs)

- The WFMS documentation names the production pilot the direct pilot and describes the crash catalog,
  What's new, the regulation changes above (quiet and new queues, the feed guard's canary return,
  declared downtime, glidein loss in the node guard), the JLab farm queue, EVGEN input read in full under
  `/cache`, and personal API tokens. It no longer says the watcher may exclude an OSG site.

### Review fixes (swf-testbed, swf-monitor)

- From Copilot's review of the release PRs: a workflow parameter override can no longer move a run out
  of its runner's namespace; the What's new ingest's dry run validates again instead of failing; the What's
  new form's labels are tied to their fields, so screen readers name them; a settled reproduction posts
  "The reference run crashed", which holds for every reproduced case, in place of "Both runs crashed".

### Acknowledgments

Contributor work merged during the cycle:

- **Sakib Rahman**: EVGEN registration, monitor readers and payload input under JLab's `/cache` area
  (swf-monitor #63, swf-epicprod #24, #25); a dataset's sample variant on the compose page and API
  (swf-epicprod #21); status grid cells that read their latest delivered edition (#18); the LFV channel in
  the path reader and the EW_BSM category for LFV and ALP tags (#28, #29); deploy-preview with no chooser
  notes (#19).
- **Wen Guan**: result and error columns for TF slices, with their views (swf-monitor #53).
- **Dmitry Kalinkin**: a configurable prompt-processing payload with an EICrecon payload script
  (swf-testbed #83), and a longer integration-test timeout for the decision-box variant.

## v46 (2026-10-30)

v46 covers the eleven days since v45 (2026-10-19). Event Service moved from commissioning to production
on Google Cloud and Perlmutter, with simulation resident in every slot and reconstruction shared across
each node. A native ePIC pilot is the production pilot on OSG and GREX. The job throttler now throttles
both PanDA VOs; the pressure front moves unstarted tasks off idle queues and pauses failing tasks with a
stated reason; new production submits under the `epic` VO and writes its output to EIC-XRD. A production
dashboard for collaborators and the computing-centre room display read one live record. Contributor
work is credited below. These notes cover the coordinated baseline repositories and the relevant `main`
work in their peer repositories since the v45 notes.

### Event Service in production (swf-epicprod, swf-monitor)

- Google Cloud's and Perlmutter's Event Service queues moved to production on 25 and 26 October, on
  particle-gun tasks with fresh random streams and event identity kept across units. Work before those
  dates, and later trials, stay out of the production metrics.
- Simulation stays resident in each slot and the next unit is prestaged; reconstruction runs resident
  and asynchronous, shared across a node's slots. Initialization and event processing are measured
  apart.
- A range carries several events (ten in production). The batch pilot holds a job's ranges from its
  start, credits each close as it stands, acts on a preemption notice, reports failed units in bulk, and
  takes a lost acquisition answer back from PanDA's record of the job's ranges after a server restart.
  Each close ships its units' records, and its merged file is removed once it stands at its RSE.
- Event Service over registered EVGEN input: JEDI reads the task's input from the catalog that holds it
  (JLab Rucio) through an ePIC DDM interface, with no copy registered at BNL, and the front stages the
  input at the site it places the task on (NERSC, or the Google cluster's bucket). The file JEDI leaves
  part way runs as a tail task of its own. The first such tasks, on Perlmutter on 28 October, were
  commissioning trials.
- Event Service work goes only to a whole-node queue, and a whole-node queue takes no single-core work.
  Perlmutter's Event Service queue closes at 200 CPU node-hours left.
- Duplicate events in a registered dataset are removed by PanDA's credit, Event Service range rows are
  cleaned up after three days, and the task and job pages plot running Event Service cores from shipped
  snapshots, with the per-core turnaround between units.

### The native ePIC pilot (swf-epicprod)

- A native ePIC pilot, without the ATLAS bootstrap, is the production pilot on OSG from 23 October and
  on GREX from 24 October. Its direct mode needs only Singularity and the image repository at a site.
- A job declares its container image, and placement refuses pilots that cannot run it; OSG pilot images
  are allocated from demand within one waiting-worker budget.
- No job starts that its glidein cannot outlive, and an evicted OSG pilot does not run its job again.
  Each GREX payload has its own scratch and container bind set, off the shared CE spool.
- OSG and GREX pilots run in pull mode, and a multi-pilot launcher runs several pilots in one GREX batch
  allocation, bounded to the allocation's lifetime.
- BNL_OSG_EPIC_PROD_1 is retired: closed to new tasks, with its existing work drained in place.

### Regulation and placement (swf-epicprod, swf-monitor)

- The ePIC job throttler in JEDI throttles both VOs since 21 October; in v44 it only observed. Task, job
  and pilot regulation are coordinated, and the front requires fresh enforcement evidence from both VOs.
  The pilot controller still only proposes.
- New production submits under the `epic` VO since 28 October, with regulation shared with the legacy
  `wlcg` VO. New standard configurations write their output to EIC-XRD in place of BNL-XRD.
- The pressure front moves an unstarted task from an idle queue to one that can run it, never to a queue
  failing 20% or more; a task that has run stays where it runs. Unplace returns a placed task whose work
  has not started to the ready buffer.
- The task failure guard pauses a production task when at least 50 job attempts have completed and at
  least 95% failed. Every pause carries its reason, shown as, for example, "50 jobs failed on 7 hosts".
- A queue's feed switch records who set it, when and why; self-fed queues are exempt. A Harvester
  worker limit is set by an audited operator control, concurrency caps are stated in cores, and a PanDA
  priority change is a guarded, audited operation.
- The queue registry holds queue status as one record and reports where the outside copies disagree.
  OSG site exclusions are made only by the people responsible for production; the watcher no longer
  excludes sites.

### The production watcher (swf-epicprod)

- A production watcher ticks every thirty minutes over the room's report, the live screen, recent
  pauses and its own promises, and wakes one LLM session only on news. Outcomes and promises are
  recorded; escalation runs in shadow. Production-task decisions stay with the production operators.

### The production dashboard and the computing-centre room (swf-monitor, snapper-ai, swf-remote)

- The comp snapshot is the live record of the computing-centre room and of the production dashboard,
  published in the home Dash tab and through swf-remote. Both show each site's running pillars and
  twelve-hour trends, the production tasks in flight, paused and completed tasks, the ready buffer, and
  data arriving at JLab per physics configuration.
- Production now lists every site state as a numbered line with who, when and why; a number is never
  reused, and the site panels cite it.
- The epicprod-live screen carries the last twelve hours' findings, each titled with what happened and
  to what; a record that has been dealt with is cleared with `epicprod_live_clear`.
- Compute efficiency (current and monthly), productive average cores, daily cores and the ready-queue
  history are plotted from Snapper, and Event Service sites show Mevt/1h. Production metrics leave out
  trials and commissioning by one rule, and a task can be relabelled a trial afterwards.
- The dashboard shows the OSG fair-share limit read from the pool negotiators, twelve-hour task peaks of
  memory, scratch disk and files, and why a site is blocked (allocation or access). The PCS page Prod
  tasks in flight lists what has been sent to each allocation.
- Snapper gains a twelve-hour window, never answers with a series older than its window, and rebuilt its
  cached series under corrected job-state extraction.

### Failure diagnosis (swf-monitor, swf-epicprod, site-canary)

- The segfault catalog keeps crashes, memory kills and bad input as separate classes, and findings name
  where in the detector, from the ePIC detector model. Event Service unit crashes enter the catalog and
  are replayed on npps0.
- The node guard gains the outlier reading: a node failing far above its queue's other nodes is a black
  hole for a two-hour latch. Registration failures no longer read as a fixed-time kill, and node guard
  exclusions reach running OSG pilots.
- The error summary names each row's input samples, the queue page shows the queue's own harvester
  errors, and an OSG mismatch census reports which requirements turn away free slots.

### Payload and data (swf-epicprod, swf-monitor, site-canary)

- Payload versions 0.24.14 to 0.25.33. Jobs write and register at JLab with storage tokens from PanDA,
  the eicprod proxy kept as fallback, and the patched Rucio client ships for images that lack it; the
  ops agent's JLab work (registrar, stash drain, door and catalog probes) uses tokens too.
- The particle gun is composed in the job; the internal EVGEN gun production is 274 configurations in
  26.07.3. Each job records its scratch peak and cleans its own scratch; a door's refusal of the input
  exits 88.
- Submission refuses Rucio output and log namespaces already occupied; an ePIC adder plugin handles
  absent and failed output files; unused PanDA attempt names are reserved across rehomed history.
- The RSE removal page, for the operations role, removes datasets from a disk RSE where tape holds a
  complete copy, keeping those whose task is active.
- Developer payload canaries run a payload from a pull request or branch, with switches and a
  token-only credential, at task priority 1000.

### PCS and campaign delivery (swf-epicprod)

- Production status grids show each generator family's samples, beam against Q², with delivery and
  registration; a background-mixed production is its own family, and an x-binned family is one grid of
  species and beam against Bjorken x.
- The PCS path reader keeps Bjorken-x bins as part of the sample and identifies pythia6-lhapdf builds;
  named editions are rebound under scope locks after a derivation correction. An EVGEN manifest stops at
  the dataset's event target, and manifest chunks beyond 9999 are read throughout.
- A background tag holds its sources JSON in PCS; readiness reads the configuration's campaign target;
  Rerun Entire Task confirms a dataset PanDA already shows produced; a residual rerun may exclude
  reviewed rows.

### Platform and operations (swf-monitor, swf-epicprod, swf-remote)

- swf-epicprod deploys from a host-side timer that polls `main`, in place of a GitHub Actions runner on
  the production host.
- Live-watch alarms reach the working AI sessions. Notice and Capcom titles say what happened and to
  what. The System page checks the release cadence and raises a Capcom notice when a release is
  overdue. Alarms cover production-host disk headroom and GREX's shared CE spool.
- swf-remote exposes the monitor's MCP tools through authenticated devcloud MCP and serves the cached
  computing-centre feed. TeamComms keeps authorized message history and per-session sharing choices.
- The ops agent runs sixteen threads per background pool, with Snapper capture on its own pool; a
  message send counts only when the broker's receipt arrives. Brotli is pinned to 1.2.1 or later
  (CVE-2026-111497).

### Testbed and workspace (swf-testbed, swf-common-lib)

- The prompt processing agent polls PanDA correctly for retried STF processing and takes its PanDA VO
  from configuration (`SWF_PANDA_VO`, default `epic`). The integration test runs against panda-compose
  and waits for every decision-box site's `stf_processed` message. The dummy payload uses a POSIX sh
  shebang.
- The SWF workspace guide, swf-testbed's CLAUDE.md (AGENTS.md for Codex), is the guidance every SWF
  repository's CLAUDE.md starts from.

### Documentation (epic-wfms-docs)

- The WFMS documentation describes production regulation and its evidence, queue admission and
  draining, Event Service commissioning and production at Google and Perlmutter, the dashboard's data,
  and TeamComms for developers and their LLM sessions, and gains a diagram of the BNL PanDA deployment.

### Review fixes (swf-monitor, swf-testbed)

- From Copilot's review of the release PRs: list pages carry URL filter values into their scripts
  escaped, so a crafted link can no longer inject markup through a filter badge; the worker disk-space
  alarm judges an unmeasured volume on its last retained measurement while visibility is lost, instead
  of clearing its pressure incident; the worker disk-space summary keeps each worker volume's worst
  sample by free fraction, free space and free inodes; cached-product tables follow a rebuild only while
  the page is attended; swf-monitor's two dependency declarations pin the same TeamComms revision; the
  host inventory names the swf-epicprod autodeploy timer in place of the retired Actions runner.

### Acknowledgments

Contributor work merged during the cycle:

- **Sakib Rahman**: the RSE removal page (swf-monitor #59, swf-epicprod #17); status grids that leave out
  Event Service samples no request asks for and give x-binned families one grid (swf-epicprod #15, #16);
  EVGEN manifests that stop at the dataset's event target (#12); Bjorken-x bins and pythia6-lhapdf builds
  in the PCS path reader (#13); bounded rebinding of named editions (#14).
- **Anil Panta**: payload writes with tokens from PanDA, the eicprod proxy kept as fallback
  (swf-epicprod #5).
- **Dmitry Kalinkin**: the integration test against panda-compose with a configurable PanDA VO
  (swf-testbed #77), the POSIX sh dummy payload (#79), and the BNL PanDA deployment diagram
  (epic-wfms-docs #1).
- **Zhaoyu Yang**: PanDA polling in the prompt processing agent for retried STF processing (swf-testbed
  #78).

### Fix after the release (2026-11-13)

- Workflow commands reach the workflow runner again over TLS. stomp.py 9.0, which v46 requires,
  writes TLS frames on its own thread, so `send_workflow_command.py`, and `testbed run` through it,
  exited before a command was written. The sender now waits at disconnect for the broker's receipt.
  Reported by Zhaoyu Yang.

## v45 (2026-10-19)

v45 follows v44 the same day. It replaces the STOMP client release that lost a few percent of broker
connections, shows the pressure front's ready buffer on every production page, and carries two PCS
changes: background mixing follows the dataset's background tag, and a trial needs no campaign plan.
These notes cover the coordinated baseline repositories and the relevant `main` work in their peer
repositories since the v44 notes.

### Messaging (swf-common-lib, swf-monitor)

- stomp.py 9.0.0 is required. Release 8.2 read a TLS connection on its receiver thread while the caller
  wrote to it, which OpenSSL does not support. Against the broker's TLS 1.3, whose session tickets arrive
  just after the handshake, about 4% of connects lost their CONNECT frame and were closed by the broker
  at its 10 s handshake limit (Artemis AMQ224088, 80 to 250 a day, every one from a client on the
  testbed host). 9.0.0 does all TLS I/O on one thread; in the same test, 90 of 90 immediate reconnects
  succeeded. The fix reaches every STOMP client: the agents, the user agent managers, the monitor, and
  the ops-message cron triggers, thousands of whose first attempts had needed a retry and two of which
  were lost.
- swf-common-lib requires Python 3.10, as stomp.py 9.0 does. Deployments and user testbed installations
  need stomp.py 9.0.0; the full deploy refuses an environment without it.

### The ready buffer (swf-epicprod)

- A queue whose feed switch is off is never recommended; a person can still choose it explicitly.
  BNL_ePIC_GOOGLE and BNL_ePIC_GOOGLE_es are closed to production.
- Work waiting for the pressure front is "in the ready buffer" on every page. The compose page's task
  list and the catalog gain a Queue column and filter: the ready buffer, else the queue of the task's
  PanDA submission or the queue placed on it. The task header marks a buffered task. The Site control
  states who put the task in the buffer and when, what the front does next, the front's reading of the
  queue, and what keeps the task itself from being fed, with a button that takes it out; with no queue
  open, Submit puts the task in the buffer with no queue yet. The front page's table is the Ready buffer.
- The catalog's string filters derive from one list, so the Queue filter and the PWG filter are read
  from a bookmarked URL.

### PCS (swf-epicprod)

- Background mixing follows the dataset's background tag: a k tag over a real signal turns mixing on in
  the task's effective configuration, recorded as "background tag kNN", over the configuration and the
  task's overrides; standalone samples (p6001) never mix; readiness requires the tag's background files
  and prefix; the task page shows the task's own mixing. The k16 and k17 tags carry their background
  files and prefixes.
- A trial needs no campaign plan: composing, locking and submitting a trial skip the event target,
  priority and per-job count, and a trial sizes its job from its own event count.

### Payload canaries (site-canary)

- A payload canary run records its job's peak memory (maxrss, maxpss) against the memory it requested
  and, for a finished run, the payload report's per-stage memory peaks and trend: the groundwork for
  reproducing memory-killed jobs.

### Acknowledgments

- **Sakib Rahman**: the report of 10/8 that led to background mixing following the k tag, and the
  question that exposed an off queue in the recommendation and led to the ready buffer on every page.

No contributor work was merged to `main` since v44.

## v44 (2026-10-19)

v44 is the first publicized release since v43. It covers seven weeks of work since v43 (2026-08-27),
with the fixes that the CI and Copilot review of its release PRs called for. ePIC production now runs
its own in-job payload, places and regulates its own work, records and recovers its own data, and
diagnoses its own failures. The payload preserves every output before the catalog is asked anything,
with a failover stash at BNL; the node harness brings the Event Service to Perlmutter, the npps0 test
queue and Google Cloud;
a pressure front, a job throttler and a node guard place work and keep it off broken resources; a
segfault program inventories, reproduces and reads payload crashes. Access to the system is governed by
recorded authority, and collaborators reach it through a reduced user view, an external MCP relay and
embedded TeamComms. Contributor work merged to `main` since v42 is folded in and credited below. These
notes cover the coordinated baseline repositories and the relevant `main` work in their peer
repositories.

### The epicprod payload (swf-epicprod)

- The production team's payload runs as our own in-job runner (`swf_epicprod/payload`, versions 0.1 to
  0.24), recorded on every submission. EPICPROD_PAYLOAD.md is the design.
- Outputs are preserved first: a file is home in storage before the catalog is consulted, and an output
  JLab will not take goes to the failover stash at BNL-XRD, registered in place and drained home later.
  Registration can no longer cost a job, and a log upload never kills one.
- Every stage is measured, with its memory trend, and the payload report leaves the job as each stage
  ends, so a dying job has already spoken. A crash ships its stage-log tail and uploads its logs.
- Event generation runs as a payload stage for eSTARlight, DJANGOH charged-current DIS, eicMesonSFGen and
  a pythia8 DIS composer on the collaboration's cards (EPICPROD_INTERNAL_EVGEN.md).
- The landing check reads the node guard's exclusions and the write door's certificate; npsim and
  EICrecon take their thread counts from the task's cores; background-merger adapters are opt-in.

### Event Service and the node event dispatcher (swf-epicprod, swf-monitor)

- The node harness runs EICrecon resident on every core, takes event ranges as they are needed, and
  closes merged podio files at a set cadence, so an allocation does work to its wall and saves as it goes.
  NODE_EVENT_DISPATCHER.md records the deadline drain, preemption close-out and the measured unit.
- Event Service runs on Perlmutter through our pilot launcher, on the npps0 test queue
  (BNL_NPPS_GPU), and on Google Cloud through a GKE pilot flow run by the ops agent. Our canary pilot is
  published in CVMFS.
- Job, task, queue and allocation pages show Event Service units, closes and the slot occupancy plot. A
  preempted job is closed out unattended from the record it shipped; an `es_no_progress` alarm names a
  file whose jobs keep losing their node.

### Data registration and storage (swf-epicprod, swf-monitor, snapper-ai)

- EVGEN inputs register in JLab Rucio from a coverage worklist (per row, in bulk from pasted paths), with
  event counts recorded on the DIDs. Output datasets are created at submission and recorded with the
  attempt.
- The registrar completes what a job left pending, the stash drain registers what was stashed, log
  rescue moves held logs to their datasets, and pilots whose log transfer failed get upload grants.
- The storage record crawls every location incrementally, guided by production activity, and feeds the
  Snapper Storage view (capacity, replica state, ghosts, consequences) and the Storage exceptions page.
  STORAGE.md and SNAPPER_STORAGE.md are the designs.
- A storage door canary probes the doors production writes through, with the credential production
  writes with; a dead write door is never read as a black-hole node.
- The delivered-output record states what each task produced: a file counts when it is attached to its
  dataset, and a failed upload's DID does not.

### Placement, regulation and continuous production (swf-epicprod, swf-monitor, site-canary)

- We place production work, never PanDA brokerage: the compose page's Site control recommends and places,
  Move remaining work reassigns with attempt repayment, and the pressure front feeds ready work to queues
  by priority against measured capacity (CONTINUOUS_PRODUCTION.md).
- A per-queue census, readiness checks and the priority line in the live task specification inform the
  front; the ePIC job throttler in JEDI (in observe mode) and a pilot regulator over the harvester's
  queue limits (in shadow mode) regulate the queue side.
- The node guard excludes black-hole nodes from evidence, attributes failures contemporaneously, sets
  aside declared downtime and dead doors, and publishes its exclusion; it runs live (NODE_GUARD.md).
- Declared downtime is read from CRIC; the NERSC allocation balance closes a queue at 90% used; a closed
  queue takes no production work; site probes run ahead of production at priority 951.

### Failure diagnosis (swf-monitor, swf-epicprod, site-canary)

- The segfault program inventories crash-class jobs, catalogs signatures, digs traces from payload logs,
  reproduces crashes as payload canaries on two queues, and keeps curated findings with permanent ids,
  with a nightly notice and study (SEGFAULT_DIAGNOSIS.md).
- Unreliable PanDA error labels are corrected at the per-job root, and job diagnosis reads the batch state
  behind a taskbuffer 300 in plain words. Condor event logs are captured nightly and read by a learned
  parser; landing declines are counted per node.
- Harvester host reporters on the submit hosts and the PanDA server host show each queue's launch limits,
  workers and why workers did not finish; harvester stdout is kept 30 days and the NERSC queues' worker
  records are copied nightly.
- The Snapper errors record carries exit codes and wasted core-hours, and the Platform view gains the
  submit hosts, the PanDA server host and the batch pool.

### Campaign planning and PCS (swf-epicprod, swf-monitor)

- Campaign completion is shown on the production home, the user view and the campaign plan, rolled up by
  priority; the campaign assembly view turns AI proposals into the plan by approval.
- A configuration is proved by a trial before it goes to scale, and a trial's cost sizes its jobs.
  Physics configurations ingest from legacy submission lines; a registered sample becomes a task through
  the intake executor.
- Rerun Residual runs the attempt's own rows from a recorded manifest; Move this task to PCS adopts a
  legacy task; issued tags and physics configurations are permanent, with database delete guards.
- Request priorities are set by physics analysis coordinators (the PAC role) on every surface; a request
  size plot shows how large requests are; Jev ranks configurations for plain-language requests
  (experimental).
- Physics tags gain beam polarization and accept any ion species; EVGEN tags gain the afterburner
  preset.

### Retries (swf-epicprod, swf-monitor)

- EPICPROD_RETRIES.md states the four recovery levels. A retry of failures takes changed memory, wall time
  and target queue; Finish is a single operation; the task page counts retries as attempts that followed
  a failure.
- A job that failed on memory is retried at the next memory step (`increase_memory` rules on cgroup
  out-of-memory kills and OSG glidein evictions), so a retry is never doomed on the same slot size.

### Snapper (snapper-ai, swf-monitor)

- New components and views: Storage, the JLab Rucio Catalog, and the Platform view's submit and server
  hosts. The observatory gains integrated panels over event-flow families, weighted events with a second
  bin measure, section bands with a jump list, declared default windows and remembered focus.
- Component data has one size limit, 1 MiB; a publication that reaches it raises a Capcom alarm.

### Access, collaboration and notices (swf-monitor, swf-remote)

- Authority records who may act on the system and is enforced on every write, including MCP; sign-in
  records the GitHub account and its eic membership, and Ops and PAC are roles.
- The user view is a reduced epicprod face behind one URL parameter (USER_VIEW.md). External clients
  reach an MCP tool set through the swf-remote relay with per-user tokens, read-only except for
  proposing a ping.
- TeamComms is embedded with devcloud authentication; pings are dated obligations in the alarm system,
  entered by hand or proposed by AI; AI proposals gain campaign-plan, ping and sample categories.
- Alarms cover agent liveness, the served TLS chain, storage headroom and harvester contact, with email
  off unless turned on by hand. `epicprod-live` carries findings and recoveries while maintenance stays
  quiet, and a live watch reviews what reaches it.
- Site compute usage breaks the OSG pool down by execute site. The inclusive and narrowing filters are
  the house facet filters (INCLUSIVE_FILTER.md).
- ALARM_AI_DELIVERY.md designs alarm delivery into every subscribed running Claude Code and Codex
  session: receiver-initiated streams, and personal feeds on an authenticated, owner-scoped path.

### Testbed and shared library (swf-testbed, swf-common-lib, swf-monitor)

- The user agent manager connects to ActiveMQ on its own thread, one bounded attempt at a time, until it
  succeeds, so its heartbeats never stop, and it starts even when the broker is down. Connected means
  the transport is up. Its heartbeat reports whether it holds the broker, and the monitor records that
  with the rest of the agent's reported metadata, which it had been discarding. A manager that
  heartbeats without the broker is reported not alive, with the reason, by the agent-manager check, the
  testbed status and system state tools; starting or stopping a user testbed returns that reason
  instead of sending into a control queue nobody reads.
- BaseAgent runs background work in a pool per queue, so slow work on one queue cannot starve another.
  It reconnects on a fresh STOMP connection with a 60 s timeout, so a silent broker cannot block a
  connect or TLS handshake; reusing the old connection raced its exiting receiver thread, and a
  detached listener no longer fails every later reconnect. A stop drains until idle and is bounded
  whatever a doer is doing: it consumes nothing more, starts no queued task past its drain limit, and
  cannot be held by a logging lock. The in-process stop test, built around the single pool the
  per-queue pools replace, is removed.
- Agent console log lines lead with the time and name their thread, so an agent's log tells a fresh
  failure from an old one.
- Testbed checks never enter the production health verdict.

### Review fixes (swf-monitor, swf-common-lib, swf-testbed)

- From Copilot's review of the release PRs: the TLS served-chain alarm keeps an active alarm when its
  probe reaches no verdict; error-label corrections honor their queue scope; a ping with zero lead days
  waits for its due date; the sandbox keepalive's manifest harvest skips tasks without a sandbox
  instead of spending its nightly cap on them; the pings alarm is seeded with email off; the segfault
  API rejects non-positive limits; a token write of a segfault finding needs no CSRF cookie. The
  BaseAgent stop and the agent manager's connect fixes above answer the same review.

### Deployment (swf-monitor, swf-epicprod, swf-remote)

- swf-epicprod deploys itself on every push to `main` (AUTODEPLOY.md). The swf-monitor deploy restarts
  each agent through systemd, steps a working agent down instead of killing its work, refuses to restart
  the ops agent during the nightly chain, and fails unless every restarted agent reaches READY.
- swf-remote restarts only its own daemon group; epic-devcloud.org runs ePIC's own Apache behind Caddy.

### Acknowledgments

Folded in from `main`:

- **Wen Guan**: TF-slice query optimization in swf-monitor (PR #47), BaseAgent's per-queue background
  pools and thread names in agent logs (swf-common-lib #48), and streaming mode, multiple namespaces and
  run ids in workflow names in swf-panda-workers.
- **Dmitry Kalinkin**: the `snakemake_agent` (swf-testbed #76), proper logging in the agents (#75), the
  retirement of `rucio_comms` (swf-testbed #74, swf-common-lib #47), `stf_processed` published at the end
  of processing, integer job ids to `getFullJobStatus`, and the API reference generated from the
  OpenAPI schema with widdershins and reslate (swf-monitor #33).
- **Zhaoyu Yang**: the decision box for the prompt processing workflow (swf-testbed #67), and the report
  that exposed the agent manager's silent loss of the broker.
- **Sakib Rahman**: Ag107 among the ion species (swf-epicprod #3).

## v43 (2026-08-27)

This release adds two Snapper views: Errors, recording PanDA job errors as five-minute interval
events with drilldown to patterns and jobs, and Platform, recording PanDA platform health alongside
load and consequences. Snapper series and cut summaries become REST and MCP queries. The ePIC queue
list now has canary verdicts and two-week job-flow mini plots. PWG priorities on EVGEN inputs show
wherever the catalog is read, and both ePIC retry rules are now enforcing. These notes cover the
coordinated baseline repositories and the relevant `main` work in their peer repositories.

### Snapper errors (swf-monitor, snapper-ai)

- An error-state component records the error events of each five-minute interval — one entry per faulty
  job with task, category, event time, and terminal status — reconstructed 30 days back by an idempotent
  backfill. Counts over any period are sums of entries over the intervals it spans, and a per-task
  reading is a filter on the same record. SNAPPER_ERRORS.md is the design.
- The errors view plots the category flood quilt with client-side re-binning on zoom, a terminal-state
  chip row (closed excluded by default), a grouping selector, and a pie chart of category shares. The
  cut integrates a detail window: counts and shares per category, live diagnostic patterns,
  representative job links, and an attribution reading — concentration verdicts over the category,
  task, and site axes. The PanDA task page links to its filtered view.
- The /panda/errors/ page and the error-summary MCP tool adopt digit-collapsed pattern grouping and
  terminal-status filters, so a kill storm reads as one pattern instead of thousands of count-1 rows.
- Pilot error labels are corrected at a single service root, deployed on the ePIC pilot (pilot3 PR #212);
  ERROR_ATTRIBUTION.md records the rules and evidence grades.

### Snapper Platform view (swf-monitor, snapper-ai)

- A platform component records PanDA platform health each five minutes: database connections and
  activity, the longest open transaction, heartbeat staleness tiers and yield against the expected rate,
  server and PanDA-monitor latency, and the state of the swf-monitor host itself. SNAPPER_PLATFORM.md is
  the design; PANDA_SERVER_REPORTER.md documents the server-host reporter that completes it.
- The Platform view stacks the platform's own panels above the load and consequence panels for
  correlation by eye, with a 60-minute heartbeat-yield curve derived from the recorded interval counts.
  The cut renders the platform card and an aggregated summary of every plotted metric — value, delta,
  and window statistics per row. A platform health alarm raises one detection per metric in warning.
- A proactive storm-response plan of record covers detection, notice, bounded drilldown, and the
  bounded-action tier (SNAPPER_ERRORS.md).

### Snapper series and summaries as queries (snapper-ai, swf-monitor)

- A focus view's series and the summary at a cut are served through REST and MCP in the standard
  evidence envelope, built through the same cache as the page, so a query returns what the page
  shows.
- Focus pages land with their default cut inside the latest display bin with data, and a primary
  family's section is always open on a fresh load.

### ePIC queue list and site history (swf-monitor)

- The queue list carries canary verdicts with failure percentages, last-use columns, two-week
  completion-flow mini plots per queue, tier and facet filters, a value legend, and editable queue
  descriptions. The queue detail page hosts the Snapper site view, and per-site completion flows are
  recorded as cumulative counters binned at render.
- NERSC job-log links follow the portal's published file names.

### Campaign delivery views (swf-monitor, snapper-ai)

- The campaign page now shows stacked cumulative breakdowns by physics category, species-aggregated
  single-particle curves, per-category detail panels, and daily arrivals linked into the cumulative
  tables. Site history panels stack, and cold cache builds move behind the page.

### PWG priorities (swf-epicprod, swf-monitor)

- Physics working groups set priorities on EVGEN inputs, shown everywhere the catalog is read: the
  catalog pages, task detail, find data, campaign status, REST, and MCP. List paths preload the
  resolution so the REST task list and the find corpus stay fast.

### PCS integrity and intake (swf-epicprod)

- Rerun Residual counts a row delivered only when its output is registered and arrived — an available
  replica on at least one RSE — so a catalog entry whose data never landed falls into the residual.
- Direct intake attaches to the existing identity when the arrival matches a recorded dataset, and
  EVGEN inputs can be marked obsolete.

### Retry rules enforcing (swf-monitor)

- Both ePIC retry rules are enforcing in the PanDA database, managed by script rather than hand SQL,
  with the System page reading them live.

### GPU co-processor and node event dispatcher (swf-epicprod)

- The synrad GPU co-processor is validated on Linux and native Windows with identical counts
  (SYNRAD_VALIDATION.md), the volunteer GPU plan of record covers the gateway, pool agent, and
  generation tiers (VOLUNTEER_GPU_PLAN.md, ADEPT_AUDIT.md, WORK_UNIT_CONTRACT.md), and the full chain
  runs end to end as a PanDA task.
- The node event dispatcher design targets Perlmutter efficiency with event-range processing in
  fixed-lifetime allocations on the native PanDA Event Service, verified by a probe task
  (NODE_EVENT_DISPATCHER.md).

## v42 (2026-08-15)

This release adds Find Data, a single search field over the recorded dataset inventory with an LLM dialog
sharing the same composer, and carries the production catalog through a composed-name integrity program.
PanDA task operations gain retry coverage for aborted tasks together with the dataset and sandbox
maintenance that lets retries succeed, and notice delivery moves onto one subscription-driven router. A
standalone GPU worker outside the SCDF perimeter runs PanDA jobs with object-store stage-out. These notes
cover the coordinated baseline repositories and the relevant `main` work in their peer repositories.

### Find Data and the Brains dialog (swf-epicprod, swf-monitor)

- The find page searches everything recorded — produced Rucio DIDs across campaigns, the registered EVGEN
  inventory, and convention-implied unregistered EVGEN paths — from a cached corpus, with no live Rucio in
  the render path. Query words are ANDed as substrings, a `-` prefix excludes, and dataset kinds are
  searchable terms. Results carry a filter row per name field; a single match redirects to the dataset page.
- The page is a chat over the search. One always-clear composer serves both the literal search and the
  dialog, and the interleaved narrative of chat turns and applied searches is durable. A dialog reply may
  end with a `SEARCH:` line, which the page applies, so the list and the dialog advance together.
- The dialog runs on the DISpatcher bot engine in a Find Data mode: a page-specific preamble that informs
  context, the full production tool set, and turn context carrying the page's current list state. Web turns
  use a fixed tool set and place the cache breakpoint on the system block, so tools and system prompt cache
  across rounds and turns.
- Answers route by cost — the record tools and the page index first, the indexed documentation for
  how-produced and what-a-file-contains questions, live Rucio last. Exhausted tool rounds synthesize an
  answer from what was established instead of ending the turn. The cost and routing ladder lives in the
  shared bot prompt, so the Mattermost face carries it as well.

### PCS composed-name integrity (swf-epicprod)

- The composed name is the catalog's identity. Intake derives a discriminating identity for each arrival,
  the resolver refuses an ambiguous composed name instead of guessing, and the create path guards
  uniqueness honestly. A collision audit and a class-wide backfill reconciled the existing catalog, and the
  sample axis carries physics only — bookkeeping tokens are barred from it and a retraction removed those
  already present.
- A composed-name integrity collector on the System page alarms on collisions and on machine tokens in the
  sample axis. Curation residue emits a catalog_curation_needed notice when the residue changes.

### Data provenance (swf-epicprod, swf-monitor)

- A provenance resolver answers where a dataset's inputs came from and what consumed it, including direct
  xrootd paths for data not registered in Rucio, and states a DID's own registration status. It serves a
  panel on the Rucio DID page, the `pcs_data_provenance` MCP tool, and an EVGEN registration coverage tab.
  EPICPROD_DATA_LINEAGE.md documents the provenance surfaces.

### PanDA task operations (swf-monitor)

- Retry covers aborted tasks through reactivation, Kill becomes Stop and finish, and the task list gains
  bulk Retry failed jobs. Task datasets reopen before a retry operation, a nightly keepalive maintains
  sandbox and log-dataset lifetimes for retryable tasks, and a retry of a task whose sandbox tarball has
  been purged is refused rather than attempted.
- The System page reads the PanDA retry rules live from the PanDA database and shows both retry tables with
  their identifiers. PANDA_ANCILLARY_AUDIT.md records the audit behind this work.

### Notice routing (swf-monitor)

- Notices are delivered through one subscription-driven router: subscriptions and workflow completion
  events replace direct posting, the Mattermost publisher becomes the mattermost-live push plugin, and the
  notice source is swf-notices. Live channel lines state the operation and its outcome in plain words, with
  bulk-operation events off by default, and the heartbeat links to the workflow execution.

### GPU worker outside the SCDF perimeter (swf-epicprod, swf-testbed)

- The BNL_NPPS_GPU queue runs PanDA jobs on an NPPS GPU host with two RTX 4090s, using the standard BNL
  pilot wrapper in pull mode under a launcher loop — no Harvester and no compute element. Each pass is
  serialized by a per-GPU lock, so a service restart never kills a pass in flight.
- The host is inside the laboratory but outside the SCDF perimeter and cannot reach the dCache doors, so
  logs and outputs stage to an object store on the devcloud S3 bucket. Queue behavior and the storage
  catalog are git-sourced and seeded per pass, with CRIC retaining the queue's existence. NPPS0_WORKER.md,
  DEVCLOUD_STAGEOUT.md, and VOLUNTEER_GPU_PLAN.md carry the arrangement and the plan it serves;
  PANDA_CAPABILITIES.md surveys the PanDA API surface it uses.

### Validation interface and API documentation (swf-epicprod, swf-monitor)

- The production-validation REST interface v1 serves completion reads and the campaign catalog and receives
  results, with path-form URLs in its bodies.
- The API documentation publishes an OpenAPI schema with self-hosted UI assets, and the schema declares the
  application mount as its server base.

### Residual rerun, campaign plan, and delivery (swf-epicprod)

- Residual rerun submits a `.tryN` task over the undelivered remainder of a request, available as an
  operator action on the compose page and through the API.
- The plan page carries the campaign arrivals quilt. The delivery daily record writes every Eastern-time
  day, quiet days included.

### Testbed, interface, and MCP tools (swf-testbed, swf-monitor)

- `testbed run --notice` stamps a run for a completion notice.
- Navigation gains a Data menu (find data, EVGEN inputs, validation API), Activity and Diagnostics
  pulldowns, and a Data & Validation section on the production hub. List tables adopt the house frame and
  drop their overflow wrappers. Diagrams superseded by their epic-wfms-docs versions are retired.
- `jlab_rucio_summarize_datasets` returns batch file counts and sizes in one call, Rucio tool docstrings
  state each tool's time cost in the first line, and `get_did_metadata` sends the plugin selector only when
  it is explicitly non-default, which the JLab server requires. The DISpatcher tool ranker boosts
  identifier grammar over cosine similarity.

## v41 (2026-08-07)

This release extends Snapper with site-level job histories and a campaign delivery view, introduces workflow
episodes as a recorded unit across the stack, adds verified PanDA task pause and resume with paced bulk
controls, restructures the TF slice record around its registered TF sample, and moves the heavy monitor pages
to cached serving. The epicprod domain gains the delivered-data daily record and the campaign plan curation
surface. These notes cover the coordinated baseline repositories and the relevant `main` work in their peer
repositories.

### Snapper: site job histories and campaign delivery (snapper-ai, swf-monitor)

- Site-level job lifecycle histories: the PanDA component publishes cumulative terminal-outcome counters with
  retrofill, and a Site focus renders per-site job curves in lifecycle order with application-standard state
  colors. The site slice is a table with one row per curve; site facts drill down to the jobs pages, and
  drilldowns are limited to persistent outcomes. The jobs-page graphics align with the selected Snapper
  interval and use consistent semantic colors for failure classes.
- Campaign delivery view: per-campaign tabs with delivery lens curves, a per-PC daily arrivals quilt, a
  day-breakdown cut card covering the selected campaigns, and events and files as toggled quantities, served
  from cached series. Delivery leaves account by progress rule, one leaf per configuration.
- URL state: curve tick selection, provider-owned default-off curves, live-edge (`cut=now`) tracking URLs, and
  sticky chosen cuts; display defaults never stamp the URL. Focus-sized series caching follows refreshes
  promptly.
- The numbered activity bars open run stories with machine-readable failed-file counts and application-standard
  state fills; low-information curves are removed from the job and task plots.

### Workflow episodes (swf-common-lib, snapper-ai, swf-monitor, swf-testbed)

- The swf-common-lib episodes module is a generic episode-building engine: definitions specify event-fed
  bounded records with start and end hooks; the builder adopts events, stamps arrivals, and reports each
  participant once.
- The testbed episode builder runs as a standing system service, capturing workflow episodes off the message
  bus for all namespaces.
- swf-monitor provides episode REST ingest and read endpoints backed by the snapper-ai episode store, and the
  Snapper Time history adds an Episode view. An agentic workflow view over these records is planned, with plan
  documents in swf-testbed and snapper-ai.

### PanDA task operations and Capcom (swf-monitor, swf-epicprod)

- Verified pause and resume for PanDA tasks: operator controls restricted to authorized users, executed and
  verified against PanDA, with paced bulk operations rendered above the dynamic task table. An alarm-driven
  automatic pause on failure-rate spikes is planned (swf-epicprod).
- Capcom is an operations communication console: a page of state tiles showing current SWF operational state,
  alongside a feed of operational notices. The console itself is currently external to SWF, implemented in a
  separate operations system, and will probably be added to SWF. swf-monitor serves it: a state endpoint
  provides tile-exact SWF state; alarm presence and the swf-bot dispatcher are state tiles; a nightly
  campaign-delivery notice reports the day's arrivals; notices are buffered for consumer polling instead of
  external push; the PanDA state includes the running task count and integer success percent.

### Fast processing chain and TF slice restructure (swf-monitor, swf-testbed)

- The fast processing pipeline v11 is the design of record: STF files slice directly and the separate FastMon
  processing stage is retired; the TF sample persists as a registration record (FastMonFile) that parents the
  slices.
- The TFSlice record is keyed to its registered TF sample by foreign key and the flat tf_filename/stf_filename
  columns are removed (monitor_app migrations 0005 and 0006). REST and MCP outputs are unchanged. The REST
  create payload replaces the two filename fields with `fastmon_file` naming the registered sample; clients
  that create slices must be updated accordingly. The example fast processing agent posts the new payload; its
  worker queue messages are unchanged.
- The fastmon-files list page 500 (unbound short_filename) is fixed.

### PCS: delivered-data record, campaign plan, physics configuration (swf-epicprod, swf-monitor)

- The campaign delivery daily record measures per-file events and accumulates per-PC arrivals over complete
  days, backfilled from Rucio arrival history and produced nightly in the catalog_sync chain, bounded to
  active and recorded campaigns. CAMPAIGN_DELIVERY.md documents the record and its views.
- Campaign plan: a target-events curation surface (/pcs/plan/) with expected-events fields, a setter service,
  and a REST endpoint; request-material target derivation; campaign pages link the campaign's delivery time
  history.
- The physics configuration is an entity (PhysicsConfig) and is documented as such. The physics page and
  request composer serve cached products; an unknown tag type is a 404.
- Catalog: forward-only rotation with server-side guards; the latest daily AI assessment appears inline on
  current and producing campaign pages; assessment strips name their campaign and use human-addressed URLs.
- EPICPROD_VALIDATION records the agreed production–validation loop. Assessment causal claims require evidence
  and structured attribution.

### Serving performance and deployment (swf-monitor)

- The PanDA activity page, tasks list, compute-usage rollup, and log summary serve from cached products; the
  tasks window cache renders cells at serve time. Typed REST filters reject malformed values with 400.
  django-filter is enabled so filterset_fields declarations filter.
- Deploys stage a unique release and never rebuild the current tree in place; the Apache maximum-requests
  daemon recycling is removed.
- The Mattermost bots keep a stable prompt-cache prefix and log usage per round.

### Interface work (swf-monitor)

- List pages: enumerated value walls are removed as filters; long names render middle-elided with the full
  name on hover; the TF slices page is reorganized; latching table headers on all list pages with adaptive
  two-axis scrolling for wide tables; visible checkbox borders application-wide.
- The account page shows testbed activity lanes on the My Workflows tab; the testbed home places Snapper
  namespace lanes above Workflows; hub routes are authoritative for navigation mode; robots.txt is served
  outside the OIDC gate and disallows all crawling.

### External access (swf-remote, site-canary)

- swf-remote: crawlers are denied the whole proxied surface at the proxy choke point; a live-data access
  contract with proxy identities; the aggregate System page is proxied; GitHub sign-in; a rolling session
  window.
- site-canary: queue assessments state their evaluation window, keep status evidence-current, and link to
  Snapper and source documentation; Canary queues publish into Snapper site state with updated state colors.

### Agents and CI (swf-testbed)

- data_agent supports uploading to deterministic RSEs; prompt_processing adds a configurable mode for real
  file processing; the integration test runs several workflows.
- Run lifecycle: executions and announced runs terminalize on mid-run stop; status checks probe TCP directly
  instead of shelling out; the testbed image installs site-canary before the meta-package.

### Acknowledgments

- Wen Guan: the TFSlice restructure (swf-monitor PR #45) and the fast processing workflow it serves.
- Dmitry Kalinkin: data agent deterministic-RSE uploads, prompt processing real-file mode, and the
  multi-workflow integration test (swf-testbed PRs #68, #66, #63).

## v40 (2026-07-25)

This release adds Snapper, which records subsystem-published operational state as a queryable history, with a
report page for browsing that history over time. At the end of the cycle the Snapper UI moved from swf-monitor
into the snapper-ai package, with the experiment-specific parts supplied by the host through a registration
interface. The cycle also installs the site-canary health checks, corrects the PanDA final-failure metric,
speeds up the PanDA tasks list, and fixes several failure modes in broker-dependent operations. These notes
cover the coordinated baseline repositories and the relevant `main` work in their peer repositories.

### Snapper (snapper-ai, swf-monitor, swf-testbed)

- The [snapper-ai](https://github.com/BNLNPPS/snapper-ai) repository holds the package: registered bounded
  components published by their owning subsystems, change-driven capture at aligned boundaries with periodic
  baselines, immutable full snaps, and temporal queries (latest, state-at, component history, changes-between,
  context-around). Query results carry actual snap times, provenance, and observer-coverage status, including
  recovery gaps recorded as immutable intervals.
- Three components are in production: System health in both scopes, testbed datataking state with per-namespace
  lanes discovered from the run records, and the epicprod PanDA activity projection with current in-flight job
  and task states by target site. A five-day commissioning read closed the initial measurement phase; capture
  now runs once per aligned boundary and logs only material events.
- The queries are exposed through read-open REST endpoints and five MCP tools, and the three registered event
  resolvers map to their authoritative services.
- The report page shows the recorded history: namespace lanes drawn as idle tracks with tiles for run activity,
  per-family curve panels sharing one time axis and crosshair, and a click-placed cut that renders the state at
  that instant as component cards. The cards and the lanes derive from the same run-record query so they cannot
  disagree. Zoom and cut state are carried in the URL. Window arrows step through the recorded history; an
  arrow is omitted only at the newest data or the earliest snap. All times are Eastern.
- On the testbed side, run lifecycle messages now update RunState and republish the datataking component, and
  the workflow runner clears execution and announced-run state on every exit path. Stale historical run and
  execution records were repaired, and a System check now reports any state record that claims activity without
  supporting evidence.
- The UI moved into the snapper-ai package. A host registers per-scope providers (curve extraction, labels and
  groupings, component cards rendered through a host template, activity lanes, reference resolution) and
  service hooks (preferences, configuration, scheduler status); unregistered pieces fall back to generic
  rendering. `docs/INTEGRATION.md` describes the integration steps with the swf-monitor integration as the
  example, and the repository includes report-page screenshots for both scopes.

### PanDA metrics and tasks list (swf-monitor)

- The final-failure metric was wrong: it counted failed job records with `attemptnr >= maxattempt`, but JEDI
  sets each job record's maxattempt equal to its own attempt number, so every failed record matched and the
  "final" rate equalled the all-failures rate. Jobs that failed and then succeeded on retry were counted as
  final failures. The metric now counts retry-exhausted input files from `jedi_datasets`, which matches what
  the PanDA monitor reports. The task pages, the failure-rate alarms, and the campaign analytics all use the
  corrected definition.
- Task pages and the tasks list now also show average retries per successful job (0 means every job passed on
  its first attempt), as a measure of how much retry churn sits behind the successes.
- The tasks list previously re-aggregated job counts from the PanDA database on every sort and page change,
  which took about two seconds for sorts on computed columns. The list is now served from a cached full-window
  aggregation rebuilt at most every two minutes; sorts and paging run against the cache and return in tens of
  milliseconds. The same caching mechanism (`docs/CACHED_PRODUCTS.md`) serves the error summary, which now
  reports average time-to-error per pattern and runs a single scan of the jobs tables.
- Tasks that PCS discovered and linked through the nightly sync or the association sweep were displaying the
  sweep's name as the task owner. The owner display and filter now fall back to the PanDA username for those
  tasks; `created_by` on the PCS records is unchanged.

### site-canary and operations (site-canary, swf-monitor, swf-testbed)

- The site-canary store, page, and site-health agent are installed in the shared environment and frozen into
  the release venv at deploy.
- Following an investigation of dropped messages, the System page gains an activemq-broker check (handshake
  latency, recent drops, heap, connections, dead-letter queue depth) with per-check Retry buttons that re-probe
  a single check through the operations agent. Production enqueues now retry across transient broker handshake
  failures, and the lightweight deployment warms the recycled application so the first external request after a
  deploy no longer times out.

### Platform, deployment, and peer mainline work

- The lightweight deployment syncs the snapper-ai package alongside pcs; the full deploy freezes it into the
  release venv. Campaign narratives list in reverse campaign order; the assessments list shows the narration,
  with verdict badges on the detail page; User Analysis navigation and cursor handling were fixed.
- swf-common-lib `main` (external contributions) added the `rucio_utils` package and removed the `mq_comms` and
  `rucio_comms` modules; the testbed agents switched to the package imports (#62). This work is folded into the
  baseline at the release boundary.
- swf-epicprod `main` added assessment crash handling: a run that dies before submitting its result is
  resubmitted once, and a labeled salvage report carrying the mechanical verdict floor is registered so the
  scheduled slot is never silently empty. The campaign analytics and progress summaries carry the corrected
  final-failure definition.

### Acknowledgments

- Dmitry Kalinkin contributed the swf-common-lib `rucio_utils` package, the retirement of the superseded
  `mq_comms` and `rucio_comms` modules, the common-lib CI workflow, and the testbed agents' switch to the
  package imports.
- Sakib Rahman reported the final-failure metric discrepancy and proposed the average-retries metric.

## v39 (2026-07-17)

This release defines the ePIC E0-E1 interface as understood in mid 2026 and turns the campaign-assessment design
from v38 into an operating production capability. The same cycle opens the PanDA user-analysis surface, adds the
master production dashboard and site compute-usage history, extends the MCP-based AI architecture, and resets the
Django migration epoch so fresh installations start from the schema the system actually runs. These notes cover
the coordinated baseline repositories and the relevant `main` work in their peer repositories.

### The E0-E1 Interface (swf-testbed)

- `docs/e0-e1-interface.md` is the working statement of the boundary between the detector/DAQ domain and Echelon 1:
  architecture, TF and STF dataflows, datataking state, latency, calibration and conditions, information and control
  interfaces, AI readiness, the testbed realization, and the development path toward the Streaming Computing Model
  report and the October 2026 review.
- The companion state-machine document defines states, substates, transitions, the relationship to E0 run control,
  and the proposed evolution toward a bilateral interface. A global-state SVG gives the model a single-page view.
- Source notes preserve the primary July 2026 workfest material, distinguish the DAQ and simulation senses of time
  frame, and connect event finding, data reduction, and the DAQ AI-readiness plan to the interface definition. The
  README now makes all three artifacts first-class testbed documentation.

### Campaign Assessments and Production Analytics (swf-epicprod, swf-monitor)

- The production-owned analytics library computes versioned campaign blocks for progress, Rucio arrivals, PanDA
  health, disposition history, action-stream activity, system status, and credential status. One rollup service
  supplies MCP, REST, assessment evidence, dashboard panels, and a deterministic `ok | attention | alarm` verdict
  floor; recorded analytics snapshots provide the historical comparison basis.
- Daily and weekly campaign reports now run through a production-side harness: it resolves target campaigns,
  assembles and renders the exact evidence bundle, submits the bounded LLM job to corun-ai, validates the returned
  artifact, and registers the accepted assessment. The daily reports the reporting window and the weekly is a
  standalone seven-day report; prior AI prose is not treated as evidence.
- Assessment reports retain source timestamps, failures, changed-dataset evidence, comparison manifests, and the
  generation report needed for factual audit. Human-facing report pages and linked production-stream notices expose
  the accepted artifact while hidden evidence and execution pages stay out of normal browsing.
- Completion dispatch and enforcement run through the production operations agent. A System-page freshness check
  detects any scheduled daily or weekly slot lost between trigger, corun execution, callback, enforcement, and
  registration instead of allowing a missing report to remain silent.

### Production Operations and Dashboard (swf-epicprod, swf-monitor)

- The production home gains **Nav | Ops** tabs. Ops is the master dashboard: bounded, linked panels for requests,
  configurations, campaigns, PanDA activity, science-data arrivals, AI assessments, AI proposals, and the production
  action stream. Panels are cached and independently revalidated; signed-in users can retain their default tab and
  drag-ordered panel layout across machines.
- The nightly catalog chain now opens with credential-expiry validation and includes the dataset-definitions sweep.
  Producing campaigns receive progress and analytics refreshes even when they differ from the nominal current
  campaign, and assessment completion carries measured run timing into the registered generation report.
- The production request composer gains an explicit background-selection panel with no background as the visible
  default, plus clearer confirmation and links from request identifiers to their data pages.
- Production MCP tools move to `swf-epicprod`, where their policy and subject resolvers belong, while the monitor
  retains the single MCP service and generic AI-content mechanism. Existing tool names remain stable. Hosted JLab
  and BNL Rucio access joins the MCP surface.

### User Analysis and Compute Usage (swf-monitor, swf-epicprod)

- The new User Analysis page brings together the unified PanDA queue set, per-queue job-wait weather, recent
  user-label task activity, the Production/Analysis global-share tree, and current executing and queued HS06 by
  share stamp. The accompanying design note records the verified dispatch mechanism, the 95/5 policy, queue
  unification requirements, site-steering options, and the measured responsiveness baseline.
- Site compute-usage history has selectable periods, per-site selection, a compute-share chart, and a share-sorted
  table, linked directly from PanDA activity. The chart and table refinements preserve readable labels and hovers
  across the full site set.
- The username page now serves both faces from one template: **My Workflows** lists the mapped PanDA user's recent
  tasks and **Account** provides the appropriate internal password form or external-face password link. The main nav
  displays the signed-in username.

### AI and System Visibility (swf-monitor)

- `docs/mcp-ai-backplane-v1.svg` places the deployed Echelon 1 MCP service in the larger machine–DAQ–global-computing
  backplane, with interactive assistants, DISpatcher, corun-ai analytics, standing agents, and future validation and
  control-room consumers. `MCP.md` carries the figure at the service boundary.
- DISpatcher moves to Sonnet 5 with high effort. Its response rule now recognizes direct address and acknowledgments
  that the message context calls for rather than relying only on mentions, while preserving silence for
  ambient human conversation. It reports its exact configured runtime model when asked.
- Questionnaire automatching moves from metered API calls to a subscription CLI delegate with tools disabled and
  credentials stripped from the subprocess environment. A run emits one linked production-channel summary instead
  of flooding the channel with one notice per match; detailed per-match records remain available for review.
- System status adds GitHub Actions visibility, aggregate channel-versus-DM bot usage, and campaign-assessment
  freshness. Development CI failures remain visible as warnings rather than turning the collaboration-facing System
  indicator red.

### Platform, Deployment, and Continuity

- `monitor_app`, `ai`, and `pcs` each collapse their historical Django migration chain into one current
  `0001_initial`. Existing production migration records are preserved, migration against `swfdb` remains a no-op,
  and a fresh database reaches the current schema without replaying obsolete history. The retired EMI-to-PCS deploy
  rename leaves the deployment path.
- Schema-diagram CI now installs the sibling applications it imports, carries every required package, uses a
  runner-writable temporary directory, handles the index definitions supported by PostgreSQL and django-dbml, and
  commits only real schema changes.
- Production deployment freezes `swf-common-lib` into the release venv alongside `swf-epicprod`; BaseAgent
  auto-activation respects an already-active virtual environment. Lightweight deployment correctly syncs the
  project-level static tree and performs its installed-PCS guard independently of the caller's working directory.
- The integration image installs `swf-epicprod`, closing the missing-PCS startup failure. `swf-remote` relays safe
  upstream redirects, proxies compute usage and the unified account page, and keeps its navigation synchronized with
  the monitor's Sites/Analysis structure.
- The external face is specified once in monitor code and once as the runtime SysConfig value, so a successor can
  re-establish it without a distributed code search. The new epicprod and devcloud succession documents inventory
  repositories, services, schedules, credentials, backups, operator-bound work, known gaps, and re-establishment.
- `SYSTEM_TICKS.md` records the design—not an implementation—for aligned periodic whole-system state records,
  including the data shape, collectors, writer, retention, and future page/MCP/AI consumers.
- A dedicated [release-preparation guide](docs/releases.md) now defines the vNN repository boundary, how mainline
  peer and contributor work is folded in, how to review against the previous baseline, and the coordinated notes and
  PR procedure.

## v38 (2026-07-10)

This release factors (part of) the production domain into its own repository. the PCS application and the epicprod documentation now
live in [swf-epicprod](https://github.com/BNLNPPS/swf-epicprod), a peer application of swf-testbed, and the core
repositories consistently express the framing: swf is the brand, swf-testbed and swf-epicprod are its applications,
and swf-monitor and swf-common-lib are the common platform they ride on. Nothing changes for users — all pages,
URLs, APIs, and tools are unchanged.

### swf-epicprod — the Production Domain Repository

- `docs/ARCHITECTURE_MAP.md` is the plan of record for the code organization: each platform and production
  component's home, destination, and consumption interface, with the placement test, the mechanism/policy split for
  borderline components, and the migration order. Existing components migrate case by case, when the alternative is
  substantial new work landing in swf-monitor.
- The PCS application moved in with its identity preserved — import path, app label, and database tables are
  unchanged — so settings, URLs, cross-app imports, and migration history required no changes. PCS ships as an
  installable Django application consumed by the swf-monitor runtime, editable in the shared development venv and
  frozen non-editable into the deployed venv at deploy time.
- The epicprod documentation set (the PCS docs, the EPICPROD set, JEDI integration, campaign continuum,
  commissioning relaxations) moved in with its figures. Every moved document leaves a permanent stub at its old
  path, so existing bookmarks and references resolve. The repository is solo-maintained on `main`, outside the
  coordinated baseline branch set.

### Platform (swf-monitor, swf-common-lib, swf-testbed)

- swf-monitor's README, guidelines, and doc index state its platform role — the common monitor, web, and database
  services, serving the testbed and epicprod, hosting production applications installed from swf-epicprod — and its
  documentation now covers the platform services alone. The action stream documentation is renamed
  `ACTION_STREAM.md`: the stream machinery is platform, with epicprod its principal user.
- swf-common-lib's README describes the library of the swf platform, serving both applications.
- swf-testbed's installer and installation guide carry the four-repository layout; a fresh environment now installs
  swf-epicprod alongside the core three. The testbed README places the testbed in the swf application family.
- The swf-monitor deploy freezes swf-epicprod into the deployed venv (invoking pip as `python -m pip`, since a
  copied venv's pip script operates on its source venv), and the lightweight deploy syncs PCS from the swf-epicprod
  tree onto the deployed venv's installed copy.

### Campaign Assessments Design (swf-epicprod docs)

`EPICPROD_ASSESSMENTS.md` is the design for scheduled nightly and weekly LLM assessments of producing campaigns:
corun-ai executes under its own credentials and configuration; a campaign analytics library carries the
deterministic computation and serves the dashboard, the assessor, and a campaign-status MCP tool; assessments
follow a versioned artifact schema with a structured block, bounded prose, and a standalone narration for thin
delivery channels; the harness enforces the schema and resolves every scheduled slot to a visible outcome. This is
the charter for the next cycle's work.

### Acknowledgments

Folded in from main: **Dmitry Kalinkin** — a GitHub Action verifying agent operability against swf-monitor (#36).

## v37 (2026-07-10)

This baseline completes the first end-to-end pass of ePIC automated production. A production request enters through deterministic intake — the new request composer (part of this release) or automated import from the existing questionnaire — rather than a hand-tended spreadsheet; PCS composes it into configured tasks; a continuum of campaign catalogs map to ePIC's monthly cadence; the production operations agent submits to PanDA and records each physical attempt; produced data is reconciled from Rucio back onto the campaign catalog; and campaign succession runs as a reviewed AI proposal set — an LLM digests the production meeting record and drafts the disposition set that seeds the next campaign, with an operator approving every disposition. The connective tissue — structured action logging, live policy, alarms, narratives — is also here.

### The Campaign Continuum (swf-monitor)

One curated catalog now spans every campaign, with lifecycle as an attribute rather than separate views:

- **Physics configurations and editions**: the campaign-invariant identity behind dataset editions (physics tag + evgen identity + background + sample variant) is resolved by a dedicated module with a never-guess policy — where a bound tag and the observed path conflict, the path wins and the edition is flagged; unresolved configurations can never falsely merge.
- **Campaign instancing**: a plan/execute step mints the next campaign's editions from the current catalog, honoring per-configuration dispositions, with a review panel on the producing tab and truthful post-run reporting. Disposition resolution is configuration-wide, not per-row.
- **Propagation dispositions**: continue / hold / final per physics configuration, recommendations by AI based on plan analysis but flipped only by humans, each flip carrying a required comment into an append-only history; bulk catalog action with badges on non-continue rows.
- **Requests over physics configurations**: production requests bind to the configuration identity and project onto campaign editions, imported and composed requests alike.
- **Lifecycle surfaces**: a symmetric tab strip over past / last / current / producing / future; producing is derived from live Rucio arrivals, never stored; one-click promote rotation; the future tab detects the coming campaign from pending disposition batches (as determined from e.g. the LLM analyzing presentations at Physics, S&C planning meetings, as in the case of the July 8 meeting) and applies the instancing treatment on detection.
- **Firsthand Rucio reconciliation**: a producing campaign's records track Rucio directly — known DIDs refresh counts and replica status, unknown DIDs resolve to physics configurations before any row is created; the arrivals sweep watches all campaigns with one shallow query per root, and the past-campaign ingest runs as a nightly chain step.
- **Edition data pages**: every physics configuration navigates to its per-campaign Rucio data — real DIDs, files, volume, per-RSE replica status — linked from the catalog, the compose view, and the physics-configuration view.

### AI Proposals (swf-monitor)

The AI proposal subsystem is v1-complete and campaign succession is its first production use: the LLM proposes, a human decides, execution is deterministic.

- `src/ai/` is a first-class Django app with a canonical proposal ledger, queue page, and stable references (`cp-N`) usable from the bot MCP surface.
- The catalog is a first-class decision site: proposal blocks on the compose detail, left-panel badges, decision quality recorded on approval, and an undo verb that returns a row to pending with an unwind-complete record.
- AI presence follows one visual convention — bordered lavender blocks, purple titles only on AI pages — and the AI marker follows the voice of the artifact, not its authorship.

### Campaign Narratives (swf-monitor)

Campaign narratives are the human record of each campaign's intent and outcome: a collapsible narratives page with detail pages, comments, expert editing in the house style, a publish control, and a version lifecycle replacing draft/locked. Conventions are documented in `EPICPROD_NARRATIVES.md`. These may be created by LLMs, as in July, when an LLM analyzed presentations at the July 8 PS&C meeting and produced general and 26.07 specific campaign narratives which will guide automated daily and weekly assessments of the campaign.

### The epicprod Action Stream (swf-monitor)

Every substantive epicprod action — agent handler, MCP tool, web-tier operation — now records one structured record with outcome, duration, requesting user, and failure reason, giving the system a single operational memory:

- **Sublevel and live axes**: each action declares its importance and live-stream recommendation; the effective live policy is a SysConfig override editable on the live-policy page; the Logs page carries the live stream view, importance thresholds, and user/instance/module filters.
- **SysConfig**: database-backed system configuration with a System-page editor; reads are read-or-seed, so every key is visible at its default — no hidden knobs.
- **Nightly catalog sync**: a cron-enqueued chain — CSV import, questionnaire import, association sweep with auto-intake of direct `group.EIC` submissions (adopted tasks, the standing born-vs-adopted migration metric), Rucio output snapshot, EVGEN assimilation, questionnaire automatch, match cache, progress refresh — each step logged with measured durations.
- **Questionnaire automatch**: standing LLM matching of requests to tasks with batched calls, an exact-beam rule enforced in code, and event-driven rescans.
- **Alarms on the stream**: catalog-sync freshness and payload-fetch-rate alarms; alarm email moved to the BNL SMTP relay.
- **epicprod-live Mattermost publisher** posting as a dedicated bot account, and the PanDA bot renamed to DISpatcher (the ePIC-chosen name) with an expanded MCP tool admission list.

### Production Request Composer (swf-monitor)

`/pcs/request/` is the native production-request intake on the path to replacing the Google Form. A requester describes the physics in plain terms and the page shows, live, the matching configurations the system already has — adopting one records the same configuration anchor the CSV import writes. PWG and DSC are distinct fields carrying the official collaboration lists (the five physics working groups; the fifteen detector subsystem collaborations, grouped by region) with an Other escape; contact fields prefill from real user data; submission is external-safe through the devcloud proxy and gated by login. The composer is also the first "my epicprod" surface: a signed-in user's previous requests are the starting point for the next one.

### PanDA Task Operations and Job Diagnosis (swf-monitor)

- Physical PanDA attempts are first-class: `PandaTasks` records every submission, `.tryN` names give each whole-task rerun its own PanDA task and Rucio namespace, and the compose page exposes the three native operations — add another retry, restart-and-retry failures, rerun entire task — gated by PanDA task state.
- Job pages gained a study action with cached diagnosis; ePIC production job diagnosis surfaces in the task job list; payload logs are fetched before study and `.tryN` propagates to payload outputs.
- Task and job parameter rendering was cleaned throughout: linked URL parameters, text-view transpath links, content-sized tables, zero counts without state color.

### AI Assessments (swf-monitor)

Append-only AI assessments extend to production campaigns as a subject type, are stored as corun-ai artifacts with the local mechanism retained for migration, and carry review comments and quality metadata with standard retrieval through MCP.

### Platform and Operations (swf-monitor)

- **SSE serves from the ASGI worker** — the durable fix for the pinned-worker 503 outages; long-held streams no longer occupy mod_wsgi workers.
- **Nightly swfdb backup** with built-in integrity verification.
- **Catalog page-load containment**: the current-campaign table, campaign progress, and questionnaire matches are cached with nightly rebuild and activity-triggered refresh; page-load work is instrumented and bounded.
- **Deployment**: the lightweight deploy covers the ai app; the full deploy restarts the prod-ops agent; a pre-commit checks script encodes the compile/system-check/template-lint gate.

### UI Standards (swf-monitor)

- One button-role convention everywhere: solid variants act, outlines are reserved for stateful toggles.
- Operator actions are visible but inactive for non-operator viewers — every viewer sees what operators can do.
- Timestamps display in Eastern time throughout; editors fit the visible window; dropdown group headers render high-contrast in any browser theme.
- Generators display in their authors' spelling (BeAGLE, EpIC); Q² range labels parse in both the `1to10` and `1_10` spellings by value.

### Documentation and Diagrams (swf-monitor)

- New diagrams: the epicprod system overview, the operations automation loop, and the action stream.
- README, CLAUDE.md, and PCS.md point to the official ePIC WFMS documentation (<https://epic-wfms-docs.readthedocs.io>); the external-access contract now states the proxy catch-all reality; corun-ai naming is used throughout.

### swf-testbed

- Documentation points to the official WFMS documentation; the baseline branch reference is version-free; an E0–E1 workflow schematic was added.
- Folded in from main (merged during the cycle): integration-test refactor into a `workflow_call` with explicit per-repo checkout and CI on the baseline branch, `data_agent` rucio_comms cleanup, STF-file status polling in the prompt-processing workflow with configurable interval and timeout, processing STF files no longer reclaimed, and user-testbed start for prompt processing via MCP.

### swf-common-lib

- README points to the official WFMS documentation.

### Acknowledgments

Direct-to-main contributions folded into this baseline: **Dmitry Kalinkin** (integration-test `workflow_call` refactor, explicit checkout repos, `data_agent` cleanup, CI on the baseline branch) and **Zhaoyu Yang** (STF-status polling in prompt processing, processing-file reclaim fix, MCP user-testbed start).

## v36 (2026-06-21)

### EpicProd Production Workflow Shell (swf-monitor)

The production landing page and header navigation were rebuilt around the actual EpicProd workflow boundaries:

- **Production Requests** — questionnaire/request intake, explicitly separated from PCS.
- **Physics Configuration System** — physics tags, physics category numbering, generator configurations, simulation/reconstruction/background tags, datasets, submission templates, and submit-ready tasks.
- **Production Campaigns** — campaign catalogs spanning current, past, and future campaigns.
- **PanDA Execution** — live task/job browsing, diagnostics, queues, error summaries, and Alarms.
- **Validation** — placeholder workflow column reserved for the next integration.

The header now keeps active items as normal links while using intensity to show the current section, avoiding layout shifts from bold text. PCS highlighting is constrained to real PCS pages, requests no longer light up PCS, and the System menu consolidates System Status, Admin where appropriate, and About while preserving status color both in the top bar and dropdown.

Page chrome was tightened across the production UI: compact title spacing, consistent title font sizes, standard Eastern build-time display, cleaned queue formatting, and clearer filled action buttons for PanDA activity error/diagnostic actions.

### Production Request Questionnaire Intake (swf-monitor)

Production request questionnaire import became first-class request intake, not part of PCS:

- Questionnaire list/detail pages with request-id links, contact metadata, generator/event filters, raw metadata inspection, and support for long event requests.
- Import script and REST API for loading questionnaire responses.
- Match-management support so questionnaire requests can be connected to downstream production planning.
- Devcloud import controls are hidden on the external face where they are not operationally valid.

### PCS Identity, Tags, and Compose Workflow (swf-monitor)

PCS advanced from tag/catalog browsing toward a coherent configuration system with stable composed identities:

- Dataset and task identity now uses composed names rather than transient internal IDs; MCP wrappers, URLs, detail links, and task action buttons were aligned around that identity.
- Background tags were added as a real tag axis, with import/backfill support and compose UI integration.
- Physics schema coverage was expanded so imported catalog rows can map cleanly onto physics tags, including background, detector/version, beam, species, Q2, and related axes.
- Imported catalog rows are adopted into the editable draft lifecycle instead of remaining as legacy import records.
- Draft-by-default tag/task lifecycle: objects can be composed and iterated in draft form, then locked at submission.
- The compose views were renamed and polished, with two-panel lists, sort toggles, identity-keyed navigation, used-by lists, and consistent action visibility.
- PCS catalogs now classify future/current/past releases correctly, display tags more consistently, and surface EVGEN input matched/unmatched populations.

### Production Operations Agent and Automated Submission (swf-monitor)

The production operations agent is now the execution boundary for EpicProd write actions on the BNL side. Browser-facing pages request work through external-safe API triggers; the agent performs the privileged or long-running operation in the production environment and reports completion back to the UI.

- EVGEN submission is routed through the agent rather than fragile page POSTs.
- Submit buttons in PCS produce the production task envelope, call an external-safe API trigger, and report outcomes through SSE completion events.
- Task submission metadata is carried through task JSON so submitted tasks can show actions and submission state.
- Submission artifacts now use the true Rucio DID for `outDS` and `taskName`, with tag-based LFN templates carrying `$PANDAID` for per-file uniqueness.
- Command previews and task submission specs are server-authoritative, regenerated from current PCS state rather than hand-maintained client text.
- `record-submission` is idempotent and the submit-readiness gate is visible before lock/submission.
- Payload-log retrieval and caching were hardened, with live page updates via SSE instead of reload loops.
- Cleaner-killer cron runs standalone with explicit prod environment parsing and a bounded restart policy.

### Rucio, Catalog, and Data-Lineage Integration (swf-monitor)

The production catalog can now assimilate and reconcile external EVGEN inputs and produced outputs:

- JLab Rucio EVGEN input snapshots are imported into the PCS catalog and matched against requested datasets.
- A self-hosted Rucio DID detail page links catalog output DIDs to local inspection.
- Rucio snapshot writes use the configured temporary path, preserving the agent write-path boundary.
- Documentation now records the data-lineage model and the external-face write-action contract.

### PanDA Monitoring and System Status (swf-monitor)

PanDA monitoring pages received focused operational upgrades:

- Task and job detail pages now prioritize payload logs, owner information, monitor links, composed task names, and expanded context.
- PanDA activity grouping, filter behavior, query counts, time windows, and transformation-viewer rendering were refined.
- Error, diagnostic, queue, job, and task pages were brought into the streamlined production page layout.
- System Status was added as a first-class monitor page and production nav item, with stale-threshold documentation and refresh tooling.
- ePIC production job-file inventory was added, including model, sync command, and supporting docs.

### Production Alarms Moved to swf-monitor

The production alarm system moved from `swf-remote` to `swf-monitor`:

- Alarm dashboard, editor, event detail, run reports, team editor, and standalone runner now live in `swf-monitor`.
- Alarm configuration, events, engine runs, teams, and history now use monitor-side state rather than the remote instance.
- Existing alarm state was imported from the remote instance: 2 contexts, 17,554 entries, and 38 versions.
- The runner installs as a standalone venv under the monitor deployment, writes state to monitor Postgres, and sends email through AWS SES using `boto3` until BNL mail delivery replaces it.
- Alarm helper packaging was cleaned up and install permissions were hardened.
- `swf-remote` now proxies `/prod/alarms/...` from monitor; its old alarm code is retained only for rollback/reference, with old cron disabled.

### Access, Deployment, and Documentation (swf-monitor)

- Read-only production pages are open by default; writes and sensitive actions remain gated.
- Login preserves `?next=` so users land on the requested page after authentication.
- Apache config and deployment docs were updated for the current production shape.
- New and revised docs cover EpicProd operations, the ops agent, SSE push, validation planning, questionnaire ingest, background tags, external access, Postgres MCP, system status, and alarms.

### MCP Runtime Stability (swf-monitor)

The monitor completed the move away from `django-mcp-server` for the streaming MCP runtime. The FastMCP/Starlette path replaces the freeze-prone Django integration that had been causing monitor stalls under MCP client load; the v36 branch also pins the relevant Starlette dependency and removes the old migration-smoke cruft.

The practical result is operational: MCP remains available without tying up the main Django request path, and the freezes seen before the migration have not recurred in production use.

### Agent Background Execution (swf-common-lib, swf-testbed)

`BaseAgent` now has opt-in background execution for long-running handlers. Agents that block on subprocesses or slow REST / Rucio / xrootd calls can offload that work to a bounded thread pool with `run_in_background(...)`, keeping the STOMP receiver thread responsive for later messages and liveness traffic.

The behavior is deliberately opt-in: existing agents that do not call it behave as before. For consumers that do opt in, the wrapper keeps PROCESSING/READY state correct while background work is in flight, logs worker exceptions, supports deduplication by work key, serializes bus sends from worker threads, and drains workers during shutdown. The first production consumer is the EpicProd operations agent; the design rationale is documented in `swf-testbed`.

### swf-testbed Notes

- MCP local configuration now carries bearer-auth configuration for the shared token path.
- Installation docs record the requirements-to-dev-update-to-production dependency chain.
- Release-note terminology was cleaned up to use Compose rather than the retired Workbench name.

## v35 (2026-05-20)

### ePIC Production Task Catalog (swf-monitor)

A new dynamic catalog of ePIC production tasks under PCS. The catalog imports the canonical `epic-prod/datasets.csv` request manifest, joins it against live Rucio output, and presents the campaigns through three lifecycle tabs:

- **Past** — completed campaigns, year-grouped Release navigation with All 2026 at the front, Stage column and Stage filter, faceted filters derived from the DID path (Geometry / Beam / Physics / Q² / Species / Energy), unit-aware Energy sort, NC/CC folded into the Physics facet.
- **Current** — the active 26.x release. Faceted filters on Geometry / Beam / Physics / Q² / Species / Energy / Priority / Nevents / Generator, with a Rucio arrivals timeline at the top of the page in two stacked panes (datasets and output TB) on 12 h bins. A one-click **Make current** button promotes the requested release. **Update from Rucio** refreshes the live JLab snapshot of current-campaign output in ~12 s (parallelized down from ~80 s).
- **Last** — a clean, frozen Past variant that pairs a release selector with the matching Rucio timeline. Suitable for quick "what landed in the last cycle" inspection without filter state.

Each catalog row carries the full request line in the Dataset cell: Campaign, Input dataset path, Sample (Generator / version), Description with the issue link, an Output rollup that summarises Simu / Reco file counts and bytes by RSE with an **Incomplete file counts** indicator, plus Nev (M), Backgd / New / pTDR / early flags and Priority. Filters are live (no Apply button). The "Past output mode" surfaces subsequent request↔Rucio matching with a disclosure pane for unmatched requests so it is obvious which requested datasets have not yet been produced.

`https://epic-devcloud.org/prod/pcs/tasks/catalog/`

### Two-Panel Compose View (swf-monitor)

`/swf-monitor/pcs/tasks/compose/?tab=tasks` opens a two-panel sibling of the catalog: a concise left list of the current campaign's tasks, and a right pane with full detail and (for owners) Edit / Copy / Delete actions. The two views are interchangeable siblings — the catalog is for bulk inspection, compose for detail and editing — and a task can be opened in either from anywhere it appears.

- **Left rows.** PWG chip, dataset path with the standard `/volatile/eic/EPIC/` prefix elided (full path on hover), status, priority, sample, Nev, and Bg / New / pTDR / ES / Other flag pills. The title row never wraps, so row height is predictable as the list is scrolled.
- **Collapsed filter bar.** Fourteen facet titles — Status, Requestor, Sample, Submission, Priority, Nev, Geom, Beam, Physics, Q², Species, Energy, Output, Flags — wrap into one row at the top; clicking a title expands only that facet's values. Filter state is mirrored in the URL so a filtered view is bookmarkable.
- **Right pane.** For CSV-imported tasks the dataset's auto-generated Physics / EvGen / Simu / Reco tags are placeholders and are no longer rendered — the panel instead lists the real physics characterization carried in `overrides.csv_import` (Sample, Geom, Beam, Physics, Q², Species, Energy, Nev, Background, Detector). Non-CSV tasks retain the original tag table. The panel title is the dataset path (matching the compose-list row), never the internal `csv_import.<slug>` key.
- **Cross-linking.** Catalog Input links and the dataset-detail "Used by Production Tasks" lists now land in compose with the row preselected, so navigation between bulk and detail views is one click in either direction.

### PCS — Submission Path, Intake, MCP Wrappers (swf-monitor)

PCS now owns the full path from a CSV request to a submitted PanDA task.

- **Submission artifact endpoint.** `GET /swf-monitor/pcs/api/prod-tasks/command/?name=<task>&fmt=<format>` regenerates the submission artifact from current PCS state on every call (no DB writes), with `fmt` in `condor | panda | jedi | dump`. The companion `pcs-task-cmd` CLI (introduced in v34) drives JEDI submission with no Django imports or DB credentials.
- **External EVGEN dataset support.** Register an external generator-level dataset and link it to a task as an input; `ProdConfig.workflow_mode` distinguishes `external_evgen` and `internal_evgen` flows.
- **Task-dataset relations** (input / output / intermediate) are schema-free lists on the task, with a one-shot backfill script linking legacy `csv_file` records to their input Dataset rows.
- **REST intake endpoints** (`datasets/intake/`, `prod-tasks/intake/`, `link-input/`, `set-status/`, `record-submission/`) carry lifecycle gates and double-submit guards; each is exposed as a peer MCP tool so PanDAbot and other clients can drive intake without constructing REST queries.
- **Catalog backend** acquires `Campaign` and `ProdRequest` models, a `services` layer, an admin surface, and doc cross-refs.

### Catalog Documentation and Roles

Two design documents under `swf-monitor/docs/`:

- **`EPICPROD_TASK_CATALOG.md`** — data model and view conventions for the catalog.
- **`PCS_DATASET_REQUEST_WORKFLOW.md`** — planning workflow from a PWG/DSC physics request through Compose to running tasks, including the dynamic public catalog direction.

A new short section, **Roles and Approval**, captures the design intent that once PCS is integrated with the ePIC phonebook and COmanage, role assertions will gate authoring vs publication: PWG members author Physics Configs within PCS-enforced templates, and production managers approve before propagation to automated production.

### MCP Server Migrated to FastMCP (swf-monitor)

The streaming `/swf-monitor/mcp/` endpoint (isolated on its own ASGI worker in v34) is migrated from `django-mcp-server` to a standalone FastMCP ASGI entrypoint. The cutover was staged behind parity smoke probes against the live django-mcp service so tool semantics did not change. Worker count is raised from 2 to 20 so dozens of concurrent MCP clients fit cleanly on a single host. POST-only enforcement and Bearer-token authentication are in place; the pandabot and testbed-bot now thread `MCP_BEARER_TOKEN` through to the new mount.

### PanDA / BigMon Polish (swf-monitor)

- **Task aggregates.** `nrunning`, `nretries`, `nfinalfailed`, and a derived `computed_finalfailurerate` are joined in by every PanDA task query and surfaced on the task list and detail views. `panda_list_tasks` default limit raised from 25 to 500.
- **Cell-fill state colors** applied consistently across BigMon-equivalent pages. Copy-ID buttons on identifier cells. Near-zero-latency Bootstrap tooltips. Uniform Eastern-time clock across all timestamp columns.
- **Read-only REST API for tasks / activity** with per-task job counts — drives the UI and is also available to external scripts.

### PanDAbot (swf-monitor)

- **corun-ai completion notifications** integrated; bot commentary on a job routes to the originating Mattermost thread rather than the channel.
- **DID-specific Rucio rule lookup** so a question about a specific dataset finds its replication rules without an LLM tool-search round trip.
- **Reply discipline.** Direct `@PanDAbot` mentions now require a substantive reply (silence-only variants are flagged). Plain channel chatter no longer reaches Haiku. ePIC campaign Rucio scope handling fixed.

### Workflow Runner — Script Logs Identified Correctly (swf-testbed)

Logs emitted from inside workflow scripts (`stf_datataking.py`, `prompt_processing.py`) now record their source under `module=workflow_runner` rather than the Python sentinel `<string>` (which arose because the runner used `exec()` on a code string with no synthetic filename). Filtering and searching workflow logs by module works as expected. *Thanks to Zhaoyu Yang for the diagnosis and fix.*

### Agents and Testbed Infrastructure (swf-testbed)

- **New `fast_processing` agent** with operator-facing documentation (`docs/fast-processing-workflow.md`); a companion `docs/prompt-processing-workflow.md` is also added. *Thanks to Wen Guan.*
- **Configurable STF folder** for the prompt-processing workflow via `prompt_processing.toml`; **run number in the logger** so testbed log lines can be associated with the corresponding PanDA task id. *Thanks to Zhaoyu Yang.*
- **Per-run isolation of supervisord control sockets** — multiple users can now run testbeds concurrently on the same host without `/tmp` collisions. `prompt_processing_agent.py` respects `PANDA_NICKNAME`. The earlier namespace hack is reverted in favour of the proper workflow-namespace fix. *Thanks to Dmitry Kalinkin.*
- Several Wen Guan fixes: TF-slice handling, core count, run-imminent worker deduplication, message-header conventions, fastmon default filesize, workflow-namespace correction, and the supporting `define headers for sending messages` series.

### Containerization and CI

- **Dockerfiles** for both `swf-testbed` and `swf-monitor`, plus a reworked `docker-compose.yml` covering the full local-development stack. *Thanks to Dmitry Kalinkin (`swf-testbed#46`, `swf-monitor#32`).*
- **GitHub Actions integration-test workflow** for `swf-testbed`. *Thanks to Dmitry Kalinkin (`swf-testbed#48`).*
- **swf-monitor connects only to PanDA / iDDS databases when credentials are present** — clean out-of-the-box install for users who don't need the PanDA join. *Thanks to Dmitry Kalinkin.*

### swf-common-lib

- STOMP declared as an explicit dependency in `pyproject.toml`. *Thanks to Dmitry Kalinkin.*

## v34 (2026-04-21)

### Streaming MCP Moved Off mod_wsgi (swf-monitor)

The `/swf-monitor/mcp/` endpoint now runs on a dedicated ASGI worker (uvicorn, `swf-monitor-mcp-asgi.service` on `127.0.0.1:8001`) behind Apache `ProxyPass`. Everything else (`/about/`, `/api/`, `/accounts/login/`, PCS, static files) stays on mod_wsgi.

**Why:** `django-mcp-server` uses Starlette's `StreamableHTTPSessionManager`. Under WSGI, each streaming MCP session holds a thread via `async_to_sync` for the full session lifetime. A handful of concurrent MCP clients (OpenCode, Claude Code CLI, Ollama-backed scripts, python-httpx — any streamable-HTTP MCP client) was enough to saturate the pool and 503 every dynamic URL on the site. Isolating `/mcp/` on an async worker removes that failure mode from the main app.

**What changed operationally:**

- mod_wsgi tuned for burst resilience: `threads=30`, `listen-backlog=500`, `queue-timeout=30`, `inactivity-timeout=300`, `graceful-timeout=15` — no `request-timeout` (would truncate `/api/messages/stream/` SSE long-poll).
- Proxy tuned for streaming: `timeout=3600 keepalive=On disablereuse=On`, `proxy-sendchunked`, `no-gzip`, `CacheDisable` on `/mcp/`.
- `swf-monitor-mcp-asgi.service` systemd unit added (`Restart=always`, 2 uvicorn workers).
- `src/swf_monitor_project/asgi.py` cleaned up — removed dead `mcp_app.routing` import (the module was replaced by the `mcp_server` package long ago; ASGI entrypoint was quietly broken).

### Apache Config Auto-Sync on Deploy (swf-monitor)

`apache-swf-monitor.conf` in the repo is now the source of truth. `deploy-swf-monitor.sh` diffs it against the live `/etc/httpd/conf.d/swf-monitor.conf` on every deploy; if different, it backs up live, installs from the release, validates with `httpd -t`, and rolls back on failure. The Apache reload that happens every deploy (to recycle mod_wsgi for new Python code) picks up any conf change along with it.

**Why it matters:** there was a 6-week drift — the Mar 11 `dce7abf` fix for MCP IP restriction was committed to the repo but never reached live Apache because nothing copied it. `setup-apache-deployment.sh` regenerated the conf from a hardcoded heredoc (that had drifted from the repo canonical), and `deploy-swf-monitor.sh` didn't touch Apache conf at all. Closed: setup script now `cp`s `apache-swf-monitor.conf` and splits the dynamic `LoadModule` line out to `/etc/httpd/conf.modules.d/20-swf-monitor-wsgi.conf`.

**ASGI worker is also recycled on every deploy** — uvicorn loads code once at startup, so fresh Python code requires a restart. Bots already follow the same pattern (conditional on bot-specific code change).

### PanDA Mattermost Bot — Multi-Server MCP with Progressive Tool Loading (swf-monitor)

The PanDA bot now orchestrates across **seven external MCP servers** plus the local swf-monitor MCP, selecting tools based on the user's question. New integrations:

- **LXR MCP server** (`github.com/BNLNPPS/lxr-mcp-server`, new this release) — EIC code browser cross-reference. `lxr_ident` (definitions + references), `lxr_search` (ripgrep across repos), `lxr_source` (read source with line numbers), `lxr_list` (browse directories).
- **uproot MCP server** (`github.com/eic/uproot-mcp-server`) — inspect ROOT files: list branches, read arrays, sample contents.
- **JLab-Rucio and BNL-Rucio MCP servers** — query Rucio for EIC datasets, replicas, and rules.
- **GitHub MCP server** — now uses the `epic-capybara` service account with write access for bot-driven automation on EIC repos.
- **epicdoc** — RAG search over ePIC documentation (`epic_doc_search`, `epic_doc_contents`). Runs in-process inside the bot (not as a separate MCP server, not inside WSGI — initial attempt to host it in WSGI brought the monitor down and was moved; see the debugging notes in the 2026-03-31 assessment).

With that many tools, "send the whole catalog to the LLM every turn" stops working. Two new techniques address that:

- **Progressive tool loading via semantic similarity.** For each user question the bot embeds the question and ranks tools by server-prefixed cosine similarity, auto-truncating at a score cliff. The LLM sees a small, relevant slice rather than all hundreds of tools — and the rank is preserved through the display so the LLM can judge relevance.
- **3-tier tool awareness.** Every tool is visible by name + one-line catalog entry in the system prompt, so the LLM knows the full surface area exists at minimal token cost. Detailed schemas are fetched only for tools the LLM explicitly selects via `select_tools`. Server and suggestion context carries forward across thread turns, so follow-ups don't re-select from scratch.

**Other bot improvements:**

- **System prompt externalized** to `monitor_app/panda/system_prompt.txt` and re-read on every message — prompt iteration no longer requires a bot restart.
- **DPID detection hardened.** For job/task questions the bot verifies that any Data Provenance ID in the reply came from actual tool output before letting it through. Detection is now line-based and format-agnostic; trigger word **AND** a matching ID must both be present.
- **Bamboo log analysis** integrated into `panda_study_job` for failed jobs — surfaces Harvester pilot-log analysis automatically when filebrowser lookup fails. Exposed to the LLM via an explicit `log_analysis` field the bot is instructed to surface.
- **Response style rules** in the system prompt curb overenthusiastic replies (e.g., verbose explanations when a one-line answer suffices).
- Server-side matplotlib plot rendering, nightly cron scripts to auto-update each MCP server repo.

### New swf-monitor MCP Tool: `panda_harvester_workers`

Live Harvester pilot/worker counts via bamboo's `askpanda_atlas`. Useful for "what pilots are running right now?" without needing to grep through Harvester logs.

```python
panda_harvester_workers(status='running', site='NERSC', resourcetype='SCORE', days=1)
```

Returns totals plus breakdown by status, site, and resourcetype. Clean, LLM-friendly response format.

### PCS — Compose UX Polish + Programmatic Submission Path (swf-monitor)

**Compose pages (Physics/EvGen/Simu/Reco tags, Datasets, Prod Configs, Prod Tasks):**

- Uniform button styling — all filled (solid) variants, dark-green accent on live edited values, consistent New-button placement in the left panel across all compose views.
- Breadcrumbs and Cancel buttons point to compose views instead of the legacy list views.
- Name-based URL params so compose views are bookmarkable and deep-linkable.
- Owner-only edit enforcement on production configs (same discipline as tag edits).
- Edit / Copy / New buttons no longer silently fail on prod config compose (previous type-argument mismatch fixed).
- Compose panels for `command` and `taskParamMap` grow to fit content instead of forcing horizontal scroll.
- Fixed type-argument mismatch in compose URL sync.

**Production Tasks — submission artifacts:**

A single read-only endpoint regenerates a task's submission artifact from current PCS state on every call (no DB writes):

```
GET /swf-monitor/pcs/api/prod-tasks/command/?name=<task_name>&fmt=<format>
```

| `fmt` | Contents |
|-------|----------|
| `condor` | env-prefixed `submit_csv.sh` command |
| `panda` | `prun` command |
| `jedi` | `taskParamMap` for `Client.insertTaskParams()` |
| `dump` | Full view: task + dataset + all four tags + prod config + effective config |

The parameter is `fmt` because DRF reserves `format` for its own content-negotiation.

**New CLI `pcs-task-cmd`** — stdlib-only Python client over that endpoint. The recommended way for production operators and automation to fetch submission artifacts (no Django import, no DB credentials):

```bash
# Inspect a task
pcs-task-cmd <task_name> --format dump

# Submit to JEDI (requires valid PanDA auth)
pcs-task-cmd <name> --format jedi | python -c '
import json, sys
from pandaclient import Client
print(Client.insertTaskParams(json.load(sys.stdin)))
'

# Pipe Condor command into bash
eval "$(pcs-task-cmd <name> --format condor)"
```

Environment: `SWFMON_URL` (default `https://epic-devcloud.org/prod`), optional `SWFMON_TOKEN` for non-public deployments.

**JEDI taskParamMap now surfaced on task detail** — `build_task_params()` renders the full param map users will submit, viewable and copyable directly from the compose page.

### Deploy-Script Improvements (swf-monitor)

- **`swf-monitor-mcp-asgi.service` restart step** — always restarts on deploy (uvicorn needs it).
- **Apache conf sync** — described above.
- **Shared HuggingFace cache** — `deploy-swf-monitor.sh` ensures `/opt/swf-monitor/shared/hf_cache` exists with open perms and appends `HF_HOME=` to `production.env` if missing. Bamboo and epicdoc reuse the cache across processes.
- **Bot restarts after health check, not before** — avoids killing bots mid-request if Apache comes up broken.
- **Nightly cron** (`nightly-update-mcp-servers.sh`, `nightly-update-epicdoc.sh`) — auto-updates sibling MCP-server repos and re-ingests ePIC documentation into epicdoc's ChromaDB store.

### PanDA Production Monitoring — Job Deep-Dive Enhancements (swf-monitor)

- **NERSC portal log URLs** surfaced for Perlmutter jobs in `panda_study_job` — clickable links to the NERSC job portal alongside existing Harvester log URLs.
- **Bamboo log analysis** runs on failed jobs automatically; LLM-friendly `log_analysis` field with fallback to Harvester URL when filebrowser fails.
- **Error field rename** in `/panda job` output (source → component) — fixes a KeyError that surfaced on some job records.

### Auth & API Changes (swf-monitor)

- **`TunnelAuthMiddleware`** now requires an `X-Remote-User` header before auto-authenticating — anonymous proxy requests no longer get a free pass. Matches the threat model of the TunnelAuthentication DRF backend (also checks the header before acting).
- **`/api/users/`** response now includes `email`, `first_name`, `last_name` — enables richer devcloud account sync.

### Documentation

- **`PRODUCTION_DEPLOYMENT.md`** refreshed for the two-backend layout, new setup-apache-deployment.sh behavior, and the full deploy step list (conf sync, ASGI worker restart).
- **`MCP.md`** — ASGI/WSGI split documented, transport description corrected (it IS streamable HTTP), tool summary count corrected to 44, all tool categories added.
- **`PCS.md`** — MCP Tools table corrected to the tools that actually exist.
- **JEDI design docs** added: `JEDI_INTEGRATION.md` (architecture, field mapping, implementation plan) and `JEDI_EPIC_PROPOSAL.md` (technical proposal for PanDA team review) — roadmap for direct task submission to JEDI replacing the current `prun` CLI text generation.

### Agent Resilience (swf-common-lib)

Further hardening of the BaseAgent lifecycle under unreliable infrastructure:

- **Agent-ID registration retries indefinitely** on API failure (previously gave up after a bounded number of attempts). Agents starting into a partially-up monitor no longer silently fail to register.
- **Improved resilience to server restarts** — agents survive transient monitor outages and resume their heartbeat loop cleanly on reconnection.

### swf-testbed — Upstream Contributions Integrated

Several contributions landed direct-to-main during and just before the v34 cycle that were not acknowledged in earlier release notes. They are part of main as of this release. With thanks:

**Agent code consolidation — Dmitry Kalinkin (PR #35, #36)**

Unified agent code into the `swf-testbed` repository:

- **PR #35 "Import SOTA agents"** — imports `agents/data_agent.py` and `agents/processing_agent.py` with full git history from the sibling repositories `BNLNPPS/swf-data-agent` and `BNLNPPS/swf-processing-agent`. Supersedes the shell of earlier example agents with BaseAgent-derived implementations (Rucio / XRootD integration, MQ handlers, dataset lifecycle).
- **PR #36 "Delete superseded agents"** — final cleanup once the unified `agents/` package stabilized: removes `example_agents/daq_simulator_superseded.py`, `example_agents/example_daqsim_agent_superseded.py`, and `example_agents/processing_agent.py`.

**Prompt-processing workflow — Zhaoyu Yang (PR #37, #38)**

A new streaming workflow for prompt processing of time-frame slices, built on top of Dmitry's imported agents package:

- `agents/prompt_processing_agent.py` — new agent for the prompt-processing pipeline
- `workflows/prompt_processing.py`, `workflows/prompt_processing.toml`, `workflows/prompt_processing_default.toml` — workflow definition and default config
- Orchestrator wiring in `workflows/orchestrator.py`; supervisord entry in `agents.supervisord.conf`
- `scripts/dummy_stf_processing.sh` — placeholder payload for development
- Refactor updates to `agents/data_agent.py` supporting the new flow
- Documentation: `docs/prompt-processing-workflow.md`, architecture image `docs/images/prompt-processing-workflow.png`, `docs/skills-for-testbed.md`

**CRIC endpoint / queue-config expansions — Xin Zhao (PR #34)**

- `config/ddm_endpoints.json` — substantial DDM endpoint additions (+465 lines)
- `config/panda_queues.json` — PanDA queue config additions (+1030 lines)
- Reflects updated CRIC-sourced site/endpoint data for ePIC production

### swf-testbed — Baseline Branch Work

No user-facing changes on the `infra/baseline-v34` branch itself — administrative commits only (CLAUDE.md branch-reference updates, v33 release notes catch-up, v34 release notes including this acknowledgments section).

---

## v33 (2026-03-29)

### Dual-Mode UI: ePIC Production / ePIC Testbed (swf-monitor)

The monitor now operates in two modes, selectable via a nav bar toggle (localStorage-persisted):

- **ePIC Production** (`/prod/`) — PanDA production monitoring (activity, jobs, tasks, errors, diagnostics, queues) + PCS (tags, datasets, prod configs, prod tasks). Shared PCS sections template keeps PCS hub and production hub in sync.
- **ePIC Testbed** (`/testbed/`) — Streaming workflow testbed: workflows, time frame data, agents, messaging, system state, PanDA/Rucio.

Root URL redirects based on mode. About page updated for dual-mode, all access methods, tech stack.

### PanDA Production Pages (swf-monitor)

Full DataTables views for **Activity, Jobs, Tasks, Errors, Diagnostics**. **EIC PanDA Queues** from live schedconfig with MCP tools (`panda_list_queues`, `panda_get_queue`). **`panda_resource_usage`** for allocated vs used core-hours. **`panda_study_job`** for deep single-job analysis. **`destinationse`** (destination storage element) from filestable4 added to job listings and error summary. PanDA query modules refactored into `constants.py`, `sql.py`, `queries.py`. Monitor links point to epic-devcloud.org.

### PCS Auth & Proxy Support (swf-monitor)

Full PCS functionality through the swf-remote (epic-devcloud.org) proxy:

- **`TunnelAuthentication`** DRF backend — authenticates localhost/tunnel requests via `X-Remote-User` header without CSRF enforcement
- **`IsAuthenticatedOrReadOnly`** on all PCS API viewsets — anonymous GET, auth required for writes
- **`created_by` from `request.user`** — read-only in serializers, set server-side
- **Tag delete API** — `POST /delete/` with creator-only, draft-only enforcement
- **All PCS templates** converted from form POST to JS fetch → REST API
- **`/api/users/`** endpoint with password hash for devcloud account sync

### Mattermost PanDA Bot (swf-monitor)

- **4 MCP server types**: HTTP (PanDA, PCS), stdio (XRootD, GitHub, Zenodo)
- **DPID (Data Provenance ID)** anti-fabrication: bot verifies LLM cited a real DPID, strips from user reply, warns if verification fails
- **`/panda` slash commands** — status, errors, jobs/tasks with status filter and pagination, job/task detail, sites, site detail, help
- **`bot_manage_servers`** virtual tool — list with versions, update/rebuild/restart
- **Server-side matplotlib plots** in Mattermost
- System prompt: data integrity rules, security rules, "never ask user to look something up"

### MCP Servers

- **Zenodo** (`eic/zenodo-mcp-server`) — search, inspect, download from zenodo.org
- **XRootD** (`eic/xrootd-mcp-server`) — file browsing and reading on JLab XRootD
- **GitHub** (`github/github-mcp-server`) — read-only repo, issue, PR, actions access
- **StdioMCPClient** transport for managing external MCP server subprocesses

### Agent Resilience (swf-common-lib, swf-testbed)

- API retry with exponential backoff (swf-common-lib)
- Agent manager: supervisord health verification, SIGUSR1 heartbeat, exit heartbeat on shutdown
- check-testbed skill and supervisord health monitoring
- AI memory hooks for cross-session dialogue persistence

### Bug Fixes

- Namespace datatable: `Count('id')` on model without `id` field
- `list_tasks`: stale filter params misaligned with where clauses
- Django 5+ logout requires POST
- Workflow parameter override: auto-discover all config sections

## v32 (2026-03-02)

### PCS (Physics Configuration System) — New Django App (swf-monitor)

A new Django app for configuring production tasks based on physics inputs for ePIC Monte Carlo simulation campaigns. PCS organizes configurations as tags — named parameter sets for each stage of the MC pipeline:

- **Physics tags (p):** process, beam energies, species, Q2 range
- **EvGen tags (e):** event generator and version
- **Simu tags (s):** detector simulation config
- **Reco tags (r):** reconstruction config

Tags have a draft/locked lifecycle. Locked tags are immutable and used in production.

**Tag compose UI:** Split-panel interface for browsing, creating, editing, copying, and locking tags. Arrow key navigation, parameter filter dropdowns, inline editing with suggestion bars, predicted tag numbering, and diff highlighting for edits. Generalized for all four tag types with category-conditional fields.

**Seeded data:** `seed_campaign_tags` management command creates 64 tags from the 26.02.0 campaign (47 physics, 15 evgen, 1 simu, 1 reco).

**MCP tools:** `pcs_list_tags`, `pcs_get_tag`, `pcs_search_tags`.

### PanDA Mattermost Bot (swf-monitor)

Claude-based production monitoring chatbot in Mattermost. Listens in the `#pandabot` channel, answers questions using Claude Haiku with tool use.

- Discovers tools from MCP server automatically
- System prompt built from MCP server instructions, stays in sync with deployed tool documentation
- Supports PanDA and PCS tools
- Thread-aware conversations

### PanDA Web Monitor (swf-monitor)

New web views for ePIC-focused PanDA production monitoring:

- Activity overview, job list, task list, job detail, task detail, error summary, job diagnostics
- Cross-linking, days selector, server-side DataTables, colored status badges
- Shares data layer with MCP tools via factored `panda/` package (`constants.py`, `sql.py`, `queries.py`)

### PanDA MCP Tools — New and Enhanced (swf-monitor)

Six new tools for PanDA production monitoring via MCP:

- `panda_list_jobs` — job overview with summary stats, cursor-based pagination
- `panda_list_tasks` — JEDI task monitoring with workinggroup/processingtype filters
- `panda_get_activity` — pre-digested activity overview (aggregate counts, no individual records)
- `panda_error_summary` — aggregate error ranking across failed jobs
- `panda_diagnose_jobs` — failed job diagnostics with all 7 error component fields
- `panda_study_job` — deep single-job analysis (~40 fields, filestable, condor logs, structured errors)

### MCP Infrastructure (swf-monitor)

- Refactored monolithic `mcp.py` (2,544 lines) into `mcp/` package
- AI memory model and REST API for cross-session dialogue persistence
- Fixed `_get_username()`: use SWF_HOME directory ownership instead of `getpass.getuser()` (returns 'apache' under WSGI)
- Fixed fastmon-files API to accept STF filename string instead of requiring UUID
- Added Bootstrap 5 CSS

### Documentation Cleanup

Deleted 9 stale or superseded files across both repos (1,800+ lines removed): old monolithic README backup, abandoned design docs, failed procedure docs, one-time reports, broken index pages. Fixed hardcoded credentials in installation guide, dead links, malformed markdown, and updated CLAUDE.md branch reference to v32.

### swf-common-lib

No changes in v32.

---

## v31 (2026-02-18)

### Robustness Improvements for LLM-driven Testbed Controls

Hardened the MCP control path so AI agents can reliably start, monitor, and manage testbed workflows without misinterpreting system state.

**Testbed status fixes (swf-monitor):**
- `ready` field now checks running workflow executions, not agent count — was permanently false when agents were idle after a completed workflow
- REST heartbeat no longer overwrites `workflow_enabled` to false on every heartbeat
- `start_workflow` namespace resolution falls back to running agent manager's namespace when env var unavailable in Apache context
- `start_user_testbed` no longer destroys the agent manager on every start
- Surfaced supervisord health and agent manager errors in MCP status tools
- Fixed MCP username resolution: use SWF_HOME directory ownership, require explicit username parameter

**Agent manager hardening (swf-testbed):**
- Verify supervisord health, check agent starts, log errors instead of failing silently
- SIGUSR1 heartbeat refresh after check-testbed fixes
- Exit heartbeat on shutdown so DB immediately reflects agent manager death
- check-testbed skill for bootstrapping infrastructure
- Fixed workflow parameter override to auto-discover all config sections

**Workflow monitoring guidance:**
- MCP docs now instruct AI to actively poll `swf_get_workflow_monitor` during execution rather than sleeping

**Other:**
- AI memory hooks and documentation for cross-session dialogue persistence
- Refactored monolithic mcp.py into package (system, workflows, ai_memory, common)

## v30 (2026-02-03)

### Auth0 OAuth 2.1 Authentication for Claude.ai MCP

Added secure OAuth 2.1 authentication for remote MCP connections from Claude.ai, using [Auth0](https://auth0.com/) as the identity provider.

**How it works:**
1. Claude.ai discovers OAuth metadata via `/.well-known/oauth-protected-resource`
2. User authenticates with Auth0 (redirected to Auth0's login page)
3. Auth0 issues JWT access token to Claude.ai
4. Claude.ai includes Bearer token in MCP requests
5. Django middleware validates JWT against Auth0's JWKS endpoint

**Configuration:**
```bash
AUTH0_DOMAIN=your-tenant.us.auth0.com
AUTH0_CLIENT_ID=your-client-id
AUTH0_CLIENT_SECRET=your-client-secret
AUTH0_API_IDENTIFIER=https://your-server/swf-monitor/mcp
```

**Access modes:**
- **Claude.ai (remote)**: Requires OAuth authentication via Auth0
- **Claude Code (local)**: POST requests pass through without auth for local development

**Network requirement:** Claude.ai connects from Anthropic's servers, so the MCP endpoint must be accessible from the public internet.

### MCP Tool Naming Convention

Renamed all 29 MCP tools with `swf_` service prefix for multi-server discovery:
- `list_agents` → `swf_list_agents`
- `get_system_state` → `swf_get_system_state`
- etc.

This follows MCP best practices for environments where multiple MCP servers are connected. The prefix enables clean tool discovery and avoids naming collisions.

Reference: https://www.philschmid.de/mcp-best-practices

### Pagination Metadata for List Tools

All list tools now return pagination metadata to help LLMs manage context:

```json
{
  "items": [...],
  "total_count": 1523,
  "has_more": true,
  "monitor_urls": [...]
}
```

- `total_count`: Total matching records in database
- `has_more`: Boolean indicating results are truncated

This helps LLMs understand when query results are incomplete and whether to refine filters.

### New MCP Tool: swf_send_message

Send messages to the workflow monitoring stream:

```python
swf_send_message(
    message="Test message",
    message_type="announcement",  # or "test", custom types
    metadata={"key": "value"}     # optional
)
```

Use cases:
- Testing the message pipeline end-to-end
- Sending announcements to colleagues monitoring the stream
- Debugging SSE relay functionality

### Message Type Standardization

Standardized on `stf_ready` message type across all agents. Previously some agents used `data_ready` inconsistently. Updated `WORKFLOW_MESSAGE_TYPES` in swf-common-lib and all example agents. Also added `tf_file_registered` to the canonical message types.

### Bug Fixes

- **Fixed monitor URLs in MCP responses**: Tool responses were returning localhost URLs instead of production URLs. Now correctly returns URLs based on deployment configuration.

### Documentation

- Updated `docs/MCP.md` with all swf_ prefixed tool names
- Documented Auth0 OAuth 2.1 configuration and flow
- Added pagination metadata documentation
- Documented ActiveMQ connection patterns and messaging semantics
- Noted that `.env` files are not deployed from git (must be configured on server)
- **CLAUDE.md overhaul**: Streamlined per Anthropic best practices, added operational guidelines
- **MCP tool change guidance**: When adding/modifying MCP tools, must update `swf_list_available_tools()` hardcoded list in mcp.py

---

## v29 (2026-01-25)

### Per-User Configuration Override (SWF_TESTBED_CONFIG)

A new environment variable `SWF_TESTBED_CONFIG` enables per-user configuration overrides across all core repositories. This allows multiple users to run their own testbed instances with different configurations on the same system.

**Usage:**
```bash
export SWF_TESTBED_CONFIG=/path/to/my-testbed.toml
testbed run  # Uses your custom config instead of workflows/testbed.toml
```

This is supported in swf-testbed, swf-monitor (MCP tools), and swf-common-lib (BaseAgent).

### Agent Manager Enhancements

The user agent manager daemon introduced in v28 has been significantly improved:

- **Config-driven namespace and agent selection**: The agent manager now reads namespace and agent configuration from testbed.toml, enabling different users to run different agent sets
- **REST logging**: Agent manager logs are now sent to swf-monitor for centralized viewing via `list_logs()`
- **Restart command**: New `restart` command for reloading configuration without full stop/start cycle
- **Immediate heartbeat**: Agent manager sends heartbeat immediately on startup, not after the first interval
- **Clean disconnect**: Proper cleanup on restart prevents stale connection state
- **Venv path handling**: Improved virtual environment path resolution

### New MCP Tool: get_testbed_status

A comprehensive status tool that combines agent manager, namespace, and workflow agent information in a single call.

```python
get_testbed_status(username='wenauseic')
```

Returns:
- Agent manager status (alive, namespace, control queue)
- Summary of running/stopped agents
- List of all workflow agents with current state

This replaces the need to call multiple tools to understand testbed readiness.

### MCP Improvements

- **SWF_TESTBED_CONFIG support**: MCP tools respect the per-user config override
- **start_user_testbed safety check**: Refuses to start if workflow agents are already running - user must call stop_user_testbed first to ensure clean state
- **Log filtering fixes**: Multiple fixes to username extraction in log list views - now correctly filters by the username segment in agent instance names
- **Heartbeat API fix**: The heartbeat endpoint now properly updates operational_state, pid, and hostname fields
- **monitor_urls in responses**: MCP tool responses include links to relevant monitor UI pages

### Documentation

New architectural documentation with SVG diagrams:
- **docs/agent-management.md**: Agent lifecycle, supervisord integration, agent manager architecture
- **docs/fast-processing-workflow.md**: Fast processing pipeline, TF slice workflow, worker coordination
- **5 SVG diagrams**: Visual architecture diagrams for agent management and fast processing

Updated MCP documentation with Claude Code settings examples and query best practices.

### Signal Handlers (swf-common-lib)

BaseAgent now includes signal handlers for SIGTERM and SIGINT, enabling cleaner shutdown behavior when agents are terminated by supervisord or manually.

---

## v28 (2026-01-13)

### ActiveMQ Destination Prefix Requirement (Breaking Change)

**All ActiveMQ destinations now require explicit `/queue/` or `/topic/` prefix.** This is a breaking change that affects all agent code sending messages.

**Before (incorrect):**
```python
self.send_message('epictopic', message)  # WRONG - bare name
```

**After (correct):**
```python
self.send_message('/topic/epictopic', message)  # Correct - explicit prefix
```

**Why this matters:**
- Bare destination names were ambiguous - ActiveMQ behavior depends on broker configuration
- Explicit prefixes make the routing intention clear: `/queue/` for anycast (one consumer) vs `/topic/` for multicast (all consumers)
- BaseAgent now validates destination format and raises `ValueError` for bare names

Existing code using bare names will fail immediately with a clear error message explaining the required format. All example agents and workflow code have been updated.

### MCP Workflow Control - AI-Driven Operations

The MCP service now provides **full workflow control**, enabling AI assistants to start, stop, and monitor workflows without requiring CLI access. This is the key enabler for AI-driven testbed operations.

**New workflow control tools:**
- `start_workflow` - Start a workflow by sending a command to the DAQ Simulator agent. All parameters are optional; defaults are read from the user's `testbed.toml`. Override specific parameters (e.g., `stf_count=5`) while inheriting others from config.
- `stop_workflow` - Stop a running workflow gracefully by execution_id. The workflow stops at the next checkpoint.
- `end_execution` - Mark a stuck execution as terminated in the database. Use this to clean up stale executions that the agent can no longer reach.

**New agent management tools:**
- `kill_agent` - Send SIGKILL to an agent process by instance name. Looks up the agent's PID and hostname, kills if on the same host, and always marks the agent as EXITED in the database.

**New monitoring tools:**
- `get_workflow_monitor` - Aggregated view of workflow execution: status, phase, STF count, key events, and errors (from both messages and logs). Single-call alternative to polling multiple tools.
- `list_workflow_monitors` - List recent executions (last 24h) that can be monitored.

The MCP tool count has grown from 20 to **27 tools**. Documentation in `swf-monitor/docs/MCP.md` has been updated to reflect all tools.

### User Agent Manager - Per-User Testbed Control via MCP

A new **agent manager daemon** enables MCP-driven control of per-user testbed agents. This allows AI assistants to start and stop a user's testbed without requiring SSH or terminal access.

**Architecture:**
- Each user runs a lightweight `testbed agent-manager` daemon in their swf-testbed directory
- The daemon listens on a user-specific queue (`/queue/agent_control.<username>`) for commands
- It manages supervisord-controlled agents and reports status via heartbeats

**New MCP tools:**
- `check_agent_manager(username)` - Check if a user's agent manager is alive. Returns heartbeat status, control queue name, and whether agents are running.
- `start_user_testbed(username, config_name)` - Send start command to agent manager. Agents start asynchronously.
- `stop_user_testbed(username)` - Send stop command to agent manager.

**Usage:**
```bash
# Start the agent manager daemon (run once, keeps running)
cd /data/<username>/github/swf-testbed
source .venv/bin/activate && source ~/.env
testbed agent-manager
```

Then an AI assistant can:
1. Check readiness: `check_agent_manager(username='wenauseic')`
2. Start testbed: `start_user_testbed(username='wenauseic')`
3. Run workflows: `start_workflow()`
4. Stop when done: `stop_user_testbed(username='wenauseic')`

### Persistent WorkflowRunner with Message-Driven Execution

The WorkflowRunner agent has been redesigned as a **persistent, message-driven service** rather than a one-shot script.

**Key changes:**
- WorkflowRunner now starts with supervisord and listens on `/queue/workflow_control` for commands
- Commands include `run_workflow` (from MCP `start_workflow`) and `stop_workflow`
- Each execution gets a unique `execution_id` (e.g., `stf_datataking-wenauseic-0044`)
- The `stop_workflow` command targets a specific execution by ID, enabling graceful termination

**Why this matters:**
- The WorkflowRunner is always ready to receive workflow commands - it doesn't need to be started for each run
- This models the actual ePIC system more realistically, where the DAQ system is a persistent service
- Workflows can be started and stopped via MCP without CLI access
- Multiple workflows can be managed by execution_id

### Enhanced get_system_state - User Context and Readiness

The `get_system_state` MCP tool now accepts a `username` parameter and provides user-specific context.

**New fields returned:**
- `user_context` - Namespace and workflow defaults from user's `testbed.toml`
- `agent_manager` - Status of user's agent manager daemon (healthy/unhealthy/missing/exited)
- `workflow_runner` - Status of DAQ Simulator in user's namespace
- `ready_to_run` - Boolean indicating if the user can start a workflow
- `last_execution` - Most recent workflow execution in user's namespace
- `errors_last_hour` - Count of ERROR logs in user's namespace

This enables AI assistants to answer questions like "Am I ready to run a workflow?" with a single call.

### EXITED Status and Agent Lifecycle

Improved agent lifecycle management with explicit EXITED status handling.

**Changes:**
- Agents now set `status='EXITED'` and `operational_state='EXITED'` on clean shutdown
- `list_agents` **excludes EXITED agents by default** - use `status='EXITED'` to see only exited, or `status='all'` to see all
- `kill_agent` always marks agents as EXITED, even if the kill fails
- EXITED agents don't clutter the active agent list but remain queryable for debugging

**Migration:** A database migration (`0014_systemagent_exited_status.py`) adds the EXITED choice to the status field.

### Logging Context with execution_id

Improved log traceability with execution context in log records.

**Changes:**
- New `_log_extra()` helper in BaseAgent returns consistent extra fields: `username`, `execution_id`, `run_id`
- All agent log calls should use: `logger.info("message", extra=self._log_extra())`
- `list_logs` MCP tool now supports `execution_id` parameter to filter logs by workflow execution

**Usage:**
```python
# In agent code
self.logger.info("Processing STF", extra=self._log_extra())

# Via MCP
list_logs(execution_id='stf_datataking-wenauseic-0044')
```

This enables tracing all log messages for a specific workflow execution, essential for debugging workflow failures.

### Monitor UI Improvements

**Log detail page:** The log detail view (`/logs/<id>/`) now displays the `extra_data` JSON field when present. This shows execution context (execution_id, run_id, namespace, username) that agents include via `_log_extra()`. Previously this context was captured but not visible in the UI.

**Log list filtering:** The log list now supports filtering by execution_id, complementing the existing app_name, instance_name, and level filters.

### Documentation Updates

- **MCP.md** completely rewritten to document all 27 tools with accurate parameters and return values
- Removed "Not Yet Implemented" section - all documented tools are now functional
- Added sections for Workflow Control, Agent Management, User Agent Manager, and Workflow Monitoring
- Updated tool count from 20 to 27

---

## v27 (2026-01-08)

### MCP Integration

The swf-monitor now exposes a **Model Context Protocol (MCP)** API, enabling AI assistants like Claude to query and interact with the testbed system.

**20+ MCP tools** for:
- **System state**: `get_system_state`, `list_agents`, `get_agent`, `list_namespaces`
- **Workflows**: `list_workflow_definitions`, `list_workflow_executions`, `get_workflow_execution`
- **Data**: `list_runs`, `get_run`, `list_stf_files`, `get_stf_file`, `list_tf_slices`
- **Messages & Logs**: `list_messages`, `list_logs`, `get_log_entry`

**Auto-discovery**: Add `.mcp.json` to your project root for Claude Code to automatically connect:
```json
{
  "mcpServers": {
    "swf-testbed": {
      "type": "sse",
      "url": "https://pandaserver02.sdcc.bnl.gov/swf-monitor/mcp/"
    }
  }
}
```

**Endpoint**: `https://pandaserver02.sdcc.bnl.gov/swf-monitor/mcp/`

### Agent Lifecycle Management

Agents now report process information for lifecycle management:
- **pid**: Process ID for kill operations
- **hostname**: Host where agent is running
- **operational_state**: STARTING → READY → PROCESSING → EXITED

These fields enable future orchestration features like agent health monitoring and remote termination.

### Database Logging

New `DbLogHandler` sends Python log records to the monitor database, enabling centralized log viewing:
- View logs via monitor UI at `/logs/`
- Filter by app, instance, level, time range
- Query via MCP: `list_logs(level='ERROR')`, `get_log_entry(log_id)`

### BaseAgent Improvements

- Agents report EXITED status on shutdown
- Warning logged when sending messages without namespace set
- Heartbeats include pid, hostname, operational_state

---

## v26 (2025-12-31)

### Namespaces

Workflows now operate within **namespaces**, allowing users to isolate their work from others sharing the same infrastructure.

On shared systems like pandaserver02, multiple users can run workflows simultaneously. Namespaces let you filter the monitor UI to see only your workflows, agents, and messages, and avoid conflicts with other users.

Configure your namespace in `workflows/testbed.toml` before running any workflows:

```toml
[testbed]
namespace = "your-namespace"  # e.g., "alice-dev", "team-fastmon"
```

All workflow messages now include the namespace, and the monitor UI provides namespace filtering on agents, executions, and messages.

### Monitor UI

- **Namespace pages**: List and detail views; namespace column and filter on agents, executions, messages
- **Agent list**: Type and status filters; click agent to see detail
- **Agent detail**: Streamlined view linking to filtered workflow messages
- **Workflow messages**: execution_id and run_id filters; STF count column; click for message detail
- **Message detail**: Full message content view
- **Drill-down links**: Click execution_id, run_id, namespace, or agent anywhere to navigate to details
- **Source links**: GitHub links on workflow definition (branch) and execution (commit) pages

### Workflow Refinements

**Count-based workflow completion:** Workflows can now run until a specific number of STF files are generated, rather than requiring a duration limit:

```bash
python workflows/workflow_simulator.py stf_datataking \
    --workflow-config fast_processing_default \
    --stf-count 10
```

**Immutable definitions:** Workflow definitions are now immutable once created. The definition captures the source code and configuration at creation time. Each execution records its specific git version for reproducibility.

**Source traceability:** Workflow definitions now link to their source script on GitHub. Executions record the exact git commit, so you can always trace back to the code that ran.

### Fast Processing Support

New infrastructure for fast processing workflows that sample STF data for near real-time monitoring:

- **Fast processing agent** (`example_agents/fast_processing_agent.py`) creates TF slices from STF samples
- Configurable sampling rate, slices per sample, and processing time
- Agents can start mid-run and extract context from messages
- New monitor views: TF Slices (`/tf-slices/`) and Run States (`/run-states/`)

### Agent Improvements

- Agents now register using the workflow name as their type (e.g., `STF_Datataking` instead of generic `workflow_runner`)
- Retry logic for initial ActiveMQ connection improves reliability on startup
- Agent list in monitor now supports type and status filters

### Infrastructure

- Docker-compose updated with Redis and health checks
- Artemis queue configuration guide added (`docs/artemis-queue-configuration.md`)
- Fixed environment loading that was breaking git commands when `~/.env` contained PATH references

---

*For detailed technical changes, see the pull requests for [swf-testbed](https://github.com/BNLNPPS/swf-testbed/pulls), [swf-common-lib](https://github.com/BNLNPPS/swf-common-lib/pulls), and [swf-monitor](https://github.com/BNLNPPS/swf-monitor/pulls).*
