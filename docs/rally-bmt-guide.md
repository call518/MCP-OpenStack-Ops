**English** | [Korean](rally-bmt-guide.ko.md)

# Testing an OpenStack cloud with Rally

> **Related project, not part of MCP-OpenStack-Ops.** This guide tests the
> OpenStack cloud itself with a separate tool. Nothing here is needed to
> install or use the MCP server.

![Rally task overview: every workload with its durations, iterations, errors and SLA result](../img/screenshot-rally-01-task-overview.png)

[Rally](https://rally.readthedocs.io/) runs scripted workloads against an
OpenStack cloud and reports, for each one, whether it worked and how long
every API call and wait took.
[Rally-OpenStack-BMT](https://github.com/call518/Rally-OpenStack-BMT) is a
separate project that packages one Rally task covering the services this MCP
server manages: Keystone, Nova, Cinder, Neutron, Glance, Heat, Octavia,
Barbican, Gnocchi, quotas, and the VM data plane.

Rally and MCP-OpenStack-Ops do different jobs and do not depend on each other:

| Tool | What it does |
| --- | --- |
| MCP-OpenStack-Ops | Lets an MCP client read and, when allowed, change OpenStack resources on request |
| Rally with Rally-OpenStack-BMT | Creates and deletes test resources on a schedule to check that each service works and to measure its speed |

No MCP tool starts or reads Rally runs. Run Rally on its own host, for example
to check a cloud before you connect MCP clients to it, or after an upgrade or
configuration change.

The screenshots in this guide come from a run with the default task arguments
on a single-node Kolla-Ansible lab cloud. They show what the report contains;
the numbers are not a reference for other clouds.

## What the task checks

The task has 134 workloads by default. Each workload runs one Rally scenario
for a set number of iterations (`times`), a set number at a time
(`concurrency`).

| Kind | Marked | Purpose | Examples |
| --- | --- | --- | --- |
| Functional | `[F]` | Check that a feature works end to end | Attach a volume, boot from a volume snapshot, scale a Heat autoscaling group, create a certificate container in Barbican |
| Performance | `[P]` | Measure durations under concurrent load | Token issue and validation, server boot and delete, volume create, router create, load balancer create |
| VM data plane | `[F]`/`[P]` | Check that a guest is reachable and does I/O | Boot, attach a floating IP, wait for ping and SSH, run a command, `dd` load in the guest |

Every workload has the SLA (service-level agreement) `failure_rate: max 0`: it
passes only if every iteration succeeds. Live and cold migration, resize, and
services that are not deployed are not covered; the project's
[Coverage](https://github.com/call518/Rally-OpenStack-BMT#coverage) section
lists them.

## What the results tell you

| Result | Where in the report | Use it to |
| --- | --- | --- |
| Pass or fail per workload | Task overview, **Success (SLA)** column | See which service features work on this cloud |
| Durations per iteration and per atomic action | **Total durations** table: Min, Median, 90%ile, 95%ile, Max, Avg | Find the slow step of an operation, such as the wait for a server to become `ACTIVE` |
| Duration of each iteration in order | Duration chart | Spot slowdowns that grow during a run |
| Concurrent iterations over time | **Load Profile** chart | Confirm that the requested concurrency was reached |
| Duration histogram and success ratio | **Distribution** charts | See spread and outliers |
| Share of time per atomic action | **Details** tab | See which step dominates a multi-step workload |
| Exception type, message and traceback per failed iteration | **Failures** tab | Tell a cloud fault from a test-definition problem |
| Baseline comparison and trends | `rally task report <uuid> <uuid>`, `rally task trends` | Compare a run with an earlier one after a change |

An atomic action is one API call or one wait inside an iteration, such as
`nova.boot_server` or `cinder_v3.create_volume`.

## Run the task

The steps below are condensed from the
[Rally-OpenStack-BMT README](https://github.com/call518/Rally-OpenStack-BMT#setup),
which is the authoritative source and documents every task argument. The
README states it was tested with rally-openstack 4.1.0 and rally 5.2.0.

Prerequisites on the Rally host:

- Python 3.11 or later and [uv](https://docs.astral.sh/uv/)
- Network access to the cloud's API endpoints, including the Heat CFN API
  (`heat-api-cfn`, port 8000) for the autoscaling workloads
- Admin credentials for the cloud
- A web server, if you want to open the HTML report in a browser

1. Install Rally in a virtual environment.

   ```bash
   git clone https://github.com/call518/Rally-OpenStack-BMT.git
   cd Rally-OpenStack-BMT
   uv venv --seed --python 3.12 .venv
   uv pip install --python .venv rally-openstack
   source .venv/bin/activate
   ```

2. Keep the Rally database outside `/tmp`. Set `connection` in
   `~/.rally/rally.conf` to an absolute path with four slashes, for example
   `sqlite:////home/rally/rally.sqlite`.

   ```bash
   mkdir -p ~/.rally
   cp rally.conf.template ~/.rally/rally.conf
   rally db create            # only for a new, empty database
   ```

3. Register the cloud. Fill in `auth_url`, passwords and users in `env.yaml`
   first; the file holds credentials and is git-ignored.

   ```bash
   cp env.yaml.template env.yaml
   rally env create --name OpenStack-Kolla-Single --spec env.yaml
   rally env check
   ```

4. Validate and run the task from the repository root. Heat template paths in
   the task are relative to the current directory.

   ```bash
   rally task validate kolla-single-full.yaml.jinja
   rally task start kolla-single-full.yaml.jinja
   ```

   `rally task start` exits with `0` when every SLA passes and `2` when one
   fails. To skip services or change the load, pass `--task-args`, for example
   `--task-args '{"enable_octavia": false, "perf_concurrency": 6}'`.

5. Write the HTML report.

   ```bash
   rally task report --out kolla-single-full.html    # report of the last task
   ```

   The report loads AngularJS, D3 and NVD3 from public CDNs, so the browser
   that opens it needs Internet access.

6. Check for leftovers. Rally deletes what it created (names starting with
   `s_rally_` or `c_rally_`), but cleanup failures are only logged as
   warnings.

## Read the report

### Task overview

The page in the screenshot at the top lists every workload with its load
duration, full duration, iterations, errors and SLA result. Start here: a red
cross in **Success (SLA)** marks a workload with at least one failed
iteration.

*Load duration* covers the iterations only; *full duration* adds Rally's setup
and cleanup of contexts such as test users and networks.

### Workload overview

![Workload overview: SLA, total durations, duration chart, load profile and distribution](../img/screenshot-rally-02-scenario-overview.png)

Select a workload in the left menu. The **Overview** tab shows:

- **Service-level agreement**: the criterion, the measured value and the result
- **Total durations**: one row per atomic action, then `total` for the whole
  iteration. `duration` is time spent in the scenario; `idle_duration` is
  time spent in sleeps the scenario itself requests
- The duration of each iteration, the number of concurrent iterations over
  time (**Load Profile**), and the duration histogram (**Distribution**)

Percentiles need enough iterations: with `times` of 1 or 2, as in most `[F]`
workloads, read the table as a record of one run, not as statistics.

### Atomic action details

![Details tab: share of time per atomic action in a server lifecycle workload](../img/screenshot-rally-03-atomic-details.png)

The **Details** tab breaks an iteration into its atomic actions. In this
example `nova.soft_reboot_server` takes 63% of the lifecycle workload, which
points at the step to look into, such as how the guest image handles a soft
reboot request.

### Failures

![Failures tab: exception type and message for each failed iteration](../img/screenshot-rally-04-failures.png)

The **Failures** tab appears only when an iteration failed. It lists the
timestamp, iteration, exception type and message; expand a row with ▶ for the
traceback.

Check whether a failure comes from the cloud or from the test definition
before reporting it as a cloud fault:

| Symptom | Usually means | Where to look |
| --- | --- | --- |
| A resource goes to `ERROR`, a wait times out, or the API returns `5xx` | A fault in the cloud | Service logs for the request ID in the message |
| `400` about an argument value, `409` asking for more specific input, or a Python `TypeError`/`AttributeError` in the traceback | Missing task arguments, an API microversion lower than the feature needs, or a scenario bug | The workload's **Input task** tab, the scenario's arguments, and the `api_versions` context |

The failure in the screenshot is of the second kind: Nova cannot choose a
network because the project sees more than one and the request names none.
In rally-openstack 4.1.0, `NovaServers.boot_and_delete_multiple_servers`
picks a network only when its `auto_assign_nic` argument is `true`.

### Limits of the numbers

- Rally measures waits by polling. Its default Cinder poll interval is 2
  seconds (`cinder_volume_create_poll_interval` and related options in the
  `[openstack]` section of `rally.conf`), so short volume operations appear
  as about 2 seconds whatever the backend's real latency.
- The defaults are a light load for a small test cloud. To find capacity
  limits, raise `api_concurrency`, `perf_times` and `perf_concurrency`, and the
  project quotas first, as described in the project's
  [Load](https://github.com/call518/Rally-OpenStack-BMT#load) section.
- No duration limits are set, because they depend on the cloud. Keep the task
  UUID of a run as a baseline and compare later runs with it:

  ```bash
  rally task list                                          # find task UUIDs
  rally task report <baseline-uuid> <new-uuid> --out compare.html
  rally task trends <uuid> <uuid> ... --out trends.html
  ```
