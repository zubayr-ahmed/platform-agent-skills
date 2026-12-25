# tf-module-scaffolder

MCP server (stdio, Python ≥ 3.10) that creates a new GitHub repository consuming a pinned core Terraform module
(first target: [`tf-bigquery-module`](https://github.com/zubayr-ahmed/tf-bigquery-module)).

## Tools

| Tool                   | Purpose                                                                                            |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| `list_modules`         | Supported modules and their tags                                                                   |
| `get_module_spec`      | Variables, types, required flags, validation messages, outputs (parsed from the module at the tag) |
| `get_example`          | Module `examples/`                                                                                 |
| `validate_config_tool` | Validate a request (types, required inputs, group/SA-only IAM, cross-variable rules)               |
| `preview_repo`         | Dry run: returns repo name and generated files                                                     |
| `create_repo`          | Creates `tf-<team>-<module>-<env>` and pushes files (needs `confirm=true`)                         |

Request shape: `{team, env, project_id, region?, state_bucket?, state_prefix?, resources: {"dataset": [{dataset_id, location?, access?, ...}]}}`.

## Setup

```bash
python3.14 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
```

MCP client config:

```json
{ "mcpServers": { "tf-module-scaffolder": {
  "command": "/path/to/.venv/bin/tf-module-scaffolder",
  "env": { "GITHUB_TOKEN": "<token with repo scope>" } } } }
```

See [HOWTO.md](./HOWTO.md) for step-by-step setup and usage, or [MCP_BASICS.md](../MCP_BASICS.md) if you are new to MCP.

## Notes

- Module source is always `git::<repo>//modules/<sub>?ref=<tag>`; the spec is read from the same tag, so it cannot drift.
- Generated pull requests run Terraform validation without cloud credentials. The authenticated plan runs only after code is pushed to `main`.
- Specs are cached under `$TFSCAFFOLD_CACHE` (default: system temp). `TFSCAFFOLD_LOCAL_<MODULE>=<path>` uses a local checkout (tests/offline).
- Rules in `validate.py` mirror the module's validations; `terraform validate` in the generated CI stays authoritative.
- Add modules by extending `MODULES` in `catalog.py` and, if needed, `RULES` in `validate.py`.
