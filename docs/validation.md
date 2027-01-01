**English** | [Korean](validation.ko.md)

# Validation evidence

This file records how the tools were validated: live checks against test
clouds, Claude Code prompt checks, and local unit tests. The Status column of
the README [OpenStack CLI vs MCP Tools Mapping](../README.md#-openstack-cli-vs-mcp-tools-mapping)
summarizes these results per command; this file keeps the dates, source
revisions, test conditions and counts behind them.

Live classifications count unique tools; unit-test results count test cases.
A partial or targeted check covers only the paths it names and does not update
an earlier full summary.

## Validation records

- **Live snapshot (2026-11-04; working tree based on `a57b165`):** This live
  snapshot predates the current working-tree changes. Its live
  classifications remain historical evidence and were not rerun for this change.
- **Live tool checks:** 105/105 tools registered at that revision exercised. At least one live
  path passed for 76 tools; 28 tools were unavailable because the test cloud
  lacks Octavia, Aodh, Neutron QoS, or floating-IP port-forwarding APIs; one
  tool (`set_server_dump`) returned its unsupported result. Its message then
  blamed an SDK limitation, but Nova offers trigger-crash-dump and the tool
  simply does not implement it. The
  `set_snapshot` status fix was retested separately after the full run: an
  actual snapshot reached `available`, and its isolated test project was
  removed. These are unique-tool classifications, not individual call counts.
- **Claude Code prompt checks:** 118/118 documented examples were issued to the
  real MCP servers. 99 completed their tool workflows, including two
  successful retries after an initial bad placeholder; two of those 99 used
  disclosed test substitutions and are not exact request matches. Five
  composite reports were partial because optional APIs were unavailable;
  seven direct requests could not run because their cloud service or extension
  is absent; seven read-like requests were limited by the non-interactive
  Claude permission policy.
- **Follow-up targeted checks:** `/mcp/.well-known/openid-configuration`
  returned 404 without authentication. A real Nova action list explicitly
  reported that the list has no finish time; optional event-detail lookup
  returned an event result and derived its latest finish time. The new
  HTTP-only multi-user test override is **Live unverified**; only its fail-closed
  default, explicit opt-in, endpoint generation, and startup warning were tested
  locally.
- **Targeted telemetry check (2026-11-08 UTC; partial; uncommitted working tree
  based on `d954eba`):** After Ceilometer, Gnocchi, and Aodh were added to the
  test cloud, only `set_alarms` and the four new `get_gnocchi_*` tools were
  rerun through the MCP server. This partial check does not update the
  105-tool live summary above. All five tools passed at least one live path.
  A metric-ownership fix for metric-UUID-only lookups was retested live after
  the MCP server was recreated. Polled metrics were initially absent because
  the test cloud's ceilometer-compute agent had failed to reach libvirt at
  startup; after that agent was restarted, `cpu`, `memory.usage`, disk I/O,
  and network I/O measures were read through the tools. Aodh evaluated `cpu`
  `rate:mean` alarms to the expected `ok` and `alarm` states. Test alarms were
  deleted.
- **Targeted aggregation check (2026-11-09 UTC; partial; uncommitted working
  tree based on `a5115d3`):** only the new `get_gnocchi_aggregates` tool was
  run through the MCP server. The test project had one instance, so ranking
  and grouping returned one series each. After that run, null-gap output,
  metric-name validation, and the failure hint were changed; those changes
  and the core aggregation paths were rerun through a second streamable-HTTP
  MCP server started from the current working tree.
- **Targeted openstacksdk-usage check (2026-11-10 UTC; partial; commit
  `c2de34c`, which merges PR #83 and locks openstacksdk 4.22.0):** only the
  paths changed by that merge were run, through an in-process MCP client with
  modification tools enabled, as an administrator, with the locked
  dependencies (openstacksdk 4.22.0, fastmcp 3.4.10). The test cloud was a
  single-node deployment (compute microversion up to 2.100) with Nova,
  Neutron, Cinder (with backup), Glance and Heat; Octavia, Neutron QoS and
  port forwarding were absent, and only one compute host was available.
  Asynchronous operations were polled with openstacksdk until their final
  state (300 s per state; 600 s for backups). 73 checks ran: 68 passed; the
  5 failures came from the test script (output parsing, a metadata argument
  passed as a string, and a check aimed at the wrong tool). A retest of those
  paths passed for lock/unlock reporting, metadata set and metadata kept after
  rebuild. `get_project_details` reports resource counts, not quotas, so it
  does not cover the corrected quota field of `get_project_info()`, which no
  registered tool calls; that fix is unit-tested only. All test resources were
  deleted. This partial check does not update the 105-tool summary above.
- **fastmcp 4 dependency check (2026-11-10 UTC; partial; uncommitted working
  tree based on `aa668de`):** `uv.lock` moved to fastmcp 4.1.6 and mcp 2.3.0,
  and the `mcp-server` image now installs exactly the `uv.lock` packages. The
  same targeted check as above was repeated with these dependencies through an
  in-process MCP client, with three test-script errors corrected and the
  `get_project_details` check removed; it also read `get_gnocchi_service_info`
  and `get_gnocchi_metrics`. 74/74 checks passed, and all test resources were
  deleted. A locally built `mcp-server` image served 110 tools over Streamable
  HTTP, and 13 read tools, including the two Gnocchi read tools named above
  plus `get_gnocchi_resources`, returned results. A locally built `mcpo-proxy`
  image (mcpo 0.0.20, mcp 1.30.0, FastAPI 0.128.0) connected to that server,
  exposed 110 tools, and returned results for `get_service_status`,
  `get_gnocchi_resources` and `get_volume_list`. Neither image was published.
  This partial check does not update the 105-tool summary above.
- **Targeted boot-from-volume check (2026-11-10; working tree based on
  `84c346d` with the `set_instance` boot-from-volume change, served by a
  locally rebuilt `mcp-server` image):** one `set_instance` create call with
  `boot_from_volume` and `volume_size=10` created three servers on
  `private-net`. `get_instance` reported all three ACTIVE, and
  `get_server_volumes` reported for each a bootable, in-use 10 GB volume of
  type `__DEFAULT__` at `/dev/vda`. Booting from an existing volume
  (`boot_volume`) and volume deletion with the server were not exercised. The
  three servers were left running for the user. This partial check does not
  update the 105-tool summary above.
- **OpenStack 2026.1 live checks (2026-11-10 UTC; disposable OzarLand
  openstack-quick-lab cloud, Kolla-Ansible 22.2.0 all-in-one, compute
  microversion up to 2.103; administrator account):** `scripts/live_tool_check.py`
  ran with modification tools enabled, in process with openstacksdk 4.22.0 and
  4.9.0, and over Streamable HTTP with the PyPI package as the server. Final
  states were polled with openstacksdk, and no test resource was left behind.
  - **Release 3.7.3 (`aa668de`), cloud without Cinder:** 238/242 calls and
    54/54 final-state checks in each modification run; 72/76 calls read-only.
    57 tools passed, 5 passed with their Cinder section reported unavailable,
    40 needed an absent service, and 3 reached error paths only. The 4
    failures were `get_gnocchi_*` calls on a cloud without Gnocchi, and
    `get_gnocchi_measures` was not called (109 of 110 tools). The 13
    Cinder tools called reported "Block Storage (Cinder) service is not
    available" in about 0.01 s, without endpoint URLs.
  - **Release 3.7.6 (`f528b03`), Cinder added (LVM, NFS backups):** 248/253
    calls and 59/59 final-state checks in each modification run (the PyPI
    install resolved fastmcp 4.1.7). 74 tools passed, 27 needed an absent
    service (Octavia, Aodh, Neutron QoS), and 3 reached error paths only.
    `set_volume_backups` was partial and 4 `get_gnocchi_*` tools failed; both
    came from test-script errors fixed in the next record, which also calls
    `get_gnocchi_measures` (109 of 110 tools called here).
  - **Targeted Cinder and boot-from-volume checks on 3.7.6** (openstacksdk
    4.22.0 and 4.9.0): attach and detach, full and incremental backups of an
    attached volume, restore to a new volume and onto the source volume,
    snapshots, transfers and composite reports with Cinder passed (30/30 calls,
    24/24 checks). `set_instance` create from a new 1 GB root volume with
    `volume_type`, from an existing bootable volume, and for two servers in one
    call reached ACTIVE; `boot_source` was right in summary and detailed modes;
    the root volume was deleted with the server and kept with
    `delete_on_termination=false`; six invalid option combinations were
    refused without creating a server (19/19 calls, 20/20 checks), and a
    separate call with an in-use boot volume was refused the same way.
  - **Gnocchi error and live-script fixes (working tree based on `f528b03`):**
    256/256 calls and 61/61 final-state checks with openstacksdk 4.22.0 and
    4.9.0, all 110 tools called: 75 passed, 32 needed an absent service
    (including the five `get_gnocchi_*` tools, which now report "Metric service
    (Gnocchi) is not available"), 3 reached error paths only, none partial or
    failed.
  - **Multi-user HTTP mode (PyPI 3.7.6 server, HTTP-only test override):** two
    projects, each with a non-admin `member` user and an Application
    Credential. Missing, wrong or mismatched credentials returned 401 while the
    server's administrator `OS_*` variables were still set (no fallback). OAuth
    discovery routes and `/register` returned 404. Each user saw only its own
    project's servers and networks, could neither find nor stop the other
    project's server, and stopped and started its own; 20 concurrent requests
    from both users kept their identities. With shared Bearer authentication, a
    missing or wrong token returned 401. A deleted credential was rejected on
    the next request while the other user kept working. No credential secret
    appeared in the server logs, and the `INSECURE TEST MODE` warning was
    logged (28/28 checks).
  - **Docker:** the published image `call518/mcp-server-openstack-ops:1.0.5`
    (fastmcp 4.1.6, mcp 2.3.0 and openstacksdk 4.22.0, as in `uv.lock`) with
    the 3.7.6 source mounted as in `docker-compose.yml`: 78/78 calls read-only,
    and 256/256 calls and 61/61 final-state checks with modification tools,
    using the live script of the next record. `Dockerfile.MCP-Server` could
    not be rebuilt from the test network, whose proxy blocks the Rocky Linux
    mirrors.

  These checks are partial for Octavia, Aodh, Neutron QoS, port forwarding,
  Gnocchi with data, and paths that need a second compute host, and do not
  update the 105-tool summary above.
- **Local unit tests (2026-11-10; working tree based on `f528b03` with the
  Gnocchi error and live-script fixes):** 479/479 (100%) with fastmcp 4.1.6
  and openstacksdk 4.1.0, 4.9.0 and 4.22.0; no failures or skipped tests. The
  three new Gnocchi regressions fail on the previous code.
- **Local unit tests (2026-11-10; working tree based on `f528b03`, with two
  corrupted headings in `prompt_template.md` repaired):** 476/476 (100%) with fastmcp
  4.1.6 and openstacksdk 4.1.0, 4.9.0 and 4.22.0, run as
  `python -m pytest -q tests`; no failures or skipped tests. These tests
  include the `set_instance` create root-disk regressions (local disk, a new
  volume from the image, an existing bootable volume, and refused option
  combinations), the instance `boot_source` regressions, the
  `services.core.get_service_status` identity-endpoint fallback regression,
  MCP action-description and
  advanced-parameter forwarding regressions, the insecure-HTTP opt-in
  regressions, Gnocchi project-scoping and aggregation-input regressions,
  Claude Desktop bundle manifest and release-asset checks, regression tests
  built on real openstacksdk resource objects, and a static check that every
  `conn.<service>.<method>()` call and keyword exists in the installed
  openstacksdk; they do not replace live service validation.
- **Local security-group-rule tests (2026-11-11; uncommitted working tree
  based on `e522451`):** 492/492 (100%) with fastmcp 4.1.6 and the locked
  openstacksdk 4.22.0, run as `python -m pytest -q tests`; no failures or
  skipped tests. The new 16-case security-group-rule regression set covers
  exact create/delete SDK calls, single-port normalization, explicit CIDR or
  project-owned remote-group selection, protocol, port-range and IPv4/IPv6
  validation, and rejection of cross-project groups or rules belonging to
  another security group. Existing registration tests also verify the new
  tool's read-only write guard. No live OpenStack rule was created or deleted,
  so `set_security_group_rules` remains **Live unverified**.
- **Local integration tests (2026-11-11; uncommitted merge of PR #85 into
  `c8d4f51`, including live-harness integration fixes):** 497/497 (100%) with
  fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `python -m pytest -q tests`; no failures or skipped tests. Two new harness
  regressions verify optional-service routing for Gnocchi, Aodh, Heat, Cinder
  and Cinder Backup. The harness now calls the 111th tool,
  `set_security_group_rules`, and checks restricted-CIDR rule creation and
  deletion, but those harness paths were not run against a live cloud in this
  integration, so their existing live statuses do not change.
- **Targeted Octavia read check (2026-11-12; partial; uncommitted working
  tree based on `05dfd12`):** Octavia GET responses report pool and
  health-monitor relations only as `listeners`, `loadbalancers`,
  `healthmonitor_id` and `pools`; the create-only `listener_id` and `pool_id`
  were `None`. Octavia also rejected `GET /v2.0/lbaas/pools?listener_id=...`
  with 400, which made `get_load_balancer_details` fail. After the fix, the
  service functions were called in the running `mcp-server` container (source
  mounted, openstacksdk Octavia proxy) against one HTTP load balancer with one
  listener, one pool of two members and one TCP health monitor:
  `get_load_balancer_details`, `get_load_balancer_pools` (all and by
  listener), `set_load_balancer_pool` (show),
  `get_load_balancer_health_monitors` (all and by pool) and
  `set_load_balancer_health_monitor` (show) all returned the expected
  relations (7/7 read calls). Calls went through the service layer, not the
  MCP transport. After the `mcp-server` container was restarted,
  `get_load_balancer_details` also succeeded through OpenWebUI and the MCP
  server for the same load balancer. No resource
  was created or changed. This partial check does not update the 105-tool
  summary above.
- **Local load-balancer relation tests (2026-11-12; same working tree):**
  500/500 (100%) with fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. Two new regressions build
  pools and health monitors in the Octavia GET response shape, and existing
  tests now assert that no `listener_id` filter is sent to the pool list. The
  two new regressions failed on the previous code.
- **Targeted cross-project read check (2026-11-13 UTC; partial; uncommitted
  working tree based on `3882adc`):** issue #86's `all_projects` parameter was
  run on a Kolla-Ansible single-node OpenStack Epoxy cloud (compute
  microversion up to 2.100) with openstacksdk 4.22.0 and fastmcp 4.1.6. A test
  project held one `member` user with a server, a 1 GB volume and a snapshot;
  the administrator's project held two servers and two volumes, and the
  `service` project one Octavia amphora. The six tools
  `get_instance_details`, `search_instances`, `get_instances_by_status`,
  `get_volume_list`, `get_volume_snapshots` and `get_project_details` were
  called in fixed-credential mode (tool functions in process, administrator and
  `member`, switch on and off; 36 calls) and in multi-user mode (a local
  Streamable HTTP server with the HTTP-only test override and an Application
  Credential per user; 14 calls). All 50 calls returned the expected outcome.
  With the switch off, every `all_projects=true` call returned the
  "Cross-project reads are disabled" error. With it on, the administrator
  listed servers of three projects, volumes of two, the other project's
  snapshot, and three projects, each row with its project name. For `member`,
  Nova and Keystone denied the request (HTTP 403) and the tools returned the
  policy-denial error; Cinder instead returned only the member's own volume and
  snapshot, which carried `scope.warning`. Calls without `all_projects` stayed
  current-project only. No credential secret appeared in the multi-user server
  log. Not covered: setup B (a dedicated role with a policy override), a
  restricted Application Credential (setup C), and the policy rule names and
  defaults on this cloud. The test project, user, Application Credentials and
  resources were left for further checks. This partial check does not update
  the 105-tool summary above.
- **Local cross-project read tests (2026-11-13; same working tree):** 523/523
  (100%) with fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. The 23 new cases cover the
  disabled switch (no OpenStack connection), policy denial as an error,
  the narrowed-result warning, project-name fallback to IDs, boot-volume image
  resolution for another project's server, project summaries, and
  current-project-only defaults for listings and name lookups.
- **Local server-instructions tests (2026-11-13; uncommitted working tree
  based on `86ac7f6`):** 526/526 (100%) with fastmcp 4.1.6 and the locked
  openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped
  tests. The server now sends `server_instructions.md` as MCP server
  instructions and no longer registers the three `prompt_template_*` prompts.
  The three new cases check that the instructions stay within 4,096
  characters and that in-process FastMCP clients in the legacy (`initialize`)
  and current (`server/discover`) protocol modes receive the instructions and
  an empty prompt list. Whether Claude Code, Claude Desktop or Open WebUI
  shows the instructions to the model was not checked live.
- **Targeted cross-project policy and setup C check (2026-11-13 UTC; partial;
  source `cb2ae87`, no code change):** on the same Kolla-Ansible cloud, the
  default Nova, Cinder and Keystone policies were read on the controller with
  `oslopolicy-policy-generator`; no policy override was present. The rules are
  listed under [cross-project reads guide](cross-project-guide.md#reference-policy-rules-and-delegation). Two
  Application Credentials of the administrator were then used through a local
  multi-user Streamable HTTP server (HTTP-only test override,
  `ALLOW_CROSS_PROJECT_READ=true`, `ALLOW_MODIFY_OPERATIONS=true`):
  - Roles limited to `reader`: `get_instance_details`, `search_instances`,
    `get_instances_by_status` and `get_project_details` with `all_projects=true`
    returned the policy-denial error, and `get_volume_list` and
    `get_volume_snapshots` returned the current project only with
    `scope.warning`. The project-scoped `get_instance_details` call succeeded.
    A `set_volume` create probe also succeeded, because Cinder 2025.1 defaults
    `enforce_new_defaults` to `false`; the probe volume was deleted.
  - The `admin` role with access rules that allow only `GET` on compute,
    identity, image, network and `volume`: the three instance tools and
    `get_project_details` read across three projects, and a `set_keypair`
    create probe was rejected with HTTP 401; no keypair was created. Cinder
    rejected every request with HTTP 401, including reads, because Kolla-Ansible
    sets Cinder's `[keystone_authtoken] service_type` to `volume`, which is not a
    catalog service type. A first credential with the rule service
    `block-storage` failed the same way and was replaced.

  Not covered: setup B, and setup C on Cinder after its `service_type` is
  changed. The two credentials were left for further checks. This partial check
  does not update the 105-tool summary above.
- **Targeted other-project details check (2026-11-13 UTC; partial; uncommitted
  working tree based on `babe32b`):** `get_project_details` with
  `all_projects=true` and one project's name now returns that project's
  details. Tool functions were called in process in fixed-credential mode on
  the same cloud. As the administrator, the details of the test project and the
  `service` project (instances, vCPUs, RAM, volumes, size, snapshots, networks,
  ports, routers, floating IPs) matched counts read directly with
  openstacksdk, and the administrator's own project matched the call without
  `all_projects`. As `member`, every `all_projects` call returned the Keystone
  policy-denial failure, and the call without `all_projects` returned the
  member's project. All 9 calls returned the expected outcome. Not covered: a
  credential that can list projects but not read Nova or Cinder across
  projects. This partial check does not update the 105-tool summary above.
- **Local other-project details tests (2026-11-13; same working tree):**
  532/532 (100%) with fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. A new case pins the calls
  without `all_projects` for the current project's details, and passed before
  the change. Five further cases cover another project's details by name and
  by ID, an ambiguous name, a Nova policy denial and a narrowed Cinder result.
  The server instructions changed and stay within 4,096 characters.
- **Targeted Neutron cross-project read check (2026-11-13 UTC; partial;
  uncommitted working tree based on `83b5d9a`):** `get_network_details`,
  `get_routers`, `get_security_groups` and `get_floating_ips` gained
  `all_projects`. Tool functions were called in process in fixed-credential
  mode on the same cloud as the administrator and as `member`. Without
  `all_projects`, the output of the changed code and of `83b5d9a` was identical
  for both users (8 calls each; security group rules compared by ID, because
  Neutron does not keep their order). With the switch off, every
  `all_projects=true` call returned the "Cross-project reads are disabled"
  error. With it on, the administrator listed networks and security groups of
  three projects, including Octavia's groups in the `service` project, with no
  warning. Routers and floating IPs first came only from the administrator's
  project and carried `scope.warning`; after one router and one floating IP
  were added to the test project, both lists showed two projects with no
  warning. `member` received its own resources and, for networks, the shared
  external network of another project; every result carried `scope.warning`,
  and rows fell back to project IDs because the member cannot list projects.
  All 32 calls with the changed code returned the expected outcome. The test
  router and floating IP were left for further checks. This partial check does
  not update the 105-tool summary above.
- **Local Neutron cross-project read tests (2026-11-13; same working tree):**
  550/550 (100%) with fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. Four new cases pin the
  calls and rows without `all_projects` and passed before the change. Fourteen
  further cases cover the disabled switch, other projects' rows and names,
  unknown owners, the shared-resource rule for the warning, and the tool
  responses. An existing test caught that the network tool had changed its
  default call to the service, which was then restored.
- **Targeted backup, volume group and server group cross-project read check
  (2026-11-14 UTC; partial; uncommitted working tree based on `e9cd4ac`):**
  `get_volume_backups`, `get_volume_groups` and `get_server_groups` gained
  `all_projects`. The `member` user created a server group, a backup of its
  volume and a generic volume group in the test project; the administrator
  created a public group type for it, because Cinder reserves the built-in
  `default_cgsnapshot_type` for consistency-group migration. Tool functions
  were called in process in fixed-credential mode. Without `all_projects`, the
  output of the changed code and of `e9cd4ac` was identical for both users (3
  calls each). With the switch off, every `all_projects=true` call returned the
  "Cross-project reads are disabled" error. With it on, the administrator
  listed the test project's backup, group and server group with the project
  name and no warning. The first run showed that Cinder returns a group's
  `project_id` only from microversion 3.58 and shows backup and group owners
  only to administrators (`backup:backup_project_attribute` and
  `group:group_project_attribute` are `rule:admin_api`); group owners are now
  read at 3.58, and a result without any visible owner carries its own
  warning. For `member`, the backup and group lists returned its own items
  without an owner and that warning, and the server group list returned its
  own group with the narrowed-result warning. All 18 calls with the final code
  returned the expected outcome. The test resources and group type were left
  for further checks. This partial check does not update the 105-tool summary
  above.
- **Local backup, volume group and server group tests (2026-11-14; same working
  tree):** 565/565 (100%) with fastmcp 4.1.6 and the locked openstacksdk
  4.22.0, run as `uv run pytest -q`; no failures or skipped tests. Three new
  cases pin the calls and output without `all_projects` and passed before the
  change. Twelve further cases cover the disabled switch, other projects' rows,
  policy denial, the narrowed and hidden-owner warnings, and group owners read
  at microversion 3.58.
- **Targeted image, Heat and load balancer cross-project read check
  (2026-11-14 UTC; partial; uncommitted working tree based on `cc45211`):**
  `get_image_detail_list`, `get_heat_stacks` and `get_load_balancer_list`
  gained `all_projects`. The default Glance, Heat and Octavia list policies were
  read on the controller first: Glance shows other projects' private images
  only to administrators, Heat's `stacks:global_index` is `rule:deny_everybody`,
  and Octavia's `loadbalancer:get_all-global` requires `role:admin`. The
  `member` user created a private image, a Heat stack and a load balancer in
  the test project. The load balancer ended in `ERROR` because the Octavia
  worker could not reach the new amphora on the management network; its listing
  was still enough for this check. Tool functions were called in process in
  fixed-credential mode. Without `all_projects`, the output of the changed code
  and of `cc45211` was identical for both users (3 calls each; volatile timing
  fields removed). With the switch off, every `all_projects=true` call returned
  the "Cross-project reads are disabled" error. With it on, the administrator
  listed images of three projects and load balancers of two projects with no
  warning. `member` received its own and public images, and only its own load
  balancer, each with `scope.warning`. Both users received the policy-denial
  error from Heat. The first run returned an empty stack list instead: the
  SDK proxy returns error responses from raw requests unless `raise_exc=True`
  is passed, and keystoneauth's `Forbidden` was not recognized as a denial.
  Both were fixed, also for the volume group owner request. All 18 calls with
  the final code returned the expected outcome. The test resources, including
  the failed load balancer and its amphora, were left in place. This partial
  check does not update the 105-tool summary above.
- **Local image, Heat and load balancer tests (2026-11-14; same working tree):**
  576/576 (100%) with fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. Three new cases pin the
  calls and output without `all_projects` and passed before the change. Eight
  further cases cover the disabled switch, other projects' rows, public images
  in the scope check, Heat's `global_tenant` request and its denial through
  keystoneauth's `Forbidden`, load balancer scope across pages, and the
  narrowed warning.
- **Targeted setup B and setup C check with policy overrides (2026-11-14 UTC;
  partial; source `4dfd71f`, no code change):** the test cloud was changed with
  Kolla-Ansible: policy overrides for Nova (`servers:*:get_all_tenants`),
  Keystone (`identity:list_projects`) and Heat (`stacks:global_index`) that add
  a new `cross_project_reader` role, and Cinder's `[keystone_authtoken]
  service_type` set to `block-storage`; then
  `kolla-ansible reconfigure -t nova,keystone,heat,cinder` (no failed task).
  The `member` user received the role in the test project. Tool functions were
  called in process in fixed-credential mode with `all_projects=true`, after an
  administrator-owned server group and Heat stack were added. With the role,
  `member` listed servers of three projects, every project, and Heat stacks of
  two projects with no warning. Server groups, volumes, networks, images and
  load balancers stayed narrowed to what the member can see, with
  `scope.warning`: Nova checks `context_is_admin` in code before its
  `os-server-groups:index:all_projects` rule, so the override added for it had
  no effect and was removed with a second `kolla-ansible reconfigure -t nova`.
  The administrator's results matched. Setup C was then repeated through a
  local multi-user Streamable HTTP server with a new Application Credential
  holding the `admin` role and `GET`-only access rules whose volume rule names
  `block-storage`: all six phase-1 tools read across projects, including
  volumes of two projects and the other project's snapshot, while `set_volume`
  and `set_keypair` create probes were rejected with HTTP 401 and created
  nothing. Every call returned the expected outcome (setup B: 8 tools for each
  user, then 3 again after the extra resources; setup C: 7 reads and 2 probes). The overrides, role and
  test resources were left in place. This partial check does not update the
  105-tool summary above.
- **Targeted Claude Desktop multi-user check through `mcp-remote` (2026-11-14
  UTC; partial; source `6f9157f`, no code change):** the Docker Compose
  `mcp-server` ran with `MCP_MULTI_USER=true`, the HTTP-only test override and
  `ALLOW_CROSS_PROJECT_READ=true`, without Bearer authentication. Claude Desktop
  on Windows started `mcp-remote@0.15.2` from `claude_desktop_config.json`,
  passing the test `member` user's new Application Credential (roles `member`
  and `cross_project_reader`) as the two `X-OpenStack-Application-Credential-*`
  headers through `env` values. Asked for its project's VMs, Claude listed only
  the test project's server. Asked for VMs of every project, it listed servers
  of three projects; asked for volumes of every project, it listed only the
  member's volume and reported the narrowed-result warning. The server log
  recorded 4 tool calls with no failure and contained neither the credential ID
  nor the secret. With the first character of the secret changed, Claude
  Desktop's tool calls failed with an authentication error. With only the last
  character changed, the calls succeeded: a direct Keystone check showed that
  any change from the 73rd character on is accepted, because Keystone's default
  `password_hash_algorithm` is bcrypt, which uses only the first 72 bytes of the
  86-character secret; changes at the 71st and 72nd characters were rejected.
  This is Keystone behavior; the server passes the secret through unchanged.
  Not covered: a missing secret header, Bearer authentication together with the
  credential headers, and HTTPS. This partial check does not
  update the 105-tool summary above.
- **Local Heat stack input tests (2026-11-15; uncommitted working tree based on
  `3dcc6b2`):** 582/582 (100%) with fastmcp 4.1.6 and the locked openstacksdk
  4.22.0, run as `uv run pytest -q`; no failures or skipped tests. Seven
  new or changed cases cover the `set_heat_stack` `files`, `environment` and
  `timeout_mins` inputs reaching the SDK request body (the old `timeout`
  keyword was dropped by the SDK), empty tags left out of the request, `update`
  with `existing=true` sent as a `PATCH` of only the supplied fields, the
  default `update` `PUT` with files, `validate` posting the template, files and
  environment to `/validate`, rejection of malformed `files`, and
  `get_heat_stack_details` passing `nested_depth`. No live stack was created,
  updated or validated with this code, so these paths remain **Live
  unverified**.
- **Targeted Heat autoscaling check (2026-11-15; partial; release 3.9.1,
  source `4125321`):** on the single-node Kolla test cloud (QEMU TCG), an MCP
  client built an Octavia load balancer with an `OS::Heat::AutoScalingGroup`
  (min 2, max 4) whose members (a server and a pool member) came from a nested
  template passed in `files`, without `OS::Heat::Stack`, plus Aodh CPU alarms
  (5-minute granularity, 4 evaluation periods, 1200-second cooldown). In an
  earlier attempt with the same release, `set_heat_stack` `validate` accepted
  a template with its nested member template in `files`. The stack deployed
  with two members. With `stress-ng` holding both members at 100% CPU, alarms
  added a third and then a fourth member about 20 to 30 minutes apart; the
  user confirmed all four were ONLINE and the floating IP answered from each in
  turn. After `stress-ng` stopped, members were removed one at a time down to
  two; afterwards the stack status was complete, `timeout_mins` read back 90,
  and the pool held only the two remaining members, both ONLINE. The scaling
  previously failed with HTTP 403 when members were `OS::Heat::Stack`
  resources (trust redelegation). Results were observed by
  the user and are not backed by saved command output. Not checked: stack
  events for failures, `environment`, `update` with `existing=true`, and
  `nested_depth`; these stay **Live unverified**. This partial check does not
  update the 105-tool summary above.
- **Local Barbican and TLS listener and pool tests (2026-11-15; uncommitted
  working tree based on `e161831`):** 608/608 (100%) with fastmcp 4.1.6, the
  locked openstacksdk 4.22.0 and cryptography 50.0.0, run as `uv run --frozen
  pytest -q`; no failures or skipped tests. Twenty-six new cases in
  `tests/test_key_manager.py` cover the ten Barbican tools, the listener TLS
  parameters and the pool backend re-encryption parameters against autospecced
  openstacksdk key-manager and Octavia proxies: secret
  listing paginates and drops any payload field; secret lookups by name, ID or
  href use the metadata API and never call the SDK's payload-downloading
  `get_secret`/`find_secret`; an ambiguous name is refused; a self-signed
  secret is a loadable PKCS#12 bundle with the requested IP and DNS SANs, and
  the result contains neither the private key nor the payload; `set_secret`
  rejects any payload-style action and has no payload parameter; containers
  resolve secret names; asymmetric orders get RSA 2048 defaults and keep
  `container_ref`; ACL `add_users` merges users and `set` replaces users and
  project access; a missing `key-manager` endpoint is reported as unavailable;
  `TERMINATED_HTTPS` without `default_tls_container_ref` is refused before any
  Octavia call; secret names and certificate container names resolve to hrefs
  for create and set; a certificate error carries the prerequisite hint; and
  listener results report the TLS references. Pools send `tls_enabled`, the CA
  and TLS versions through the SDK, with the CA name resolved to an href; with
  `tls_container_ref` (client authentication, mTLS) they send `POST /lbaas/pools` or
  `PUT /lbaas/pools/{id}` to the Octavia API instead, the PUT carrying only
  updatable fields; `show` reads `tls_container_ref` from the Octavia response
  and listings report the TLS fields; the tool rejects an invalid `tls_enabled`
  and splits comma lists. The tool registration test now expects 61 read tools
  and checks the runtime write guard of the four new `set_*` tools. No live
  cloud was reached (the lab host did not answer), so every Barbican path, the
  TLS listener and pool parameters, and non-terminated HTTPS setups remain **Live
  unverified**.
- **Local audit-fix tests (2026-11-16; uncommitted working tree based on
  `e161831`):** 611/611 (100%) with fastmcp 4.1.6, the locked openstacksdk
  4.22.0 and cryptography 50.0.0, run as `uv run --frozen pytest -q`; no
  failures or skipped tests. New or changed cases cover listener results that
  carry `provisioning_status` and `operating_status`, `set_load_balancer`
  `status` reading Octavia's status tree (and failing when that call fails),
  and `get_quota` summing compute usage from the flavor embedded in each
  server, reporting null with `unsized_instances` instead of 0 when a flavor
  cannot be sized. Docstring and message corrections (the four Octavia tools
  that listed unimplemented actions, the listener's supported-action message,
  and `set_server_dump`) have no dedicated tests.
- **Local asynchronous result message tests (2026-11-16; uncommitted working
  tree based on `9ffc449`):** 626/626 (100%) with fastmcp 4.1.6 and the locked
  openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped tests.
  Results of writes that OpenStack only accepts no longer claim completion.
  Octavia create, update and delete results for load balancers, listeners,
  pools, members, health monitors, and L7 policies and rules say "accepted"
  instead of "successfully", and create and update results add "check
  provisioning_status before use"; the load balancer `set`, L7 policy create
  and L7 rule create results now carry `provisioning_status`. Cinder volume
  create, delete, extend, attach and detach, snapshot create and delete, and
  volume creation from a snapshot say "accepted". Nova start, stop, pause,
  unpause, suspend, resume, delete, shelve, unshelve, rescue, unrescue, resize
  confirm and revert, and migration confirm, revert, abort and force-complete
  say "initiated". Fifteen new cases cover four Octavia write paths, thirteen
  instance actions and volume creation. No live check was run for this change.
- **Targeted Barbican, TLS listener, status and quota check (2026-11-15 and
  2026-11-16; partial; uncommitted working tree based on `e161831`):** on the
  single-node Kolla test cloud, with the Docker Compose stack in single-account
  mode and an administrator account. Through OpenWebUI, `set_secret`
  (`create_self_signed_tls`) created a secret with two IP SANs; the result held
  the href, public certificate, fingerprint and expiry, and no key or payload.
  `set_load_balancer_listener` then created a `TERMINATED_HTTPS` listener on
  port 443, given the secret by name and the existing HTTP pool. Read through
  openstacksdk inside the MCP container, the listener and the existing HTTP
  listener were ACTIVE/ONLINE and shared the pool, whose two members were
  ONLINE. That run's listener results lacked state fields, so the model could
  not confirm completion; after the fix, `set_load_balancer` `status`, called
  in the container, returned the same states as a tree. `get_quota` reported
  2 vCPUs and 4096 MB for two `m1.small` servers (0 and 0 before the fix).
  Later on 2026-11-15, the user ran the same request through a Claude client,
  which created a new secret (certificate valid from 16:09:37 UTC, the
  creation time minus five minutes) and listener the same way. From a
  member VM, `curl -vk` to the floating IP and to the VIP completed a TLSv1.3
  handshake (`TLS_AES_256_GCM_SHA384`, h2 negotiated) presenting that
  self-signed certificate (CN and issuer 192.168.35.169), and each returned
  HTTP 200 from a different one of the two HTTP members; the output was
  shared by the user. The client's listener-state polling results were not
  shared. Not checked: Barbican policy for a non-administrator, `sni_container_refs`, the other Barbican tools, pool
  backend re-encryption, and listener state fields as read by an MCP client. This
  partial check does not update the 105-tool summary above.
- **Local ignored-parameter fix tests (2026-11-17; uncommitted working tree
  based on `568b098`):** 639/639 (100%) with fastmcp 4.1.6 and the locked
  openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped tests.
  Thirteen new cases: `set_subnets` create omits an unset `gateway_ip` and
  forwards an explicit one and `description`; `set_network_ports` create omits
  unset `security_groups` and forwards explicit groups and `description`;
  `set_volume` rejects each of seven unimplemented parameters and `set_project`
  rejects `parent` and `tags`, both without calling the backend. An offline
  openstacksdk 4.22.0 serialization check showed that the previous calls sent
  `"gateway_ip": null` and `"security_groups": []`. No live check was run, so
  the subnet and port create paths are **Live unverified**. The
  `set_network_agents` enable/disable path was also marked **Live unverified**:
  the live tool script calls only action="list". The `set_server_dump` wording
  of the 2026-11-04 summary was corrected; its counts are unchanged.
- **Local Glance ownership and bulk-limit tests (2026-11-17; uncommitted
  working tree based on `b0bcada`):** 652/652 (100%) with fastmcp 4.1.6 and
  the locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or
  skipped tests. Thirteen new cases: `set_image` update and delete,
  `set_image_metadata` set and `set_image_visibility` set refuse another
  project's public image, pick the owned image over a foreign one with the
  same name, and refuse an ambiguous owned name; `show` still reads a foreign
  public image; `set_image` create reports a record without data; and
  `set_instance` refuses a `name_contains` search that reports more than 200
  matches without acting, while a complete result still runs. Delete had
  previously used a lookup that also accepted other projects' public, shared
  and community images. No live check was run, so these image write paths are
  **Live unverified**.
- **Local quota percentage, list-limit and instance-filter tests, and cleanup
  (2026-11-17; same uncommitted working tree):** 674/674 (100%) with fastmcp
  4.1.6 and the locked openstacksdk 4.22.0, run as `uv run pytest -q`; no
  failures or skipped tests. Twenty-six new cases. `get_quota` reports
  `usage_percent`, null for unlimited, zero or missing limits and for unknown
  usage, and reports a failed backup or security group rule count as null with
  its error instead of 0. `LIST_MAX_LIMIT` (default 100, previously a fixed
  200) caps one page of `get_instance_details` and `search_instances`, and an
  invalid value fails with the variable named, including in
  `get_load_balancer_list`. Filter-based `set_instance` now lists the project
  once and requires every given filter to match: `name_contains` with `status`
  previously selected the union of both, and `flavor_contains` and
  `image_contains` failed on the dict-valued flavor and image or, alone,
  matched nothing. `INSTANCE_FILTER_MAX_MATCHES` (default 100) refuses a larger
  target set without acting, invalid values and statuses are refused, and a
  listing failure stays redacted. The two `set_instance` cases of the previous
  record were replaced. Two tests of removed unused code (`services/core.py`)
  were deleted. No live check was run.
- **Local Cinder QoS association tests (2026-11-17; uncommitted working tree
  based on `b4a1a41`):** 679/679 (100%) with the locked openstacksdk 4.22.0,
  run as `.venv/bin/python -m pytest -q`; no failures or skipped tests. Seven
  targeted QoS and registration cases cover associate,
  accepted-but-not-yet-confirmed reporting, disassociate, disassociate-all,
  association listing, missing and ambiguous volume types, and
  modification-disabled registration guards. `compileall` also passed. The
  restricted Codex sandbox stalled every Python thread handoff, including a
  standalone `asyncio.to_thread(lambda: 42)`; the same previously stalled
  test passed outside that sandbox, and the full suite then completed in
  124.62 seconds. No live Cinder association was changed, so the new
  association paths are **Live unverified**.
- **Local catalog endpoint tests (2026-11-20; uncommitted working tree based on
  `74de4a4`):** 695/695 (100%) with fastmcp 4.1.6 and the locked openstacksdk
  4.22.0, run as `uv run --locked --extra dev python -m pytest -q tests`; no
  failures or skipped tests. 17 new cases cover the `OS_ENDPOINT_SOURCE` and
  `OS_INTERFACE` defaults, accepted and rejected values, startup rejection of
  invalid values, catalog and unchanged configured endpoints in both
  connection modes, the HTTPS-only session for catalog URLs, and Cinder
  absence detection in catalog mode.
- **Targeted catalog endpoint check (2026-11-20 UTC; partial; same working
  tree):** multi-user mode with one project-scoped Application Credential that
  carries non-admin roles, `ALLOW_MODIFY_OPERATIONS=false`, through Streamable
  HTTP on `127.0.0.1`. The target cloud publishes each service on its own
  HTTPS hostname; its internal catalog endpoints are plain-HTTP cluster
  addresses that cannot be reached from the client. As a baseline, release
  4.0.4 (configured endpoints) authenticated, but compute, network, volume,
  image and Heat calls went to the Keystone host on the configured ports and
  failed, and Octavia and Barbican calls were rejected because their internal
  catalog endpoints use HTTP. With `OS_ENDPOINT_SOURCE=catalog` and
  `OS_INTERFACE=public`, all 61 registered tools were listed. The 48 tools
  without required parameters were called with no arguments
  (`get_instance` also with `all_instances=true`); every call reached the
  intended service host. Unique-tool classification: 31 passed; 9 were denied
  by the cloud's policy for non-admin roles (`get_domains`,
  `get_hypervisor_details`, `get_identity_groups`, `get_key_manager_quotas`,
  `get_load_balancer_amphorae`, `get_role_assignments`, `get_secret_orders`,
  `get_user_list`, `get_volume_qos`); `get_resource_monitoring` was partial
  because its identity section was denied; 4 Gnocchi tools reported the
  metric service absent; 3 APIs are not served by this cloud
  (`get_network_qos_policies` and `get_volume_groups` returned 404,
  `get_secret_stores` reported a single secret store backend). The 13 tools
  that need a resource name or other required argument were not called, and
  no modification tool was registered, so those paths and catalog mode in
  single-account mode are **Live unverified**. A Claude Code CLI prompt then
  listed volume types through the same server. The server log contained
  neither the credential ID nor the secret. This partial check does not
  update the 105-tool summary above.
- **Local flavor visibility tests (2026-11-20; uncommitted working tree based on
  `74de4a4`):** 704/704 (100%) with fastmcp 4.1.6 and the locked openstacksdk
  4.22.0, run as `uv run --locked --extra dev python -m pytest -q tests`; no
  failures or skipped tests. 26 new cases cover same-origin GET/HEAD redirect
  following in the multi-user HTTPS session (relative and default-port
  targets, hop limit) and refusal of cross-host, cross-port, downgrade and
  non-GET redirects; flavor extra specs taken from the list, fetched below
  microversion 2.61, and reported as `null` with an error when unreadable;
  accelerator parsing; the `get_flavors` filters, ordering and warning; and
  server flavor name lookup with null sizes when unresolvable. The read-only
  tool count assertion is now 62.
- **Targeted flavor visibility check (2026-11-20 UTC; partial; this change
  applied together with the catalog-endpoint change of PR #89, then
  unmerged):** the
  target cloud publishes each service on its own HTTPS hostname, which this
  revision alone cannot reach, so the server ran from a working tree that
  combined both changes. Multi-user mode with one project-scoped Application
  Credential carrying non-admin roles, `ALLOW_MODIFY_OPERATIONS=false`, over
  Streamable HTTP on `127.0.0.1`. Before this change, compute version
  discovery received a same-origin redirect (`/v2.1` to `/v2.1/`) that the
  session refused, so every compute and block-storage request used the base
  microversion: flavor lists returned no extra specs and servers carried only
  a flavor ID. After it, the session negotiated compute 2.96, block storage
  3.71 and placement 1.39. `get_flavors` returned 24 flavors, all with extra
  specs, and `accelerators_only=true` returned the two PCI-passthrough GPU
  flavors; `get_instances_by_status` reported a flavor name and sizes for all
  11 active instances; `search_instances` on `flavor` matched the 6 expected
  instances, and the term `None` matched none. A run of the 49 read tools
  without required parameters found no new failures: `get_volume_groups`,
  which had returned 404, now passed (Cinder groups need microversion 3.13);
  the other failures were policy denials for non-admin roles, an absent
  Gnocchi service and APIs this cloud does not serve. `set_instance` with
  `flavor_contains`, which matches on these names, was not run and is **Live
  unverified**, as is this change with configured endpoints. This partial
  check does not update the 105-tool summary above.
- **Local tests after integrating PR #90 with PR #89 (2026-11-21; merge of
  `9326358` into PR #90's `b70c778`, before commit):** 721/721 (100%) with
  fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run --locked --extra dev python -m pytest -q tests`; no failures or
  skipped tests. The merge had documentation conflicts only; no live check was
  repeated on the merged tree.
- **Codex client path (2026-11-21; partial; source `c47c2f5`, documentation
  change only):** Codex in the ChatGPT desktop app started the server from
  `~/.codex/config.toml` with `uvx mcp-openstack-ops --type stdio`, the
  OpenStack account in the `env` table and `startup_timeout_sec = 120`, and its
  tools could be used. The app and package versions and the calls made were not
  recorded. Codex CLI, the IDE extension and the HTTP `url` path are **Live
  unverified**. No code changed, so no unit tests were rerun. This partial check
  does not update the 105-tool summary above.
- **Local unit tests after the bundle setting descriptions changed (2026-11-21;
  uncommitted working tree based on `f1ab24f`):** 722/722 (100%) with fastmcp
  4.1.6 and the locked openstacksdk 4.22.0, run as `uv run pytest -q`; no
  failures or skipped tests. The Claude Desktop bundle now marks
  `OS_HEAT_STACK_CFN_PORT` optional and states that the server does not read
  it, and notes that no current tool calls the Placement API. Server behavior
  did not change, so no live check was run.
- **Local Neutron QoS rule and attachment tests (2026-11-22; uncommitted
  working tree based on `96ad042`):** 734/734 (100%) with fastmcp 4.1.6 and the
  locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped
  tests. Twelve new cases cover listing policies shared by other projects
  separately, the shared-policy warning, `update` keeping an omitted `shared`
  value, rule changes refused on policies the project does not own, rule type
  and field validation, `update_rule`/`delete_rule` reading the type from the
  policy, port association confirmed and not confirmed by read-back, refusal of
  other projects' targets and unknown target types, floating IP
  disassociation that requires the named policy, and router gateway
  association that sends only `network_id` and `qos_policy_id`. The
  registration test now also checks the new `set_network_qos_policies` actions
  and their modification guards. No live check was part of this record; see
  the next record.
- **Targeted Neutron QoS check (2026-11-21 UTC; partial; same uncommitted
  working tree):** Kolla-Ansible all-in-one OpenStack 2025.1, ML2/OVS with the
  hybrid iptables firewall, the QoS service plugin, OVS agent `qos` and L3
  agent `fip_qos,gateway_ip_qos` extensions. The working-tree server was
  called through FastMCP's in-memory client as the project administrator with
  `ALLOW_MODIFY_OPERATIONS=true`; the deployed server was not updated. A
  scripted run made 64 checks, 62 passed: all 39 MCP calls returned the
  expected success or error, and 23 of 25 read-back and OVS checks passed.
  Policy create, show,
  rename, description, share on and off (the value was kept when omitted)
  and delete; one rule of each of the five types added, a bandwidth rule
  updated and a DSCP rule deleted, all read back; refusals of an unknown rule
  field, an unknown rule type, an unknown rule ID, an empty update, an
  unknown target type, a router without a gateway, a disassociation of a
  policy the target does not use, and another project's port, which stayed
  unchanged. Neutron rejected an invalid DSCP mark. Association and
  disassociation were confirmed by read-back on a network without ports, an
  unattached floating IP by address, and a router gateway whose fixed IPs and
  SNAT stayed unchanged. The two failed checks were in the script, not the
  tools: it looked for a `tap` OVS port, but with the hybrid firewall the port
  is `qvo`. A repeated run on the running VM port (`qvo`) passed: a 10 Mbps
  egress and ingress policy set `ingress_policing_rate` 10000 and
  `ingress_policing_burst` 8000, and a linux-htb QoS whose queue had
  `max-rate` 10000000 and `burst` 8000000; after disassociation both were
  removed. Both QoS tools (2 unique tools) passed. **Live unverified:**
  measured throughput, enforcement on the ports of an associated network and
  in the router namespace for floating IP and gateway policies, policies
  shared by other projects (none existed, so `shared_from_other_projects` was
  empty), creating a policy with `shared=true`, and Neutron's refusal to
  unshare a policy in use. All created resources (two runs: policies, a
  network, two routers and a floating IP) were deleted and confirmed absent,
  and the VM port was left without a QoS policy. This partial check does not
  update the 105-tool summary above.
- **Targeted Glance property check (2026-11-22 UTC; partial):** Kolla-Ansible
  all-in-one OpenStack 2025.1 (Glance 30.2.1), image properties read back from
  the raw Glance API. Before the fix, through the MCP server connected to the
  Claude Code session (its source revision was not recorded; its create
  message matched `b4a1a41` and later): `set_image` create stored a property at the top level and
  `set_image_metadata` set added one and kept the others, but `set_image`
  update with a new property removed every other custom property, including
  openstacksdk's `owner_specified.openstack.*`. Cause: update passed the listed
  `Image` object to `update_image`, so the SDK's JSON patch removed each
  property not named in the request. After the fix (uncommitted working tree
  based on `4916f16`; update passes the image ID), the working-tree service
  functions were called directly with the server's account: create, update and
  metadata set each added their property and kept all earlier ones, and delete
  removed the owned image. All three test images were deleted and returned
  404. The refusal of other projects' images was not part of this check. This
  partial check covers `set_image` and `set_image_metadata` (2 unique tools)
  and does not update the 105-tool summary above.
- **Local unit tests after the `set_image` update property fix (2026-11-22;
  same uncommitted working tree):** 736/736 (100%) with fastmcp 4.1.6 and the
  locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped
  tests. The image test fixture now builds the resource as openstacksdk's
  `Proxy._get_resource` does and records the JSON patch. Two new cases check
  that `set_image` update and `set_image_metadata` set send only an `add` for
  the new property; the `set_image` case failed before the fix with an extra
  `remove` of the existing property.
- **Targeted Octavia VIP QoS check (2026-11-22 UTC; partial; uncommitted
  working tree based on `0009b39`, before the `unset` warning was added):**
  Kolla-Ansible all-in-one OpenStack 2025.1 (Octavia 16.1.1, amphora provider
  in SINGLE topology, ML2/OVS), TCG only. The working-tree server was called
  through FastMCP's in-memory client as the project administrator with
  `ALLOW_MODIFY_OPERATIONS=true`; the amphora VRRP ports were read from Neutron
  directly. A scripted run made 17 checks, 16 passed. `set_load_balancer`
  `create` with `vip_qos_policy` naming a DSCP policy was accepted and reached
  ACTIVE after 586 s; the load balancer and the VRRP port read back that
  policy, and `get_load_balancer_details` reported it. `set` to a bandwidth
  policy reached ACTIVE and both read back the new policy. An unknown policy
  and `unset` of a policy that was not attached were refused. `unset` of the
  attached policy reached ACTIVE and cleared the load balancer's
  `vip_qos_policy_id`, but the VRRP port kept the bandwidth policy (the failed
  check). Octavia's update flow runs `ApplyQos` before
  `UpdateLoadbalancerInDB`, and `ApplyQos` falls back to the stored policy
  when the request clears it; `unset` now returns a `warning` about this, which
  is unit-tested only. `admin_state_up=false` was set, and a later
  description-only `set` kept it false. Cascade delete removed the load
  balancer, confirmed absent. **Live unverified:** DSCP marking and rates on
  traffic, policies shared by other projects, other providers and the
  ACTIVE_STANDBY topology. This partial check covers `set_load_balancer` and
  `get_load_balancer_details` (2 unique tools) and does not update the
  105-tool summary above.
- **Local unit tests after the Octavia VIP QoS change (2026-11-22; same
  uncommitted working tree, with the `unset` warning):** 742/742 (100%) with
  fastmcp 4.1.6 and the locked openstacksdk 4.22.0, run as
  `uv run pytest -q`; no failures or skipped tests. Six new cases cover
  `create` resolving a policy name to `vip_qos_policy_id`, `set` with a policy
  shared by another project, refusal of an unknown policy, `unset` refusing a
  policy that is not attached and then sending `vip_qos_policy_id=None` with a
  `warning`, `get_load_balancer_details` reporting `vip_qos_policy_id`, and the
  tool omitting `admin_state_up` from a description-only `set`.
- **Local unit tests after the Octavia partial-update fix (2026-11-22; same
  uncommitted working tree):** 749/749 (100%) with fastmcp 4.1.6 and the
  locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or
  skipped tests. Seven new cases check that a name-only `set` sends only the
  name for pools, members and health monitors, that an empty `set` is refused,
  that member `weight=0` is sent, that `create` keeps the previous defaults,
  and that the listener, pool, member and health monitor tools pass omitted
  values as unset. One existing mTLS pool test expected `admin_state_up: true`
  in the PUT body, which was the defect, and now expects only
  `tls_container_ref`.
- **Targeted Octavia partial-update check (2026-11-22 UTC; partial; same
  uncommitted working tree):** Kolla-Ansible all-in-one OpenStack 2025.1
  (Octavia 16.1.1, amphora provider), TCG only. The working-tree server was
  called through FastMCP's in-memory client as the project administrator with
  `ALLOW_MODIFY_OPERATIONS=true`, and values were read back from Octavia. A
  test load balancer got a disabled HTTP listener, a disabled
  `LEAST_CONNECTIONS` pool, a disabled backup member with weight 10 and a
  disabled HTTP health monitor (delay 30, timeout 7, retries 4/5,
  `HEAD /health`, `200-204`). A name-only `set` on each of the four was
  accepted, and every other value was read back unchanged; member `weight=0`
  was applied and an empty pool `set` was refused. All 12 checks passed, and
  the cascade-deleted load balancer was confirmed absent. Two earlier attempts
  on the same day stopped after the `set` calls were accepted, when reads from
  the workspace to the Octavia API ended with `RemoteDisconnected` while the
  lab host was loaded; their read-back was not completed and is not counted.
  The passing run retried such reads (none was needed). This partial check
  covers `set_load_balancer_listener`, `set_load_balancer_pool`,
  `set_load_balancer_pool_member` and `set_load_balancer_health_monitor`
  (4 unique tools) and does not update the 105-tool summary above.
- **Local unit tests after `set_volume` snapshot source and image upload
  (2026-11-22; uncommitted working tree based on `9931271`):** 759/759 (100%) with fastmcp
  4.1.6 and the locked openstacksdk 4.22.0, run as `uv run pytest -q`; no
  failures or skipped tests. Ten new cases cover create from a snapshot by
  name (size omitted unless larger) and refusal of another project's
  snapshot; `upload_to_image` passing only the given options, reporting the
  image and volume status read after the request, reporting a failed status
  read as null with the error, refusing a missing `image_name`, an in-use
  volume without `force`, a volume in error and another project's volume, and
  allowing an in-use volume with `force`; and the tool passing the options,
  refusing several volumes, and marking the result asynchronous. The result
  handler now also marks `set_volume` `snapshot` results asynchronous.
- **Targeted `set_volume` snapshot-to-image check (2026-11-22 UTC; partial;
  same uncommitted working tree based on `9931271`):** Kolla-Ansible all-in-one OpenStack 2025.1,
  Cinder LVM, TCG only. The working-tree server was called through FastMCP's
  in-memory client as the project administrator with
  `ALLOW_MODIFY_OPERATIONS=true`. The source was an existing 20 GB Cinder
  snapshot (type `__DEFAULT__`) behind a 0-byte boot-from-volume server
  snapshot image, read only. An unknown `source_snapshot` was refused; create
  from the snapshot reached available in 15 s with the snapshot's size and ID;
  `upload_to_image` with `disk_format=qcow2` was accepted with the image
  `queued` and the volume `uploading`, and was marked asynchronous; the image
  reached `active` in 90 s with 849,084,416 bytes (qcow2/bare), and the volume
  returned to available. A `vt-qos-test-fe-pergb-min` volume created from the
  image by a direct SDK call (not a tool path) was available and bootable.
  All 9 checks passed; both test volumes and the test image were deleted and
  confirmed absent. **Live unverified:** `visibility`, `protected`,
  `container_format`, `force` on an in-use volume, booting a server from the
  image, and a `volume_type` that differs from the snapshot's. An earlier
  attempt stopped before creating anything because its source snapshot had
  been deleted. This partial check covers `set_volume` (1 unique tool) and
  does not update the 105-tool summary above.
- **Local unit tests after the read-field fixes (2026-11-23; uncommitted
  working tree based on `afde6f7`):** 774/774 (100%) with fastmcp 4.1.6 and the
  locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped
  tests. Read tools now report values that write tools set but reads omitted.
  Fifteen new cases check `qos_policy_id` and `qos_network_policy_id` on ports,
  `qos_policy_id` on networks and floating IPs, `vip_qos_policy_id`,
  `flavor_id` and `availability_zone` on load balancers, a listener's
  `connection_limit`, `description` on ports, networks, subnets, security group
  rules, instances and users, router `routes`, and a failed router interface
  lookup reported as `null` with `interfaces_error` instead of an empty list.
  All fifteen failed against the `afde6f7` source and pass now. Two existing
  test names changed when their port and network cases gained `description`.
  These fields are **Live unverified**; no live check was run for this change.
- **Local unit tests after scoping `set_network_ports` reads (2026-11-23;
  same uncommitted working tree):** 777/777 (100%) with fastmcp 4.1.6 and the
  locked openstacksdk 4.22.0, run as `uv run pytest -q`; no failures or skipped
  tests. `list` and `show` now ask Neutron for the current project's ports
  only; `list` with `all_projects=true` lists every port the credential sees
  and requires `ALLOW_CROSS_PROJECT_READ=true`. Three new cases check the
  disabled switch, an all-projects list that labels another project's Octavia
  VRRP port and returns `scope`, and `show` refusing `all_projects`; the port
  read case now also checks `project_id` and the project filter. These cases
  fail against the `afde6f7` source. The VRRP port owner was established from
  the lab's Octavia 16.1.1 source (`_plug_amphora_vip` sends no `project_id`)
  and `octavia.conf` (`[service_auth]` project `service`, no `[neutron]` auth),
  read only; the lab had no load balancer, so no live port was read.
  **Live unverified.**
- **Local unit tests after locking openstacksdk 4.24.0 (2026-11-23;
  uncommitted working tree based on `9d32402`):** 777/777 (100%) with fastmcp
  4.1.6 and the locked openstacksdk 4.24.0, run as `uv run pytest -q`; no
  failures or skipped tests. Dependabot PR #91 raised the `pyproject.toml`
  bound to `<=4.24.0` without updating `uv.lock`, so `uv sync --locked`
  failed in CI; `uv lock --upgrade-package openstacksdk` changed only
  openstacksdk (4.22.0 to 4.24.0). Live checks recorded above used 4.22.0 or
  earlier; no live check has run with 4.24.0.
- **Targeted check of Live unverified paths (2026-11-23 UTC; partial; source
  `20318dc`):** Kolla-Ansible all-in-one OpenStack 2025.1 (Octavia 16.1.1,
  amphora provider in SINGLE topology, Barbican with one secret store, ML2/OVS),
  TCG only. The tools were called from Claude Code through the running Docker
  Compose `mcp-server` container, whose `src/` is the mounted working tree
  (container packages fastmcp 4.1.6, openstacksdk 4.24.0), as the
  project administrator in single-account mode with
  `ALLOW_MODIFY_OPERATIONS=true` and `ALLOW_CROSS_PROJECT_READ=true`. For this
  run the operator enabled Neutron's `port_forwarding` service plugin and L3
  agent extension; a second project held a public image, a shared QoS policy,
  a network and a floating IP; Octavia flavor and availability zone profiles
  and PEM CA and client certificate secrets were created through the APIs,
  because no tool creates them. Results were read back with the tools and from
  the Neutron, Cinder, Heat, Octavia and Barbican APIs, and Octavia states were
  polled every 5 s for up to 10 min. HTTP requests were sent to the load
  balancer VIP from the router namespace. 58 unique tools were called: 57
  passed at least one live path, and `get_secret_stores` reached only its
  documented error because the lab has one secret store. Load balancer
  creation took about 6 min, and an amphora failover 470 s and a load balancer
  failover 390 s; HTTP traffic and an L7 redirect worked after each. Defects
  found, fixed in the next two records: port forwarding `delete`, `show` and
  `set` took no floating IP address, and every action accepted another
  project's floating IP; `set_volume_qos` and `get_volume_types` missed private
  volume types; `nested_depth` was dropped for Heat resources; capacity that
  Nova omits was `null` without a reason in `get_resource_monitoring`; listener
  `show` lacked `connection_limit`; Octavia timestamps were the string "None",
  port forwarding and user timestamps were "unknown" or "N/A"; amphora
  `configure` reported "updated" for an accepted asynchronous request; the
  `get_user_list` description claimed every user of the domain; the mapping
  listed `openstack endpoint list` under `get_service_status`, which reads no
  endpoints. **Live unverified:** forwarded traffic (the lab host cannot reach
  the external network), the router `interfaces_error` path, `crl_container_ref`,
  a member that requires mTLS, amphora VRRP ports in the all-projects port
  list, a successful `get_secret_stores` listing, and server evacuation, which
  needs a second compute host. All test resources were deleted and confirmed
  absent, and a description set on an existing VM was cleared. This partial
  check does not update the 105-tool summary above.
- **Local unit tests after the live-check fixes (2026-11-23; uncommitted working
  tree based on `20318dc`):** 788/788 (100%) with fastmcp 4.2.2 and the locked
  openstacksdk 4.24.0, run as `uv run pytest -q`; no failures or skipped tests
  (777/777 before the change). Eleven new cases check port forwarding `show`,
  `set` and `delete` by floating IP address and the refusal of another
  project's floating IP for all five actions, `get_volume_types` asking Cinder
  for private types, listener `show` reporting `connection_limit`, and
  `get_resource_monitoring` reporting why omitted capacity is `null`. Existing
  cases now check that `set_volume_qos` asks for private types, that Heat
  resources with `nested_depth` read the Heat API and report
  `parent_resource` (the old case expected the dropped parameter), and that
  user email and timestamps are `null`. The new and changed cases fail against
  the `20318dc` source. Octavia timestamps, the amphora `configure` message and
  the `get_user_list`, `get_service_status` and listener parameter
  descriptions changed without new cases.
- **Targeted retest of the live-check fixes (2026-11-23 UTC; partial; same
  uncommitted working tree):** same test cloud, administrator. The working-tree
  server was called through FastMCP's in-memory client (fastmcp 4.2.2,
  openstacksdk 4.24.0) with the repository `.env`; the running container was
  not restarted. 19/19 checks passed: port forwarding create, set, show and
  delete by floating IP address, `show` reporting `null` timestamps, an empty
  list afterwards, and all five actions refusing another project's floating
  IP; `get_volume_types` listing a private type, and `set_volume_qos`
  associating and disassociating it by name; Heat resources with
  `nested_depth=1` returning the nested resource with `parent_resource`, and
  depth 0 only the top level; `get_resource_monitoring` reporting the
  microversion 2.88 reason in `capacity_error`; and `get_user_list` returning a
  description with `null` email and timestamps. Listener `show`
  `connection_limit`, Octavia timestamps and the amphora `configure` message
  were not retested live, because they need a load balancer. All test
  resources were deleted. This partial check covers 6 unique tools and does not
  update the 105-tool summary above.
- **Local unit tests after the service status and placeholder fixes
  (2026-11-23; uncommitted working tree based on `91f2df1`):** 793/793 (100%)
  with fastmcp 4.2.2 and the locked openstacksdk 4.24.0, run as
  `uv run pytest -q`; no failures or skipped tests (788/788 before). Five new
  cases check that `get_service_status` marks API probe rows, reads Heat engine
  records, probes optional services only when the catalog lists them, and
  counts probes apart from service records in the summary, and that
  `get_heat_stacks` omits `timeout_mins`, keeps unset values `null`, and raises
  instead of returning a placeholder stack. The case that expected fixed rows
  after a connection failure now expects the error. The new cases fail against
  the `91f2df1` source.
- **Second targeted check of Live unverified paths (2026-11-23 UTC; partial;
  same uncommitted working tree):** same test cloud, called through FastMCP's
  in-memory client (fastmcp 4.2.2, openstacksdk 4.24.0) as the project
  administrator unless noted. 23 unique tools were called, and all passed the
  paths named here. `get_service_status` returned Nova, Cinder and Heat engine
  records, Neutron agents and six API probes; with the Glance API container
  stopped, its probe reported the error. Port forwarding traffic was sent from a
  network namespace attached to the external bridge to the floating IP and
  reached a new instance on the private network only (the earlier test
  instances also have an external port, which made replies bypass the router):
  HTTP 200 after `create`, HTTPS 200 after `set` to internal port 443, and no
  answer after `delete`. A proxy in front of Neutron that answered only the
  port listing with 503 made `get_routers` return `null` interfaces with
  `interfaces_error`. With Barbican's `enable_multiple_secret_stores` turned on
  through a Kolla override and reconfigure, `get_secret_stores` listed the
  store; the override was then removed and Barbican reconfigured again. An
  `rsa` container was created with `set_secret_container`. As a `reader` user,
  `get_service_status` returned 403 rows for Nova, Cinder and Heat engines, a
  403 Barbican probe and no Neutron agents (an empty list, not an error),
  `get_resource_monitoring` returned capacity `null` with the 403 reason and a
  failed identity section, and `get_user_list` failed explicitly. On a load
  balancer in front of an instance serving HTTP, HTTPS and HTTPS with required
  client certificates from a test CA, 20 scripted checks ran and 19 passed: re-encryption with the
  trusted CA returned 200, another CA 503, a CRL revoking the member
  certificate 503 and an empty CRL 200; the mTLS member returned 200 with the
  client certificate's CN after `tls_container_ref` was set; HTTPS passthrough
  served the member's certificate and a `TLS-HELLO` monitor marked the member
  `ONLINE`; `TERMINATED_HTTPS` served the default certificate without SNI and
  the `sni_container_refs` certificate with SNI, and listener `set` replaced
  the default certificate; listener `show` reported `connection_limit`, a new
  load balancer reported `updated_at` as `null`, and amphora `configure`
  reported "accepted". The failed check expected 503 for the mTLS member
  without a client certificate; HAProxy returned 502 for that rejected
  handshake, so the request was refused as intended and the check's expectation
  was wrong. `set_load_balancer` `set` to a QoS policy shared by another
  project reached ACTIVE, and the amphora VRRP port, listed under the `service`
  project by `set_network_ports` with `all_projects=true`, read it back.
  **Not achieved:** server evacuation. A second `nova-compute` with the fake
  driver, started next to the lab's one with a copy of its configuration, never
  registered because its RPC calls to the conductor timed out; it was removed,
  and no service record was left. All test resources, the namespace, the test
  certificates and the configuration copies were deleted, and Barbican returned
  to its original configuration. This partial check does not update the
  105-tool summary above.
- **Local unit tests after the in-use snapshot and force upload fixes
  (2026-11-23; uncommitted working tree based on `23938e1`):** 798/798 (100%)
  with fastmcp 4.2.2 and the locked openstacksdk 4.24.0, run as
  `uv run pytest -q`; no failures or skipped tests (793/793 before). A
  Heat autoscaling request run through an MCP client showed in Cinder's log that an
  `upload_to_image` with `force=true` and a `set_snapshot` create on an in-use
  root volume were refused (HTTP 400) before the model fell back to a server
  snapshot. Cause: Cinder accepts a forced upload only with
  `enable_force_upload=True` (default False, not set in the lab), and
  `set_snapshot` offered no `force`. Five new cases check that the forced-upload
  refusal is explained with the alternative, that other upload errors are not
  rewritten, that `set_snapshot` passes `force` only for create, and that the
  service sends it to Cinder. Three of them fail against the `23938e1` source;
  the other two cover behavior that was already correct.
- **Targeted check of the in-use snapshot and force upload fixes (2026-11-23
  UTC; partial; same uncommitted working tree):** same test cloud, through
  FastMCP's in-memory client as the project administrator, on the in-use root
  volume of a running server. `set_volume` `upload_to_image` with `force=true`
  returned the `enable_force_upload` explanation and the alternative, and no
  image was created; `set_snapshot` create without `force` returned Cinder's
  400; with `force=true` the snapshot reached available (20 GB) and was deleted
  with `set_snapshot`. This partial check covers `set_volume` and
  `set_snapshot` (2 unique tools) and does not update the 105-tool summary
  above.
- **Local unit tests after separating reads from `set_*` tools (2026-11-24;
  uncommitted working tree based on `bc23582`):** 886/886 (100%) with fastmcp
  4.2.2 and the locked openstacksdk 4.24.0, run as `uv run pytest -q`; no
  failures or skipped tests (798/798 before). Every read action that 34
  `set_*` tools accepted (52 tool/action pairs, such as `list`, `show`,
  `stats`, `status` and `associations`) is now refused with
  `READ_ACTION_USE_GET_TOOL` before any OpenStack request, and the read is
  served by a `get_*` tool that stays registered without modification tools.
  Ten tools are new (`get_network_ports`, `get_subnets`, `get_network_agents`,
  `get_floating_ip_port_forwardings`, `get_alarms`, `get_server_migrations`,
  `get_roles`, `get_services`, `get_compute_agents`,
  `get_load_balancer_status`); `get_domains`, `get_identity_groups`,
  `get_volume_backups`, `get_volume_groups`, `get_keypair_list`,
  `get_floating_ips`, `get_image_detail_list` and `get_load_balancer_pools`
  gained a name or ID parameter for one item. `set_services` and
  `set_compute_agents` became `get_services` and `get_compute_agents`, and
  `set_metrics` and `set_service_logs`, which returned neither metrics nor logs,
  were removed. Registered tools: 72 read and 56 `set_*` (128) with
  `ALLOW_MODIFY_OPERATIONS=true`, 72 without (previously 62 and 60, 122). 90
  new cases cover every refused pair, the routing of each new parameter, the
  new error paths and the project scoping below; existing tests that called
  the moved reads now call the `get_*` tools. Most new tools call the same service functions as before, but
  some behavior changed: a single floating IP is found only among the current
  project's floating IPs (unless `all_projects=true`), an image `show` uses the
  visibility-filtered list, another project's details need
  `get_project_details` with `all_projects=true`, and a failed Nova service
  listing in `get_compute_agents` is a failure instead of an empty success.
  Two moved reads ignored the project for an administrator and now follow the
  project rule of the other read tools: `get_subnets` keeps the current
  project's subnets and those of shared and external networks, and
  `get_server_migrations` without `instance_name` keeps the current project's
  migrations; both list every project only with `all_projects=true` and
  `ALLOW_CROSS_PROJECT_READ=true`.
  No live check was run after this change; the moved paths are **Live
  unverified** in the README mapping until the next full live run.
  `scripts/live_tool_check.py` was updated to call the `get_*` tools.
- **Full live check after separating reads from `set_*` tools (2026-11-24 UTC;
  full; same uncommitted working tree):** Kolla-Ansible all-in-one OpenStack
  2025.1 (TCG, one compute host), administrator account in the `admin`
  project. The server was the restarted Docker Compose `mcp-server` (Streamable
  HTTP, `./src` mounted from the working tree) with
  `ALLOW_MODIFY_OPERATIONS=true` and `ALLOW_CROSS_PROJECT_READ=false`; the
  scripts used openstacksdk 4.24.0 to poll final states (900 s per state).
  - `scripts/live_tool_check.py` over HTTP: 128 tools registered, 119 called;
    254/260 calls and 63/63 final-state checks passed. The 6 failed calls are
    outside the changed paths: `get_secret_stores` (the lab had one secret
    store, so Barbican answered with the documented 404),
    `get_gnocchi_aggregates` for project-wide `cpu` (the project's metrics use
    two archive policies, 5 min and 1 min, and Gnocchi answered "No granularity
    match"), `set_users` create and delete (the password variable existed only
    in the script's process, not in the server), `set_project` update (the
    script sent the unimplemented `tags`), and `set_load_balancer_quota` reset
    of an unknown project ID (Octavia accepts any project ID; the script
    expected an error).
  - A second script through the same server covered the success paths the
    harness does not reach: 141/141 calls and 79/79 final-state checks. It
    checked that all 52 read actions of the 34 `set_*` tools are refused with
    `READ_ACTION_USE_GET_TOOL` and name an existing `get_*` tool; network agent
    disable and enable; port forwarding create, list, show, set and delete;
    an Aodh alarm created, listed, shown by name and ID, and deleted; volume
    attach and detach; backup create, show and delete; a generic group created
    with a test group type, shown and deleted; a self-signed Barbican TLS
    secret with ACL changes, a container and a key order (ACTIVE); and an
    Octavia load balancer (ACTIVE) with an Octavia flavor and availability zone
    (their profiles created with openstacksdk), listener, pool, member, health
    monitor, L7 policy and rule, `get_load_balancer_status`, single-pool
    `get_load_balancer_pools`, amphora `configure`, and quota set and reset,
    all deleted afterwards.
  - Project scoping through an in-process client from the same working tree:
    39/39 calls and 6/6 checks. With the switch off, `get_subnets` left out the
    `service` project's `lb-mgmt-subnet` and refused it by name, ports stayed in
    the project, and 16 `all_projects=true` reads returned the explicit
    disabled-switch error; with the switch on, the same 16 reads succeeded and
    `get_subnets` listed `lb-mgmt-subnet` under `service` without
    `scope.warning`.
  - Remaining success paths: a server kept after a confirmed resize appeared,
    with `project_id`, in `get_server_migrations` without `instance_name`
    (Docker server) and, with `project_name`, with `all_projects=true`
    (in-process); `set_users` created and deleted a user in process with the
    password variable set; `get_secret_stores` listed the store while
    Barbican's `enable_multiple_secret_stores` was turned on for the check and
    then restored; `get_gnocchi_aggregates` succeeded when `filters` narrowed
    the resources to one archive policy (`{"id": ...}` or
    `{"ended_at": null}`). One extra call failed because the filter was given
    in Gnocchi query syntax instead of the tool's equality format; Gnocchi
    answered 500.
  - Unique tools: 128/128 called; 126 passed at least one success path,
    `set_server_dump` returned its documented unsupported result, and
    `set_server_migration` reached only error paths (live migration and
    evacuation need a second compute host). `get_server_migrations` with
    `migration_id` stays **Live unverified** for the same reason. Load balancer
    and listener counters were returned without traffic, and failover was not
    repeated. All test resources were deleted and confirmed absent; the
    metadata agent was enabled again and the Barbican configuration restored.
    This full run covers every tool registered at this revision; the
    2026-11-04 snapshot above remains the record for its own revision.
- **Local unit tests after the Hibiscus live-check fixes (2026-11-29;
  uncommitted working tree based on `318e7af`):** 896/896 (100%) with fastmcp
  4.2.2 and the locked openstacksdk 4.24.0, run as `uv run pytest -q`; no
  failures or skipped tests (886/886 before). Ten new cases cover the defects
  found by the live check below: `set_server_migration` and
  `get_server_migrations` pass the migration ID, then the server, to
  openstacksdk for show, abort and force_complete (they were swapped), and an
  unknown migration ID is an error for each; `set_floating_ip_port_forwarding`
  `set` sends `external_port`; and deleting an unknown port forwarding rule,
  keypair or L7 rule is an error instead of a reported success (openstacksdk
  deletes ignore a 404 unless `ignore_missing=False`). The new tests failed on
  the code before the fixes.
- **Full live check on OpenStack 2026.2 (2026-11-29 UTC; full; same uncommitted
  working tree):** Kolla-Ansible 23.0.0 all-in-one OpenStack 2026.2 (Hibiscus,
  Ubuntu 24.04, KVM, one compute host; compute microversion up to 2.104, block
  storage 3.71, Octavia amphora provider with SINGLE topology), administrator
  account in the `admin` project. The lab had just been upgraded from 2025.1.
  The scripts ran the MCP server in process through the FastMCP client from the
  working tree with `ALLOW_MODIFY_OPERATIONS=true`; `ALLOW_CROSS_PROJECT_READ`
  was false except in the sections that turn it on. openstacksdk 4.24.0
  polled final states (900 s per state; 1,200 s for load balancer creation).
  The external network shared the workstation's LAN, so traffic checks used
  plain HTTP and HTTPS requests to floating IPs. The Streamable HTTP and
  Docker paths were not repeated in this run.
  - `scripts/live_tool_check.py`, run before the fixes: 128 tools registered,
    119 called; 257/260 calls and 63/63 final-state checks passed. The 3 failed
    calls were not tool defects: `get_secret_stores` (one secret store, so
    Barbican answered with the documented 404), `set_project` update (the
    script sent the unimplemented `tags`) and `set_load_balancer_quota` reset of
    an unknown project ID (Octavia accepts any project ID; the script expected
    an error).
  - A second script for the success paths the harness does not reach, first
    run before the fixes: 234/236 calls and 134/142 final-state checks. It
    checked that the 52 read actions of the 34 `set_*` tools are refused with
    `READ_ACTION_USE_GET_TOOL`; network agent disable and enable; Neutron QoS
    on networks, ports, floating IPs and routers; volume attach and detach,
    full and incremental backups, restore, snapshots, image upload and boot from
    volume; generic volume groups; Barbican secrets, containers, orders and
    ACLs; Heat nested stacks and updates; and cross-project reads with the
    switch off and on. Two failures were tool defects (a port forwarding `set`
    that kept the old external port, and a migration abort of an unknown ID
    reported as accepted); the others came from the script (a 300 s alarm
    granularity on a metric with only 60 s archives, a volume QoS association
    read, a migration expectation, and `get_heat_stacks` with
    `all_projects=true`, which the lab's Heat policy allows for
    administrators) and from the lab (the upgraded Octavia CA key no longer
    matched its passphrase, so amphorae could not get certificates and a load
    balancer stayed `PENDING_CREATE`; the Octavia certificates were regenerated
    and Octavia reconfigured).
  - Targeted reruns after the fixes: 139/146 calls and 91/98 checks; 57/58
    calls and 43/43 checks; 85/85 calls and 56/56 checks. Passed: port
    forwarding `create` (HTTP through port 8080), `set` to external port 8000
    (HTTP through 8000, none through 8080) and `delete`, with a second
    `delete` returning Neutron's 404; an Aodh `cpu` `rate:mean` alarm with
    `granularity=60` evaluated to `ok`; a Cinder QoS spec associated and
    disassociated; a resize listed by `get_server_migrations` with its ID,
    `revert` and `confirm` reaching ACTIVE on the expected flavor, and show,
    abort and force_complete of unknown IDs sending the server, then the
    migration, to Nova and returning its error; keypair import, delete and a
    second delete returning 404; and a full Octavia flow: load balancer,
    Octavia flavor and availability zone, HTTP and `TERMINATED_HTTPS`
    listeners (a self-signed Barbican PKCS12 secret, certificate CN checked),
    pool, members, health monitor, L7 policy and rule, round-robin traffic
    through the VIP floating IP, quota set and reset, amphora failover (56 s)
    and load balancer failover (56 s) with traffic afterwards, amphora
    `configure`, an unknown L7 rule ID deleted with Octavia's 404, and deletion
    of every object. The 7 failed calls and 7 failed checks in the first rerun
    (one is the exception that ended the script's Octavia section) came from
    the script: it ran amphora `configure`, which leaves the load balancer
    ACTIVE while its worker job still runs, right before an amphora failover;
    the job then waited about 16 minutes for the replaced amphora, the load
    balancer failover finished after 17 minutes, past the script's wait, and
    the following deletes were refused with 409. With `configure` moved after
    both failovers the flow passed. The failed call in the second rerun was a
    TLS listener delete in a run that skipped the Barbican section, so the
    listener had not been created.
  - Remaining success paths: `get_secret_stores` listed the store while
    Barbican's `enable_multiple_secret_stores` was turned on for the check and
    then restored; `set_project` updated a description, read back, without
    `tags`.
  - Unique tools: 128/128 called; 127 passed at least one success path and
    `set_server_dump` returned its documented unsupported result.
    `set_server_migration` passed `confirm` and `revert`; `migrate`,
    `evacuate`, `abort` and `force_complete`, and `get_server_migrations` with
    `migration_id`, stay **Live unverified** because they need a second compute
    host or an in-progress live migration. No API change between 2025.1 and
    2026.2 broke a tool in this run. All test resources were deleted and
    confirmed absent; the network agents were enabled again and the Barbican
    configuration restored. This full run covers every tool registered at this
    revision.
- **Local unit tests after adopting ruff (2026-11-30; commits `8790245`,
  `44c18e9` and `ba80ee6`, then an uncommitted working tree based on
  `ba80ee6`):** ruff 0.17.6 joined the `dev` extra with its default rules
  except `BLE001`. Dead code it reported was removed, its safe automatic fixes
  were applied (808 findings in 172 files), and the ten `time.sleep(2)` calls
  that `set_image`, `set_instance`, `set_keypair`, `set_networks`,
  `set_snapshot` and `set_volume` make before reading a resource's status now
  `await anyio.sleep(2)`: the request still waits 2 s, but the event loop
  serves other requests meanwhile (the OpenStack calls in these tools still
  run on the event loop). After each step the registered tools (128 with
  `ALLOW_MODIFY_OPERATIONS=true`, 72 without) and their input schemas were
  compared with the previous commit and were unchanged. With the CI command
  `uv run --locked --extra dev python -m pytest -q tests`: 895/895 after each
  of the first three steps and 897/897 (100%) after the sleep change, no
  failures or skipped tests; `test_project_isolation.py` outside `tests/`
  passed 1/1 each time. The two new cases failed against `ba80ee6`. ruff
  reports 59 remaining findings that need a decision per case. No live check
  was run after these changes.
- **Local unit tests after allowing null in optional tool parameters
  (2026-11-30; uncommitted working tree based on `fbb5355`):** 908/908 (100%)
  with `uv run --locked --extra dev python -m pytest -q tests`, no failures or
  skipped tests (897/897 before); `test_project_isolation.py` 1/1. Seventeen
  parameters of `set_quota` (12), `set_project` (`enable`, `disable`),
  `set_server_properties` (`metadata`, `properties`) and `set_server_backup`
  (`metadata`) now have the type `X | None` with a `null` default, so an
  explicit `null` is accepted like an omitted value; before, FastMCP's input
  validation rejected it. The two `metadata` and the `properties` defaults are
  no longer a shared `{}` or `[]`. A schema comparison showed changes only in
  these parameters; the 72 read-only tool schemas are unchanged. Nine of the
  eleven new cases failed against `fbb5355`; the two that pass there call the
  tools without these parameters. ruff reports no findings.
- **Targeted check of the null-accepting parameters (2026-11-30 UTC; partial;
  same working tree):** Kolla-Ansible 23.0.0 all-in-one OpenStack 2026.2,
  administrator account, calls through FastMCP's in-memory client (JSON
  arguments and the same input validation as a remote client), each read back
  with openstacksdk; run twice, 25/25 checks each time. On a test project,
  `set_quota` with `cores=3` and other fields `null` changed only `cores` and
  sent no Cinder or Neutron request; omitted fields stayed unchanged; Nova,
  Cinder and Neutron limits changed in one call with `null` fields mixed in; a
  call with only `null` fields was refused without changes; `cores="many"` was
  still rejected; `delete` restored the defaults. `set_project` updated the
  description with `enable` and `disable` `null`, disabled and re-enabled the
  project, and `enable=null` left a disabled project disabled; a non-boolean
  `enable` was rejected. On a temporary CirrOS server, `set_server_properties`
  set and unset metadata and set the description with the other parameter
  `null` or omitted, and refused a call with nothing to change;
  `set_server_backup` with `metadata` `null` and omitted each produced an
  active backup image, both kept with `rotation=2`. All test resources were
  deleted.
- **Full live rerun after the ruff changes (2026-11-30 UTC; full; same working
  tree, which includes commits `8790245` to `fbb5355`):** same lab and
  in-process client, `ALLOW_MODIFY_OPERATIONS=true`, openstacksdk 4.24.0,
  900 s per state. `scripts/live_tool_check.py`: 128 tools registered, 119
  called, 257/260 calls and 63/63 final-state checks; the 3 failed calls are
  the same script-side cases as in the 2026-11-29 run (`get_secret_stores`
  with one secret store, `set_project` with the unimplemented `tags`, and
  `set_load_balancer_quota` reset of an unknown project ID). The supplementary
  script for success paths (all sections, including Octavia with TLS, failover
  and traffic, Cinder backups and restore, Neutron QoS, port forwarding,
  Aodh, Heat and cross-project reads) passed 292/292 calls and 192/192 checks.
  Unique tools: 128/128 called; 125 passed a success path in these two runs,
  `set_project` update passed in the targeted check above, `get_secret_stores`
  needs Barbican multiple secret stores (it passed on 2026-11-29 with them
  enabled), and `set_server_dump` returned its documented unsupported result.
  All test resources were deleted and confirmed absent.
- **Local unit tests after adding the Aodh alarm action check to
  `set_heat_stack` (2026-11-30; uncommitted working tree based on `e3d0001`):**
  1050/1050 (100%) with `uv run --locked --extra dev python -m pytest -q tests`,
  no failures or skipped tests; `test_project_isolation.py` 1/1. validate,
  create and update now reject a template or `files` entry whose `OS::Aodh::*`
  `alarm_actions`, `ok_actions` or `insufficient_data_actions` use a scaling
  policy's `signal_url`, or a literal Heat signal URL, without the `trust+`
  prefix, before any request is sent; `alarm_url` and heat-api-cfn URLs are
  accepted with a `warnings` entry. The 46 new cases cover the rejected forms
  for each action key and action, the check of a nested template in `files`
  for update with `existing=true`, accepted forms (`trust+` via `str_replace`,
  `list_join` or a literal, other notifiers, `get_param`), the warning, and
  `signal_url` in outputs. The new cases were not run against `e3d0001`. The
  `trust+` template in `docs/heat-autoscaling-tutorial.md` passes the check
  with no errors or warnings. ruff reports no findings in the changed files.
  The rejection path was not exercised against a live cloud (⚠️ Live
  unverified).
- **Local unit tests after paging every list tool (2026-12-04; uncommitted
  working tree based on `fb45885`):** 1225/1225 (100%) with
  `uv run --locked --extra dev python -m pytest -q tests`, no failures or skipped
  tests (1050/1050 before); `test_project_isolation.py` 1/1. All 72 read tools
  are classified: 54 return one page with `limit`/`offset`, capped by
  `LIST_MAX_LIMIT`, and report `count`, `total_count`, `limit`, `offset`,
  `has_next` and `next_offset`; 2 (`get_compute_agents`,
  `get_availability_zones`) report them per list under `pagination`;
  `get_gnocchi_resources` keeps marker paging with the same cap; 15 do not return
  a list of resources. `include_all` was removed from `get_instance_details` and
  `get_load_balancer_list`. Per-item lookups removed: instance images are read
  for the page only and once per image, router interface ports, network subnets
  and floating IP pool subnets and floating IPs are listed once, and load
  balancer pool members are read for the page's pools only. The 172 cases of
  the new `tests/test_large_listings.py` check, against a simulated cloud with
  1,200 resources per listing, the page size and fields, an `offset` walk that
  returns every item once, and, for the 48 SDK-backed list tools, API calls per
  method that do not grow from 30 to 1,200 resources. Eight existing test files
  were updated for the new fields and call shapes. ruff reports no findings in
  the changed files. Paging was not exercised against a live cloud (⚠️ Live
  unverified).
- **Local unit tests after paging list tools at the OpenStack APIs (2026-12-04;
  uncommitted working tree based on `9d39270`):** 1433/1433 (100%) with
  `uv run --locked --extra dev python -m pytest -q tests`, no failures or skipped
  tests (1225/1225 before); `test_project_isolation.py` 1/1. List tools take
  `limit`, `marker` and `include_total_count` and report `count`, `limit`,
  `has_next` and `next_marker`, and `total_count` only on request; `offset` is
  removed. 42 tools ask the API for one page (`limit + 1` items after the
  marker): 37 through their openstacksdk list call and 5 through Aodh, Barbican
  and Gnocchi paging; 15 page a full listing in memory. When the server ignores
  the marker (the answer starts with the collection's first item, which the
  marker carries, or holds the marked item) or the paged request raises an SDK
  error, that call lists everything without paging parameters and pages in
  memory; an error unrelated to paging fails that listing too and is
  reported. `total_count` applies the tool's own filter. The 380 cases of
  `tests/test_large_listings.py` check, against a simulated cloud with 1,200
  resources per listing, the page size and fields, `total_count` on request, a
  `next_marker` walk that returns every item once against a server that honors
  markers and, for the 37 SDK-paged tools, one that ignores them and one whose
  paged requests fail, that those tools read at most `limit + 1` items of
  their collection per page, that the openstacksdk proxy methods they call
  take query parameters, and that API calls per method do not grow from 30 to
  1,200 resources. Ten existing test files were updated for the new
  parameters and call shapes (`limit=51`, `project_id` filters, `page`,
  Gnocchi `sorts`). ruff reports no findings in `src` and `tests`.
- **Live paging and tool checks (2026-12-04 UTC; full for list tools; same
  working tree):** Kolla 2026.2 lab, in-process client, openstacksdk 4.26.0.
  *Paging:* with `LIST_MAX_LIMIT=1`, each of the 57 list tools was walked from
  `include_total_count=true` through every `next_marker`; temporary resources
  (keypairs, security groups, server groups, a network with subnets, a
  router, floating IPs, a volume with snapshots, a Heat stack, a shared image
  with two member projects, and a load balancer with two listeners, a pool
  with two members and an L7 policy with two rules) gave the lists at least
  two items where the lab allowed. 56/57 tools returned exactly `total_count`
  items without repeats, up to 435 pages; `get_secret_stores` needs Barbican
  multiple secret stores. Barbican secrets, containers and orders, Aodh
  alarms and Cinder backups, groups and transfers held no items, so their
  marker path was not exercised. The servers honored the marker for Nova
  servers, Neutron, Cinder volumes and snapshots, Glance images, Keystone
  domains, Gnocchi resources and Octavia listeners, members and L7 rules; Nova
  keypairs and server groups, Keystone roles and services, Octavia providers
  and quotas, and Glance image members fell back to a full listing. A first
  live run found four defects that the unit tests had not: the SDK aborting
  an endless loop when a server ignores `limit` (keypairs, roles, services,
  providers) and Octavia quotas failing with HTTP 500 on a marker were not
  handled; `Proxy.server_migrations()` takes no query parameters;
  `total_count` counted items the tool filters out (images, networks,
  subnets); and Gnocchi's unsorted marker paging repeated resources (127
  entries for 124). All were fixed before the runs reported here. *Tools:*
  `scripts/live_tool_check.py` with `ALLOW_MODIFY_OPERATIONS=true`, 900 s per
  state: 128 tools registered, 119 called, 257/260 calls and 63/63 final-state
  checks; the 3 failed calls are the same script-side cases as on 2026-11-30
  (`get_secret_stores` with one secret store, `set_project` with the
  unimplemented `tags`, and `set_load_balancer_quota` reset of an unknown
  project ID). The supplementary success-path script of 2026-11-30 was not
  rerun. All test resources were deleted and confirmed absent; the two user
  VMs stayed ACTIVE.
- **Local unit tests after adding router gateway actions and refusing
  generated keypairs (2026-12-05; uncommitted working tree based on
  `78fbe0a`):** 1447/1447 (100%) with
  `uv run --locked --extra dev python -m pytest -q tests`, no failures or skipped
  tests (1433/1433 before); `test_project_isolation.py` 1/1. 14 new cases:
  `set_routers` `set_external_gateway` by external network name and by ID,
  `unset_external_gateway`, a gateway change that the read-back does not
  confirm reported as unsuccessful, and eight refusals that leave the router
  untouched (a router that already has a gateway, a missing, internal or
  ambiguous external network, no `external_network`, unsetting a router
  without a gateway, another project's router, and an unknown action);
  `set_keypair` create without `public_key` refused without calling Nova, and
  create with a key returning no private key. `scripts/live_tool_check.py`
  now sets and clears the gateway of its temporary router and imports a
  locally generated public key for its keypair; this version of the script
  was not run. ruff reports no findings in `src`, `tests` and `scripts`. The
  gateway actions and the keypair refusal were not exercised against a live
  cloud (⚠️ Live unverified).
- **Local unit tests after adding router interface actions (2026-12-05;
  uncommitted working tree based on `4727637`):** 1458/1458 (100%) with
  `uv run --locked --extra dev python -m pytest -q tests`, no failures or skipped
  tests (1447/1447 before); `test_project_isolation.py` 1/1. 11 new cases for
  `set_routers`: `add_interface` by subnet name, subnet ID and port ID,
  `remove_interface` by subnet, an interface change that the read-back does
  not confirm reported as unsuccessful, and six refusals that call neither
  router interface API (neither or both of `subnet` and `port`, another
  project's subnet by name and by ID, an unknown subnet, and removing an
  interface the router does not have). One existing refusal case now uses
  another unknown action name, because `add_interface` became an action.
  `scripts/live_tool_check.py` also adds and removes an interface on its
  temporary subnet; this version of the script was not run. ruff reports no
  findings in `src`, `tests` and `scripts`. The interface actions were not
  exercised against a live cloud (⚠️ Live unverified).
- **Claude Code prompt check (2026-12-04 UTC; partial; `bcf88bb`):** Kolla 2026.2 lab, Claude Code calling the MCP
  server, one Korean multi-step prompt run by the user, results taken from the
  client's final report. The prompt was an earlier, cirros-based form of the
  one in [End-to-end prompt check](development.md#end-to-end-prompt-check). Prefixed test resources were created in stages and
  all deleted; the client's final listing found none left and quotas back at
  their starting values. New or changed paths: `set_routers`
  `set_external_gateway` and `unset_external_gateway`, and `add_interface` and
  `remove_interface` by subnet, were confirmed by reading the router back; a
  second gateway, `add_interface` without subnet or port, and `set_keypair`
  create without `public_key` were refused by the tool before OpenStack was
  called, and no keypair was created; importing a public key succeeded. A
  floating IP, a port forwarding rule created with `internal_port_id`, and a
  load balancer with two ONLINE members worked on the subnet attached this
  way. The same run also confirmed instance lifecycle actions, resize and
  shelve, a `force` snapshot and backup of an in-use volume, a volume from the
  snapshot and a backup restore, an image snapshot with metadata, L7 policy
  and rule, Barbican key order and ACL, Gnocchi measures, an Aodh alarm
  reaching `ok`, and a Heat stack with a nested template in `files` that the
  client wrote (network, router, Octavia load balancer, ResourceGroup of
  servers with data volumes), created and scaled from one to two servers with
  `existing=true`. The client's first Heat validate failed with HTTP 400 on
  its own template (a `name` property on `OS::Octavia::HealthMonitor`); after
  the fix it passed. The client deviated from the prompt twice (it sent one
  volume deletion before reading back the previous one, and used a shell for
  waiting and to read event output); neither affected the results. The
  `port` path of the interface actions was not run live. This is not a
  full-toolset summary.
- **Local unit tests after making single-account HTTP stateless (2026-12-06;
  uncommitted working tree based on `982f24d`):** 1459/1459 (100%) with
  `uv run pytest -q`, no failures or skipped tests. No new cases; the existing
  single-account HTTP case (with and without Bearer) now also asserts
  `stateless_http=True`. A local in-process check (`httpx.ASGITransport`, no
  network listener, no OpenStack calls) compared the server's HTTP app before
  and after: with sessions, a 2025-06-18 client got an `Mcp-Session-Id`, 400
  without it and 404 with a stale one; stateless, it got no session ID and 200
  with 72 tools in both cases. A fastmcp client negotiated `2026-07-28` and
  listed 72 tools in both modes.
- **Docker Compose stateless HTTP check (2026-12-05; partial; same working
  tree, run by the user):** locally built images
  `call518/mcp-server-openstack-ops:1.0.7` (fastmcp 4.2.6, mcp 2.3.0) and
  `call518/mcpo-proxy-openstack-ops:1.0.5` (mcpo 0.0.20, mcp 1.30.0), single
  account, results taken from the container logs. The server started as
  `streamable-http` (stateless) and issued no session ID. MCPO negotiated
  `2025-11-25`, connected, and OpenWebUI read its OpenAPI schema. Through
  MCPO, `get_flavors` returned 200; after only `mcp-server` was restarted,
  with MCPO left running and not reconnecting, `get_instance` returned 200
  and the server reached OpenStack. No 404 or `Session terminated` appeared.
  OpenWebUI's direct MCP connection and Claude Code were not checked.
- **Local unit tests after correcting the `get_instance` description (2026-12-06;
  uncommitted working tree based on `89db4c4`):** 1460/1460 (100%) with
  `uv run pytest -q`, no failures or skipped tests (1459/1459 before). One new
  case: `get_instance` has no `all_projects` parameter, so its description no
  longer claims to consolidate the other instance tools, states that it reads
  the current project, and names `get_instance_details`,
  `get_instances_by_status` and `search_instances` for cross-project reads;
  the case failed on the previous description. Description and usage-guide
  change only; tool behavior is unchanged and no live check was run.
- **Local unit tests after the read-only annotations and read-tool description
  rewrite (2026-12-06; uncommitted working tree based on `9b549e6`):**
  1460/1460 (100%) with `uv run pytest -q`, no failures or skipped tests. No
  new cases; the existing registration case, run with
  `ALLOW_MODIFY_OPERATIONS` off and on, now also asserts that all 72 `get_*`
  and `search_*` tools carry `readOnlyHint: true` and that no `set_*` tool
  claims it. Before annotating, every `get_*` tool that calls a shared
  `set_*` service function was checked to pass only fixed read actions
  (`list`, `show`, `associations`, `stats`, `status`), and those branches only
  issue GET or find calls. 29 read-tool descriptions (14 that Glama graded
  C, 12 graded B, and `get_load_balancer_list`, `get_load_balancer_details`
  and `get_load_balancer_status`) were rewritten to say when to use the tool
  and which sibling tool to use otherwise; every tool name they mention is
  registered. Two read-tool descriptions now say that
  the `set_*` tool they mention exists only with
  `ALLOW_MODIFY_OPERATIONS=true`. ruff reports no findings in the changed
  files. Description and annotation change only; tool behavior is unchanged
  and no live check was run. The Glama TDQS score was not re-measured.
- **Local unit tests after adding the Rally report tools (2026-12-07;
  uncommitted working tree based on `133f560`):** 1517/1517 (100%) with
  `uv run pytest -q`, no failures or skipped tests (1460/1460 before). 57 new
  cases in `tests/test_rally_reports.py` cover listing and paging, refusal of
  paths, URLs and hidden or linked files, the size limit, JSON-over-HTML
  selection, HTML parsing, workload keys, error grouping and the
  cloud / task_or_client / unknown heuristic, filters, baseline comparison,
  credential masking, output shortening, and registration only with
  `RALLY_REPORT_DIR` (checked in a subprocess). The existing registration test
  now sets `RALLY_REPORT_DIR` empty, so its 72-tool count is unchanged, and
  the paging classification test lists both tools. ruff reports
  no findings; `mcpb validate` passes the manifest schema and reports only the
  missing `icon.png`, which the build copies in.
- **Targeted check of the Rally report tools (2026-12-07; targeted; same
  working tree):** an in-process MCP client with `RALLY_REPORT_DIR` set to a
  copy of two Rally 5.2.0 task reports from the Kolla lab (JSON and HTML
  each), one HTML-only copy, a symbolic link and a non-Rally JSON file. No
  OpenStack API was called. 74 tools were registered, both Rally tools with
  `readOnlyHint: true`. `get_rally_report_list` listed three reports and skipped
  the link and the non-Rally file; with `limit=2` it returned two reports,
  `has_next` and `total_count` 3, and the next page the third.
  `get_rally_report_analysis` analyzed the JSON (preferred) and HTML forms, filtered failed workloads
  (five) and one service, showed one workload's detail, and compared two runs
  (five newly passed, none newly failed). A path, a URL and the non-Rally file
  returned `INVALID_REPORT_NAME`, `INVALID_REPORT_NAME` and
  `REPORT_FORMAT_UNRECOGNIZED`. Docker Compose mounts, the `.mcpb` directory
  field and external MCP clients were not checked.
- **Local unit tests after giving optional bundle paths an empty default
  (2026-12-07; uncommitted working tree based on `59d3a75`):** 1518/1518
  (100%) with `uv run pytest -q`, no failures or skipped tests (1517/1517
  before). The `.mcpb` fields `os_cacert` and `rally_report_dir` had no
  default. Run through `getMcpConfigForManifest` of `@anthropic-ai/mcpb`
  2.1.2 without a stored value, they passed the unreplaced text
  `${user_config.rally_report_dir}` and `${user_config.os_cacert}` as
  `RALLY_REPORT_DIR` and `OS_CACERT`. With that `RALLY_REPORT_DIR`, an
  in-process MCP client saw both Rally tools registered and
  `get_rally_report_list` returned `RALLY_REPORT_DIR_UNAVAILABLE`; with
  `OS_AUTH_PROTOCOL=https`, the text would be used as a CA path. Both fields
  now default to `""`, and the same function passes empty values; a chosen
  directory is still passed. One new case requires a default for every
  optional field. `mcpb validate` passes the manifest schema. Claude Desktop
  itself was not checked.
- **Claude Desktop check of the Rally report settings (2026-12-07; partial;
  `.mcpb` 5.1.5 built from `aa3e1f9`, run by the user):** with
  **Rally report directory** empty, `get_rally_report_list` and
  `get_rally_report_analysis` were not listed. After a directory of Rally
  reports was chosen and Claude Desktop restarted, both tools were listed and
  returned results. With **Max Rally report size** set to 1000, the analysis
  returned `REPORT_TOO_LARGE` with the 1000-byte limit, so the field reaches
  the server. The field showed 67108864; whether that install was new or an
  update was not recorded. The user also compared 5.1.4, which lacks the
  empty defaults, and reported that its problem with the empty Rally report
  directory is fixed in 5.1.5. Docker Compose mounts were not checked.
- **Claude Code `uvx` registration check (2027-01-02; partial; PyPI release
  5.2.1):** Claude Code 2.1.358 on Linux with a temporary configuration
  directory. The documented `claude mcp add` commands were saved as a stdio
  server with 10 variables (README) and 26 variables (Claude Code guide);
  `OS_PASSWORD` was saved as the text `${OS_PASSWORD}`. With a stand-in
  server that recorded its environment, Claude Code passed the value of the
  exported `OS_PASSWORD`, and the unreplaced text when it was not exported. An
  MCP client, not Claude Code, started the real server with the 26 saved
  variables and a dummy password: it listed 72 tools, none of them `set_*`. No
  OpenStack was reachable, so `get_instance` returned a connection error and
  the path to OpenStack is **Live unverified**. Without `OS_AUTH_PORT` the
  server also connected, but `get_instance` failed with
  `Missing required OpenStack environment variables`. Without `--python 3.12`,
  uv 0.13.10 ran the package on the installed Python 3.15.1, outside its
  `>=3.12,<3.13` requirement; the server still started. The password prompt
  was checked in bash and zsh. The connection of the real server inside a
  Claude Code session and Windows shells were not checked. Documentation only
  changed; the unit tests were not rerun.
- **`uvx` examples with `--python 3.12` (2027-01-02; partial; PyPI release
  5.2.1):** an MCP client started the server with the command, arguments and
  `env` of the Claude Desktop option 2 and Codex option 1 examples; each listed
  72 tools. No OpenStack API was called, and Claude Desktop and Codex
  themselves were not checked. The Bearer token prompt in the Claude Code guide
  was checked in bash and zsh. `scripts/run-mcp-inspector-pypi.sh` now uses the
  same option; only its syntax was checked.
