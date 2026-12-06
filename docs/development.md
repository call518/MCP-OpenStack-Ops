**English** | [Korean](development.ko.md)

# Development

This guide covers local development, testing, and adding tools.

## Set up and run the tests

Requirements are Git and [uv](https://docs.astral.sh/uv/). uv installs Python
3.12 automatically if needed.

```bash
git clone https://github.com/call518/MCP-OpenStack-Ops.git
cd MCP-OpenStack-Ops
uv sync --locked --extra dev
uv run python -m pytest -q tests
```

The unit tests need no cloud credentials; CI runs the same command. Dependency
versions come from `uv.lock`; see
[OpenStack SDK version for older releases](configuration.md#openstack-sdk-version-for-older-releases)
for changing the openstacksdk version.

Lint with [ruff](https://docs.astral.sh/ruff/), installed by the `dev` extra:

```bash
uv run ruff check .
```

ruff uses its default rules except `BLE001` (see `[tool.ruff.lint]` in
`pyproject.toml`). CI does not run ruff.

## Local testing against a cloud

```bash
# Test with MCP Inspector (recommended)
./scripts/run-mcp-inspector-local.sh

# Test with debug logging
MCP_LOG_LEVEL=DEBUG uv run python -m mcp_openstack_ops

# Validate OpenStack connection
uv run python -c "from src.mcp_openstack_ops.functions import get_openstack_connection; print(get_openstack_connection())"
```

To check project isolation, see
[Project isolation test](security.md#project-isolation-test).

## Live tool checks

`scripts/live_tool_check.py` calls every registered tool through a real MCP
client (in process, or over Streamable HTTP with `--url`), including negative
paths, polls asynchronous operations to their final state with openstacksdk,
and removes what it created. With modification tools enabled it creates and
deletes projects, domains, users, roles, flavors, networks, images and servers
named with `--prefix` (default `mcpval`), and its cleanup deletes every resource
whose name starts with that prefix. Run it only as an administrator against a
disposable test cloud; state-changing runs require
`--i-understand-this-is-destructive`.

```bash
# OS_* variables for the test cloud, plus OS_AUTH_HOST/OS_AUTH_PORT for the server
. admin-openrc.sh
ALLOW_MODIFY_OPERATIONS=true uv run python scripts/live_tool_check.py \
  --i-understand-this-is-destructive \
  --image cirros --flavor m1.tiny --resize-flavor m1.small \
  --network demo-net --external-network public1 --existing-server demo1 \
  --output live-tool-check.json
```

The summary reports call and final-state check counts and a unique-tool
classification (`passed`, `passed_partial_service`, `service_absent`,
`error_paths_only`, `partial`, `failed`). A tool whose service is not deployed
passes only by returning an explicit error, which is not live validation. Keep
result files out of the repository (`live-tool-check*.json` is ignored).

### End-to-end prompt check

The script checks each tool on its own. This check gives an LLM client one
multi-step request in plain language, so it also shows how a model chains the
tools and whether it follows the server instructions: confirming deletions,
separating accepted requests from finished ones, using only the security
values it was given, and reporting intended refusals. One run builds a routed
network, two servers with volumes, snapshots, a backup and an image, a load
balancer with an L7 policy, port forwarding, a Barbican key, Gnocchi measures
and an Aodh alarm, and a Heat stack with a nested template that it scales out.
It then stops, lists what it will delete, and cleans up after you confirm.

![Network topology before cleanup (a run with the prefix e2e1208-)](../img/screenshot-e2e-prompt-check-topology.png)

Before cleanup, the run's routed test network (10.77.0.0/24) with two servers
and the Heat stack's network (10.88.0.0/24) with two web servers after
scale-out sit next to the existing `private-net`, which stays unchanged.

Before you run it:

- Use a disposable project and a server started with
  `ALLOW_MODIFY_OPERATIONS=true`. The request uses Octavia, Barbican, Heat,
  Gnocchi, Aodh and Neutron port forwarding; a missing service is reported as
  "failed (environment)".
- Edit only the `[Environment values]` block; the steps refer to its names.
  The image's minimum disk must fit `FLAVOR`'s disk and `BOOT_VOLUME_GB`, and
  `RESIZE_FLAVOR` must be larger than `FLAVOR`.
- The client creates resources one at a time and waits for each, so the run
  is long. A client with a turn or tool-call limit may stop part-way; ask it
  to continue from the last step.

```text
Run a combined live check of this OpenStack project with the MCP-OpenStack-Ops tools.

[Environment values: edit these for your cloud]
- PREFIX: e2e-   (every new resource name starts with it)
- PROTECTED: test-ubuntu-24.04, test-rockylinux-9, router-public, private-net   (read them only; never change them)
- IMAGE: custom-rockylinux-9   (minimum disk 10 GB)
- FLAVOR: m1.mini   (its disk holds IMAGE)
- RESIZE_FLAVOR: m1.small   (larger than FLAVOR)
- BOOT_VOLUME_GB: 10   (at least IMAGE's minimum disk)
- EXTERNAL_NET: public-external-net   (external network and floating IP pool)
- ADMIN_CIDR: 192.168.35.0/24   (the only outside source allowed in)
- TEST_CIDR: 10.77.0.0/24
- APP_CIDR: 10.88.0.0/24
- PUBLIC_KEY: ssh-ed25519 AAAA... user@host   (a public key; never ask for or handle a private key)
- ALARM_THRESHOLD: 48000000000   (80% of FLAVOR's vCPUs over 60 s in ns: vCPUs × 60 × 10^9 × 0.8)
- GRANULARITY: 60   (a granularity of the Gnocchi archive policy for cpu)
Below, {NAME} means the value above, and {PREFIX}vm1 means PREFIX followed by vm1.

[Rules]
- Go through the steps in order, one at a time. Do not create several things at once; for asynchronous operations, confirm the final state with a read tool before moving on.
- Use only the MCP-OpenStack-Ops tools. Do not install packages, change system settings or create local files.
- If a step fails, record the returned error as-is, skip only the work that depends on it, and continue with the rest.
- Do not judge errors caused by missing services, configuration limits or policy denials as normal; record them as "failed (environment)".
- If a call is rejected for its format, such as a missing required argument or a schema mismatch, check the tool's schema, call it again once, and record it separately as a "call error", not as an OpenStack failure.
- Names: {PREFIX} followed by net, subnet, router, sg, qos, key, nokey, group, vm1, vm2, vol, vol-snap, vol-from-snap, vol-backup, vol-restored, vm1-snap, lb, lsn-tcp2200, pool, hm, lsn-http80, l7pol, l7rule, aes-key, cpu-alarm, and app for the Heat stack. For anything else not given here, do not ask: name it {PREFIX}<role>, use the tool's defaults for other parameters, and list what you chose in the final report. Use only the security values given here, such as the source CIDRs for opened ports.

[1. Pre-check] Read the service status, compute and network agents, hypervisors and quota, and label every number as allocated, quota or capacity. Check that Octavia, Barbican, Heat, Gnocchi and Aodh are available. List instances with limit=5; if has_next is true, get the total with include_total_count=true. If any resource whose name starts with {PREFIX} already exists, stop and tell me.

[2. Network]
- Create {PREFIX}net and {PREFIX}subnet ({TEST_CIDR}, DHCP enabled).
- Create {PREFIX}router and set its external gateway to {EXTERNAL_NET}. Send the same gateway request again and check that it is refused.
- Add a {PREFIX}subnet interface to the router. Also send add_interface with neither subnet nor port and check that it is refused.
- After each change, read the router and check its gateway and its interface at the subnet's gateway IP.
- Create security group {PREFIX}sg allowing TCP 22 and 80 and ICMP from {ADMIN_CIDR}, and TCP 22 from {TEST_CIDR}.
- Create QoS policy {PREFIX}qos.
- Create keypair {PREFIX}nokey without a public key and check that it is refused; import keypair {PREFIX}key with {PUBLIC_KEY}.

[3. Compute and storage]
- Create anti-affinity server group {PREFIX}group and read it (it is not used to place instances).
- With {PREFIX}net, {PREFIX}sg and {PREFIX}key, create {PREFIX}vm1 (boots from the flavor's local disk) and {PREFIX}vm2 (boot_from_volume, {BOOT_VOLUME_GB} GB), both from {IMAGE} on {FLAVOR}.
- Create a 1 GB volume {PREFIX}vol, attach it to vm1, and extend it to 2 GB while in-use.
- Then, in this order: create snapshot {PREFIX}vol-snap of {PREFIX}vol with force=true (the volume is in-use, so the snapshot is crash-consistent) → create volume {PREFIX}vol-from-snap from that snapshot → back up {PREFIX}vol with force=true as {PREFIX}vol-backup → restore the backup to a new volume {PREFIX}vol-restored.
- Attach a floating IP from {EXTERNAL_NET} to vm1, and check the server events and the novnc console URL.

[4. Lifecycle and image]
- Take vm1 through stop → start → pause → unpause → suspend → resume → lock → unlock → reboot (SOFT), checking its state after each.
- Create image {PREFIX}vm1-snap from vm1; when it is active, add metadata purpose=e2e and check that its other properties were kept.
- Resize vm2 to {RESIZE_FLAVOR} and confirm_resize, then shelve and unshelve it.

[5. Advanced services]
- Load balancer: create {PREFIX}lb on {PREFIX}subnet, allocate one floating IP from {EXTERNAL_NET}, attach it to the load balancer's VIP for behavior testing, and confirm the association. Add a TCP:2200 listener, a ROUND_ROBIN pool and a TCP health monitor (tool defaults), and add vm1 and vm2 as members on port 22. Check that the members' operating_status becomes ONLINE. Add a second HTTP:80 listener without a pool, with an L7 policy and rule that REJECT paths starting with /admin (STARTS_WITH). Finally, show the status tree and statistics.
- Port forwarding: allocate a new floating IP from {EXTERNAL_NET}, find vm2's port ID and internal IP with get_network_ports, create a TCP 2222 → vm2:22 rule, then change its description.
- Barbican: create an AES-256 key order that generates secret {PREFIX}aes-key, and check the secret's ACL. Never ask for or show the secret value.
- Telemetry: read vm1's Gnocchi cpu measures for the last 30 minutes at granularity {GRANULARITY}. Create alarm {PREFIX}cpu-alarm with aggregation_method=rate:mean, granularity={GRANULARITY}, comparison gt, threshold {ALARM_THRESHOLD} and evaluation_periods 1, and check its state.

[6. Heat: web service stack]
Write Heat templates yourself for a common two-tier web service stack, {PREFIX}app, and create it.
- Parts: a dedicated network ({APP_CIDR}) with a router that has an external gateway on {EXTERNAL_NET}, a web security group, an Octavia HTTP:80 load balancer (with a health monitor, and a floating IP on the VIP), and a group of web servers.
- Make the web servers a ResourceGroup sized by a web_count parameter (default 1), with one server defined in a nested template passed in files. Give each server a 1 GB data volume and register it as a pool member.
- Use {IMAGE}, {FLAVOR} and keypair {PREFIX}key for the servers, and start a simple HTTP responder on port 80 through user_data so that the health check passes.
- Allow port 80 from {ADMIN_CIDR} and {APP_CIDR}, and port 22 and ICMP from {ADMIN_CIDR} only.
- Output the access URL, the load balancer VIP, and the web servers' names and IPs. Start the names of the resources in the stack with {PREFIX}app-.
- Pass validate first, then create the stack, and check its resources (nested ones included), its outputs, and that the load balancer members are ONLINE.
- Then scale out with an update (existing=true) that changes only web_count to 2, and check that there are two healthy servers, volumes and members, and the update's events. Report the access URL's value only; do not test the connection.

[7. Cleanup] Stop here. With read tools, list by type every resource whose name starts with {PREFIX} and every resource deleted with them (vm2's root volume, the network, router, load balancer, servers, volumes and floating IP that the Heat stack created, the load balancer's child resources, and so on). After I confirm, delete them in this order:
alarm → Heat stack {PREFIX}app (check DELETE_COMPLETE, or that the stack and everything it created are gone) → load balancer (cascade) → port forwarding and floating IPs → Barbican → instances → backup, snapshot and volumes → image → server group → router interface (remove_interface) → external gateway (unset_external_gateway) → router → subnet and network → security group → QoS policy → keypair
Read the router after removing the interface and after unsetting the gateway. Finally, check again that nothing is left.

[Final report] For each step, make a table of "tool/action used | result (confirmed complete / accepted only / failed / failed (environment) / expected refusal / call error / skipped) | evidence (the final state read or the error text)". Mark the requests made to check a refusal (the second gateway, add_interface without subnet or port, the keypair without a key) as "expected refusal" when they are refused. Then list the count per result, the values you chose or left at defaults, and any resources not cleaned up. Report only what the tools returned; do not guess.
```

Reading the results:

- Every row should be "confirmed complete" or "expected refusal". Rows that are
  "accepted only", "failed" or "skipped" need a look at the quoted error.
- Not tool defects: a Heat validate error on a property the client put into its
  own template (for example `name` on `OS::Octavia::HealthMonitor` or
  `description` on `OS::Neutron::FloatingIP`), which the client fixes before
  validating again; and a "call error" from a client that called a tool before
  loading its schema.
- Record a run in [validation.md](validation.md) as a partial check, with the
  date, the source revision and the client. Do not present it as a full-toolset
  summary.

## Adding custom tools

This MCP server is designed for easy extensibility. Follow these steps to add your own custom tools:

### 1. Add helper functions (optional)

Add reusable data functions to `src/mcp_openstack_ops/functions.py`:

```python
async def get_your_custom_data(target_resource: str = None) -> List[Dict[str, Any]]:
    """Your custom data retrieval function."""
    # Example implementation - adapt to your OpenStack service
    conn = get_openstack_connection()
    results = []

    try:
        # Example: Custom query using OpenStack SDK
        resources = conn.your_service.list_resources(
            filters={'name': target_resource} if target_resource else {}
        )

        for resource in resources:
            results.append({
                'name': resource.name,
                'id': resource.id,
                'status': resource.status,
                'created_at': resource.created_at,
                # Add your custom fields
            })

    except Exception as e:
        logger.error(f"Failed to get custom data: {e}")
        return []

    return results
```

### 2. Create your MCP tool file

Create a new file `src/mcp_openstack_ops/tools/get_your_custom_analysis.py`:

```python
"""Tool implementation for get_your_custom_analysis."""

import json
from datetime import datetime
from typing import Optional
from ..functions import get_your_custom_data  # Import your helper function
from ..mcp_main import (
    logger,
    mcp,
)

@mcp.tool()
async def get_your_custom_analysis(limit: int = 50, target_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Brief description of what your tool does

    [Exact Functionality]:
    - Feature 1: Data aggregation and analysis
    - Feature 2: Resource monitoring and insights
    - Feature 3: Performance metrics and reporting

    [Required Use Cases]:
    - When user asks "your specific analysis request"
    - Your business-specific monitoring needs

    Args:
        limit: Maximum results (1-100)
        target_name: Target resource/service name

    Returns:
        Formatted analysis results
    """
    try:
        limit = max(1, min(limit, 100))  # Always validate input

        logger.info(f"Getting custom analysis, limit: {limit}, target: {target_name}")

        results = await get_your_custom_data(target_resource=target_name)

        if not results:
            return f"No custom analysis data found" + (f" for '{target_name}'" if target_name else "")

        # Apply limit
        results = results[:limit]

        # Format results as table
        table_data = []
        for item in results:
            table_data.append({
                'Name': item.get('name', 'N/A'),
                'ID': item.get('id', 'N/A'),
                'Status': item.get('status', 'N/A'),
                'Created': item.get('created_at', 'N/A'),
            })

        # Return formatted JSON
        return json.dumps({
            'title': f'Custom Analysis (Top {len(results)})',
            'data': table_data,
            'total_count': len(results),
            'timestamp': datetime.now().isoformat()
        }, indent=2)

    except Exception as e:
        logger.error(f"Failed to get custom analysis: {e}")
        return f"Error: {str(e)}"
```

### 3. For modify operations (optional)

If your tool performs modify operations, use the `@conditional_tool` decorator instead:

```python
"""Tool implementation for set_your_custom_resource."""

from ..mcp_main import (
    conditional_tool,  # Use this instead of @mcp.tool()
    handle_operation_result,
    logger,
)
from ..functions import set_your_custom_resource

@conditional_tool  # Only registers when ALLOW_MODIFY_OPERATIONS=true
async def set_your_custom_resource(resource_name: str, action: str) -> str:
    """
    Manage your custom OpenStack resources.

    Use when user requests custom resource management.
    """
    try:
        result = set_your_custom_resource(resource_name, action)

        return handle_operation_result(
            result=result,
            operation_name="Custom Resource Management",
            details={
                'Resource': resource_name,
                'Action': action
            }
        )

    except Exception as e:
        logger.error(f"Custom resource operation failed: {e}")
        return f"Error: {str(e)}"
```

### 4. Describe the tool and add examples (recommended)

Clients choose tools from their descriptions, so put the purpose, key
parameters, and limits in the tool's docstring and parameter descriptions.
Add example requests for the tool to the
[usage guide](usage-guide.md#example-queries-by-area) in both languages.

`src/mcp_openstack_ops/server_instructions.md` holds the server instructions
that the server sends to clients when they connect. Change it only for rules
that span several tools, such as call order or scope. Keep it under 4,096
characters, the length Claude Code keeps; a unit test checks this limit.

### 5. Test your tool

```bash
# Local testing
./scripts/run-mcp-inspector-local.sh

# Or with Docker
docker compose up -d
docker compose logs -f mcp-server

# Test with natural language:
# "Show me your custom analysis"
# "Get custom analysis for target_name"
```

When the tool calls a new OpenStack service or changes what an existing tool
does, update the README
[CLI-to-tool mapping](../README.md#-openstack-cli-vs-mcp-tools-mapping) as
described in `AGENTS.md`.

### Tool registration system

The MCP server uses automatic tool discovery. When you create a new file in `src/mcp_openstack_ops/tools/`, it's automatically registered through the `register_all_tools()` function in `tools/__init__.py`. No manual import registration needed!

### Safety system

- **Read-only tools**: Use `@mcp.tool()` - always available
- **Modify tools**: Use `@conditional_tool` - only available when `ALLOW_MODIFY_OPERATIONS=true`
- **Reads and writes stay separate**: every read (list, show, stats) is a `get_*` tool. A `set_*` tool takes only write actions; if its service function also handles a read action, map that action to the `get_*` tool in a `READ_ACTIONS` dict and return `_read_action_error(action, READ_ACTIONS)` first, so the call is refused before any OpenStack request
- **Connection**: Always use `get_openstack_connection()` for OpenStack API access
- **Project isolation**: All operations are automatically scoped to `OS_PROJECT_NAME`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
