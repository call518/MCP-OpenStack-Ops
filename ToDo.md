**English** | [Korean](ToDo.ko.md)

# TODO

Last reviewed: 2026-11-15

This file tracks only outstanding work. Completed items are removed.

## [Issue #86](https://github.com/call518/MCP-OpenStack-Ops/issues/86) Cross-project reads

Cross-project reads are implemented for 16 read tools, gated by
`ALLOW_CROSS_PROJECT_READ`, with OpenStack policy deciding access, and setups
A, B and C were checked live. See
[cross-project reads guide](docs/cross-project-guide.md) and the 2026-11-13
and 2026-11-14 records in [validation](docs/validation.md).

- [ ] **Octavia-managed resources (undecided)**

With `all_projects=true`, instance lists also show Octavia amphora VMs in the
service project. Amphorae, and their ports and security groups, are managed by
Octavia, not by operators directly. Whether to show them is not decided yet.

| Item | Detail |
|---|---|
| Listing | Show or exclude amphorae in `all_projects` instance lists; one option is to exclude them by default, report the excluded count, and include them on request |
| Modification | When modification tools support multiple projects, decide whether to refuse amphorae and their ports and security groups |
| Identification | Prefer the Octavia API (amphora `compute_id`, VRRP and VIP ports) over name prefixes or the service project name; check the real values on the test cloud |
| Current state | Read tools show amphorae as `openstack server list --all-projects` does; modification tools reach only the current project, so service-project amphorae are out of reach |

## Application Credential in single-account mode

- [ ] **Accept an Application Credential in single-account mode (on hold, undecided)**

Single-account mode (MCPB, stdio, and HTTP without `--multi-user`) accepts only
`OS_USERNAME` and `OS_PASSWORD`. Application Credentials work only in
multi-user mode, through request headers. Adding
`OS_APPLICATION_CREDENTIAL_ID` and `OS_APPLICATION_CREDENTIAL_SECRET` would
change only the Keystone authentication step; endpoints, caching, and tools
would stay the same. The work is on hold because the risk that a user believes
the wrong account is in use may outweigh the benefit. Nothing is decided.

| Item | Detail |
|---|---|
| Both sets configured | Undecided: fail at startup, prefer the Application Credential with a warning, or select with `OS_AUTH_TYPE`. A local check showed that openstacksdk without `auth_type` picks password authentication and silently ignores the Application Credential |
| Scope variables | The project comes from the credential. `OS_PROJECT_NAME` and the domain variables must not be sent; a local check showed the Application Credential plugin keeps them as scope parameters. Keystone's response to that is live unverified |
| Partial input | Only the ID or only the secret must fail, without falling back to password authentication |
| Project lookup | Skip the `OS_PROJECT_NAME` fallback in `get_current_project_id` and use the token's project |
| Restricted credential | A role subset or access rules can make some tools return policy denials (HTTP 403); document this in the mapping Notes |
| Expiry | Report an expired or deleted credential clearly; reauthentication cannot recover it |
| MCPB | `os_username`, `os_password`, and `os_project_name` are `required: true`; they would become optional and the server would validate the combination |

## Concurrent tool calls in multi-user mode

- [ ] **Stop tool calls from blocking the event loop (on hold)**

114 of the 121 tools are `async def` functions that call the synchronous
OpenStack SDK directly, so one running tool call blocks the server's event
loop. In stdio and single-account HTTP this changes nothing for tool calls,
which run one at a time either way. In multi-user HTTP, one user's slow call
delays every other user. On hold because it is a performance issue only, and
correct behavior comes first.

| Item | Detail |
|---|---|
| Proposed change | Declare the 114 tools with `def`; fastmcp 4.1.6 runs `def` tools in a thread pool and passes contextvars. Add one middleware that runs calls with the same key one at a time in arrival order (`anyio.Lock`, FIFO): one global key in stdio and single-account HTTP, `project_id` in multi-user HTTP |
| Guarantee to keep | Today every call runs alone, in arrival order, after the previous one finishes. The lock keeps this within a project, including calls from different users of the same project. Running all calls concurrently was rejected: chained synchronous calls sent in parallel (network then subnet) could fail |
| Expected effect | Multi-user HTTP: calls for different projects no longer wait for each other. stdio and single-account HTTP: no change for tool calls |
| Tests to change | 21 calls in 6 test files that `await` tool functions |
| Release condition | Run the same requests on 3.9.2 and the new build (simple load balancer, network → subnet → router → security group rule chain) in Claude Desktop and OpenWebUI, plus concurrent calls from two projects in multi-user mode. Do not release if any result differs from 3.9.2 |

## Neutron QoS policy sharing

- [ ] **Share a QoS policy with specific projects through Neutron RBAC (not implemented)**

`set_network_qos_policies` shares a policy only with all projects
(`shared=true`, like a public Glance image). Sharing with chosen projects, like
Glance image members, needs Neutron RBAC
(`openstack network rbac create --type qos_policy --action access_as_shared
--target-project <project>`), which no tool exposes.

| Item | Detail |
|---|---|
| Actions | Create, list and delete RBAC entries of type `qos_policy` for project-owned policies |
| Scope | The target is another project's ID, which goes beyond the current-project scope of the modification tools; decide how to accept and validate it |
| Effect | Rule changes on the policy apply at once to the target projects' resources that use it; Neutron refuses to remove an entry while a target project uses the policy |

## Instance user-data

- [ ] **Pass user-data (customization script) at instance creation (on hold, undecided)**

`set_instance` has no `user_data` parameter, so clients cannot pass a
customization script. The goal is to use only a script that the user gives in
full in the request, with the LLM limited to pointing out errors, never
writing or changing it. The server cannot enforce this: it receives only the
tool arguments the LLM fills in, never the user's request, so it cannot tell a
user's script from one the LLM wrote. The script runs as root in the instance.
On hold because no option gives reliable control without a precondition.

| Item | Detail |
|---|---|
| Rule only | Docstring and server instructions: pass `user_data` only when the user gave the full text; never write, complete, or fix it; report errors and ask for a corrected text. Advisory only; a misbehaving model or prompt injection bypasses it |
| Rule + confirmation | Before creating, the server shows the received script to the user through MCP elicitation (`ctx.elicit()` exists in fastmcp 4.2.6) and creates only on approval; the answer does not pass through the LLM. Elicitation support in Claude Desktop and OpenWebUI is unverified |
| Registered scripts | The tool accepts only the name of a script an operator placed in a server-side directory; the LLM cannot supply content. Needs file placement on the server and path validation |
| Implementation notes | `services/compute.py` already forwards `kwargs['user_data']` to `conn.compute.create_server`, but no tool sets it. The proxy call does not base64-encode it (only the cloud layer does), so Nova would likely reject plain text; not checked live. Nova limit: 65,535 bytes after encoding. Never log the content |
| Other risks | User-data is readable in plain text through the metadata service and the admin API, so it must not carry secrets. An accepted request or `ACTIVE` state does not confirm the script ran; that depends on cloud-init in the image. A multi-instance create gives every instance the same script |

## Large listings

Since 2026-12-04 every list tool returns one page (`limit`/`marker`, capped by
`LIST_MAX_LIMIT`), 42 of them ask the OpenStack API for that page only, and the
per-item lookups that grew with the result size are gone (see List paging in
[README](README.md#-openstack-cli-vs-mcp-tools-mapping)).
`tests/test_large_listings.py` checks this against a simulated cloud, and a
2026-12-04 live check walked every list tool on the Kolla lab (see
[validation](docs/validation.md)).

- [ ] **Paging on a cloud with many items**
  - The live check used up to 435 items per list on one node. Repeat it on a
    larger cloud, and for Barbican secrets, containers and orders and Cinder
    transfers, which held no items in the lab.
- [ ] **Listings that still read everything for each page**

| Where | Why |
|---|---|
| Memory-paged tools: `search_instances` and `get_instance` searches and name or ID lookups, `get_flavors`, `get_hypervisor_details`, `get_service_status`, `get_floating_ip_pools`, `get_gnocchi_metrics`, `get_user_list`, `get_role_assignments`, `get_volume_qos`, `get_secret_stores`, `get_heat_stack_details`, `get_network_qos_policies`, `get_compute_agents`, `get_availability_zones`, `get_server_migrations` (`Proxy.server_migrations()` takes no query parameters) | Substring matching, sorting, merged or aggregated listings, REST calls without paging, or items without IDs |
| Paths inside API-paged tools | Lookups by name (`floating_ip`, `image_name`), `get_load_balancer_pools` with a listener (Octavia rejects `listener_id`), `get_server_migrations` without an instance, `get_heat_stacks` with `all_projects` |
| Servers or SDK paths that do not page | Upstream code (2026-12-04): Nova keypairs (the SDK sends microversion 2.10; paging needs 2.35), server groups (offset only); Cinder transfers (SDK 3.55; paging needs 3.59); Glance image members. Seen on the live lab: keypairs, server groups, Keystone roles and services (the server ignores `limit`, so the SDK stops an endless loop), Octavia providers and quotas (quotas fail with HTTP 500 when a marker is sent) and image members fell back to a full listing; Keystone domains honored the marker |

- [ ] **Remaining per-item lookups (low impact)**

| Item | Detail |
|---|---|
| `get_quota` | Lists the rules of each security group separately to count them; one rule listing for the project would do |
| `get_quota`, `get_resource_monitoring` | Below compute microversion 2.47, look up each server's flavor without a cache |
| `get_flavors` | Below compute microversion 2.61, read each flavor's extra specs separately |
| Bounded by the page | Listeners per load balancer, members per pool, subnets per network, interface ports per router, the network of each subnet, and each metric of `get_gnocchi_metrics` with `resource_id` |

- [ ] **Marker edge cases**
  - A server that ignores the marker is detected when its answer starts with
    the collection's first item or holds the marked item. If that first item
    is deleted between two calls and the marked item lies beyond the page, the
    first page can come back again.
  - With `all_projects`, `scope` covers the projects of the page read, not
    the whole listing.
  - `get_gnocchi_resources` with `history=true` returns no `next_marker` for
    revisions.

## Service status reporting

- [ ] **Report the state of services that have no service list API**
  - Since 2026-11-23 `get_service_status` reads Nova, Cinder and Heat engine
    records and Neutron agents, and only probes the Glance, Heat, Octavia,
    Barbican, Aodh and Gnocchi APIs. Octavia (health manager, amphora
    health), Aodh (evaluator, notifier) and Gnocchi (metricd) workers are not
    reported, because those services offer no service list API.
  - A `reader` gets an empty Neutron agent list without an error, so an empty
    agent section does not mean that no agents exist.

## Barbican and TLS listeners

- [ ] **Check Barbican and TLS listeners with a project `member` account**
  - Checked live with an admin account on 2026-11-15 and 2026-11-23: every
    Barbican tool, `TERMINATED_HTTPS` with `sni_container_refs` and listener
    `set`, non-terminated HTTPS with a `TLS-HELLO` monitor, and backend
    re-encryption with CA verification, a CRL and client authentication (see
    [validation](docs/validation.md)).
  - Still to check: the role a project `member` needs to create secrets, and
    whether Octavia grants its own ACL at listener creation for a `member`.

## [Issue #73](https://github.com/call518/MCP-OpenStack-Ops/issues/73) follow-up

### Validation follow-ups

These were listed as unconfirmed when #73 was closed.

- [ ] **Concurrent isolation of project-scoped credentials**
  - Isolation between two project-scoped Application Credentials was checked
    only in our lab with two disposable projects, not in a real deployment.
- [ ] **Credential revocation timing**
  - Revocation was observed once in our lab: the next request after deletion
    was rejected. No revocation bound has been measured.
- [ ] **Unreachable OpenStack service**
  - Check the reported error and that the server recovers once the service
    is reachable again.
- [ ] **End-to-end HTTPS**
  - The MCP side used HTTPS, but the test cloud's OpenStack APIs were
    HTTP-only behind temporary TLS proxies.
- [ ] **Cluster-status findings reported on 2026-10-28**
  - Permission-denied service checks, availability-zone field handling, and
    the floating-IP pool capacity calculation. The code changed afterwards
    (2026-10-30 and 2026-11-08); a live recheck is still pending.

### Optional follow-ups

- [ ] **OAuth or browser login**
  - Provide an alternative to manually configured Application Credential
    headers when browser-based onboarding is required.
  - This is not required for the existing Application Credential flow.

- [ ] **Claude Desktop remote connector per-user header validation**
  - `mcp-remote` in each user's `claude_desktop_config.json` was checked on
    2026-11-14. Remaining: verify that a remote custom connector can send each user's Application
    Credential headers without sharing them through an organization-level
    connector.
  - Record client version, header restrictions, and the live result without
    exposing credentials.

