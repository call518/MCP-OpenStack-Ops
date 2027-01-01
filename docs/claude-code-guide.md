**English** | [Korean](claude-code-guide.ko.md)

# Claude Code

Choose **one** of the following options. Both examples use the server name
`openstack-ops`, so remove one registration before adding the other.

| Option | Use when | Requirements on the Claude Code computer |
| --- | --- | --- |
| [1. One command with `uvx`](#option-1-one-command-with-uvx) | Claude Code starts the released server locally over stdio; nothing else to run | uv, network access to the OpenStack APIs |
| [2. Existing HTTP server](#option-2-existing-http-server) | Reuse the running Docker Compose `mcp-server`, or any Streamable HTTP server; required for [multi-user mode](#multi-user-mode-application-credential-headers) | Network access to the MCP server |

## Option 1: One command with uvx

Install Claude Code and [uv](https://docs.astral.sh/uv/), which includes `uvx`.

**1. Register the server.** Replace the `<...>` values and run this in a bash or
zsh terminal. The first line downloads the package from
[PyPI](https://pypi.org/project/mcp-openstack-ops/) so that the first connection
does not wait for it. The first five variables are required; the others are
optional and set to the server defaults, so change only what your cloud needs.
Leave `'${OS_PASSWORD}'` as it is, in single quotes: Claude Code saves this
reference instead of the password.

```bash
uvx --python 3.12 mcp-openstack-ops --help

claude mcp add --scope user openstack-ops \
  --env OS_AUTH_HOST='<keystone-host>' \
  --env OS_AUTH_PORT='5000' \
  --env OS_PROJECT_NAME='<project>' \
  --env OS_USERNAME='<user>' \
  --env OS_PASSWORD='${OS_PASSWORD}' \
  --env OS_AUTH_PROTOCOL='http' \
  --env OS_CACERT='' \
  --env OS_USER_DOMAIN_NAME='Default' \
  --env OS_PROJECT_DOMAIN_NAME='Default' \
  --env OS_REGION_NAME='RegionOne' \
  --env OS_IDENTITY_API_VERSION='3' \
  --env OS_ENDPOINT_SOURCE='configured' \
  --env OS_INTERFACE='internal' \
  --env OS_COMPUTE_PORT='8774' \
  --env OS_NETWORK_PORT='9696' \
  --env OS_VOLUME_PORT='8776' \
  --env OS_IMAGE_PORT='9292' \
  --env OS_PLACEMENT_PORT='8780' \
  --env OS_HEAT_STACK_PORT='8004' \
  --env MCP_LOG_LEVEL='INFO' \
  --env ALLOW_MODIFY_OPERATIONS='false' \
  --env ALLOW_CROSS_PROJECT_READ='false' \
  --env LIST_MAX_LIMIT='100' \
  --env INSTANCE_FILTER_MAX_MATCHES='100' \
  --env RALLY_REPORT_DIR='' \
  --env RALLY_REPORT_MAX_BYTES='67108864' \
  -- uvx --python 3.12 mcp-openstack-ops --type stdio
```

**2. Enter the password and start Claude Code.** The password is not shown, and
it does not enter shell history:

```bash
printf 'OpenStack password: '; read -rs OS_PASSWORD; echo; export OS_PASSWORD; claude
```

Claude Code replaces the reference with the variable from its own environment
each time it starts the server, so use this line for every start, or export
`OS_PASSWORD` another way, for example from a secret store.

**3. Check and ask.** In Claude Code, check that `/mcp` shows
`openstack-ops` as connected, then ask:

```text
Use openstack-ops to list all instances in the project.
```

- A connected server does not prove that the OpenStack values are right; the
  question above does. Without a required variable the server still connects,
  but every OpenStack tool call fails. If `OS_PASSWORD` is not exported, the
  server receives the text `${OS_PASSWORD}` as the password and cannot sign in.
- The exported password is visible to every program started from that terminal,
  including commands that Claude Code runs. Use an account with only the roles
  you need.
- Keep `--python 3.12`: the package supports only Python 3.12, and without the
  option `uvx` can pick a newer installed version.
- The server starts read-only. To change a setting, remove the registration and
  add it again with the new value, for example `ALLOW_MODIFY_OPERATIONS='true'`
  to allow changes, or `OS_AUTH_PROTOCOL='https'` and
  `OS_CACERT='/path/to/ca.pem'` for HTTPS.
  [Local stdio clients](configuration.md#local-stdio-clients) explains each
  group of variables.
- `--scope user` makes the server available in all your projects. The other
  values, such as the host and user name, are stored in plain text in
  `~/.claude.json`.
- Later runs reuse the cached version. To upgrade, run
  `uvx --python 3.12 mcp-openstack-ops@latest --help` and restart Claude Code.

Remove the registration when no longer needed:

```bash
claude mcp remove --scope user openstack-ops
unset OS_PASSWORD
```

## Option 2: Existing HTTP server

Install Claude Code and start the MCP server in `streamable-http` mode first,
for example with the Docker Compose stack in the
[OpenWebUI guide](openwebui-guide.md). Register the MCP server's `/mcp` URL, not
the MCPO/OpenAPI proxy URL. The example below uses the Docker host port `8000`;
replace the host/port for your deployment and use HTTPS for remote connections.
Registration does not start the server.

For the existing single-account mode with `REMOTE_AUTH_ENABLE=true`, enter the
server's `REMOTE_SECRET_KEY` without saving its literal value in shell history:

```bash
printf 'MCP Bearer token: '; read -rs OPENSTACK_MCP_TOKEN; echo; export OPENSTACK_MCP_TOKEN
```

Then register the server and start Claude Code:

```bash
claude mcp add-json --scope user openstack-ops '{"type":"http","url":"http://127.0.0.1:8000/mcp","headers":{"Authorization":"Bearer ${OPENSTACK_MCP_TOKEN}"}}'
claude mcp list
claude
```

Keep `OPENSTACK_MCP_TOKEN` exported in the terminal that launches Claude Code.
`--scope user` saves the registration in your normal user configuration. If server
authentication is disabled, use this registration command instead:

```bash
claude mcp add --transport http --scope user openstack-ops http://127.0.0.1:8000/mcp
```

In Claude Code, check `/mcp` and ask, for example:

```text
Use openstack-ops to list all instances in the project.
```

Remove the registration when no longer needed (this does not stop the server):

```bash
claude mcp remove --scope user openstack-ops
unset OPENSTACK_MCP_TOKEN
```

This Bearer configuration uses the server's configured OpenStack account.

## Multi-user mode: Application Credential headers

This applies to option 2 only. When the server runs in multi-user mode (`MCP_MULTI_USER=true`; see the
[multi-user guide](multi-user-guide.md)), every request must carry your own
OpenStack Application Credential in two headers. Without them the server answers
HTTP 401 with `Application credential headers are required`, and `/mcp` shows the
connection as failed.

`/mcp` cannot add or edit headers: it only connects with the registration as it
is saved. Put the headers in the registration with `claude mcp add-json`, then
reconnect in `/mcp`. The VS Code extension reads the same user-scope
registration as the CLI.

1. Create an Application Credential for the user and project you want the tools
   to act as. Keystone shows the secret only once:

   ```bash
   openstack application credential create openstack-ops-mcp
   ```

2. Replace the registration with one that includes both credential headers. Keep
   the `Authorization` header when the server has `REMOTE_AUTH_ENABLE=true`; with
   authentication disabled the server ignores it:

   ```bash
   claude mcp remove --scope user openstack-ops
   claude mcp add-json --scope user openstack-ops '{"type":"http","url":"http://127.0.0.1:8000/mcp","headers":{"Authorization":"Bearer <shared-mcp-token>","X-OpenStack-Application-Credential-ID":"<application-credential-id>","X-OpenStack-Application-Credential-Secret":"<application-credential-secret>"}}'
   ```

3. In Claude Code, open `/mcp` and reconnect `openstack-ops`.

The values are stored in plain text in your user configuration, and a command
line with them stays in shell history unless you prevent it. The `${VARIABLE}`
form shown above for the Bearer token also works for these headers when the
variables are exported in the environment of the process that runs Claude Code;
for the VS Code extension that is the VS Code (or VS Code Server) process, not a
terminal, and this form was not checked with the extension. Delete the
Application Credential when you no longer need it:

```bash
openstack application credential delete openstack-ops-mcp
```

See also the [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp).
