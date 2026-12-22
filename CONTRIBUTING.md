**English** | [Korean](CONTRIBUTING.ko.md)

# Contributing to MCP-OpenStack-Ops

Contributions are welcome: bug reports, fixes, new tools, and documentation.
This page covers the workflow and the checks a pull request needs. For
technical details, see the [development guide](docs/development.md).
[AGENTS.md](AGENTS.md) holds the full repository rules, which also apply to
coding agents.

## Report an issue

Open a [GitHub issue](https://github.com/call518/MCP-OpenStack-Ops/issues) with
the tool and action you called, the OpenStack release, the client, and the
error returned.

Never post credentials, tokens, `.env` contents, private endpoints, or
sensitive resource data in issues, pull requests, or logs. Replace them with
placeholders.

## Set up

Requirements are Git and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/<your-account>/MCP-OpenStack-Ops.git
cd MCP-OpenStack-Ops
uv sync --locked --extra dev
uv run pre-commit install
```

`pre-commit install` enables the [gitleaks](https://github.com/gitleaks/gitleaks)
hook, which blocks commits that contain secrets.

## Make a change

- **Code**: follow [Adding custom tools](docs/development.md#adding-custom-tools).
  Reads go in `get_*` tools; writes go in `set_*` tools registered with
  `@conditional_tool`, which exist only when `ALLOW_MODIFY_OPERATIONS=true`.
  Put each tool's purpose, parameters, and limits in its docstring and
  parameter descriptions.
- **Tests**: add or update unit tests in `tests/`. They run without cloud
  credentials.
- **Server instructions**: change `src/mcp_openstack_ops/server_instructions.md`
  only for rules that span several tools, and keep it under 4,096 characters.
- **Documentation**: README.md and every document in `docs/` exist as an
  English `<name>.md` and a Korean `<name>.ko.md`. Change both in the same pull
  request, and check that their links and anchors resolve.
- **Tool mapping and validation records**: when tools, actions, parameters, or
  behavior change, update the
  [OpenStack CLI vs MCP Tools Mapping](README.md#-openstack-cli-vs-mcp-tools-mapping)
  and [docs/validation.md](docs/validation.md). Mark paths not checked against a
  live cloud as **Live unverified**.
- **CHANGELOG.md**: it is not kept in Git. The release workflow generates it
  from Git history with `scripts/generate_changelog.py` and attaches it to each
  GitHub Release.

## Check before you open a pull request

```bash
uv run python -m pytest -q tests
uv run ruff check .
```

CI runs only the unit tests; run ruff yourself. Unit tests do not prove that a
tool works against a real cloud. To check one, run the
[live tool checks](docs/development.md#live-tool-checks) against a disposable
test cloud only, because they create and delete resources.

## Open a pull request

1. Fork the repository and create a branch from `main`
   (`git checkout -b feat/short-description`).
2. Commit with a short summary prefixed by its type, as in the Git history:
   `feat:`, `fix:`, `docs:`, `refactor:`, `style:`, `build:`, or `chore:`.
3. Push the branch and open a pull request against `main`.
4. In the description, state what changed, why, and how you verified it,
   including whether you ran it against a live cloud.

## License

The project is licensed under the [MIT License](LICENSE).
