# HOWTO: Set up and use the tf-module-scaffolder MCP server

This guide takes you from a fresh checkout to a new GitHub repository that consumes
[`tf-bigquery-module`](https://github.com/zubayr-ahmed/tf-bigquery-module) at a pinned tag.

> [!TIP]
> New to MCP? Read [MCP_BASICS.md](../MCP_BASICS.md) first for a plain-English overview of how MCP servers work, how clients connect to them, and how to deploy them.

## What it does

You describe the resources you want (team, environment, project, datasets and who can access them).
The server checks the request against the module at a pinned tag, shows you the files it would
generate, and, once you confirm, creates the repo `tf-<team>-bigquery-<env>` on GitHub.

## Part 1: Setup

### Step 1: Check the prerequisites

| Requirement                  | Check                                                                                         |
| ---------------------------- | --------------------------------------------------------------------------------------------- |
| Python 3.10 or newer         | `python3 --version` (macOS system Python 3.9 is too old; use e.g. `brew install python@3.14`) |
| `git`                        | `git --version` (used to read the module at a tag)                                            |
| Network access to github.com | Needed to read the module and to create repos                                                 |
| `terraform` (optional)       | Only needed to validate generated repos locally                                               |
| An MCP-capable client        | Claude Code, Antigravity, or any client that can launch a stdio MCP server                    |

### Step 2: Install the server

From the root of this repository:

```bash
cd mcp/tf-module-scaffolder
python3.14 -m venv .venv            # use any Python >= 3.10
.venv/bin/pip install -e ".[dev]"
```

This installs the `mcp` package (version 1.x; 2.x is not supported) and the `tf-module-scaffolder` command.

### Step 3: Run the tests

```bash
.venv/bin/pytest -q
```

Expected: `12 passed`. If a test fails, do not continue; fix the environment first.

### Step 4: Create a GitHub token

1. Open GitHub → Settings → Developer settings → Personal access tokens.
2. Create a **fine-grained** token (or a classic token with the `repo` scope).
3. Fine-grained: set the resource owner to the user/org that will own the new repos, and grant
   **Administration: read/write** (to create repos) and **Contents: read/write** and **Pull requests: read/write**.
4. Copy the token. Treat it like a password and never paste it into a chat.

> [!NOTE]
> The token is only needed for `create_repo`. Discovery, validation and preview work without it.

### Step 5: Register the server in your MCP client

Use the absolute path to the command created in Step 2, for example
`/Users/you/platform-agent-skills/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder`.

**Claude Code**

```bash
claude mcp add tf-module-scaffolder \
  -e GITHUB_TOKEN=<your-token> \
  -- /absolute/path/to/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder
```

**Gemini CLI**

```bash
gemini mcp add --scope user \
  -e GITHUB_TOKEN=<your-token> \
  tf-module-scaffolder /absolute/path/to/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder
```

- `--scope user` makes the server available in every project (stored in `~/.gemini/settings.json`).
  The default, `project`, stores it in `.gemini/settings.json` of the current directory.
  The token ends up in that file in plain text, so do not use project scope in a repo you commit.
- Do **not** pass `--trust`: it skips the confirmation prompt for tool calls, including `create_repo`.
- Verify with `gemini mcp list` (the server should show as connected), or run `/mcp` inside a Gemini session.
- Equivalent manual entry in `settings.json` (same shape as the JSON example below):
  `{ "mcpServers": { "tf-module-scaffolder": { "command": "...", "env": { "GITHUB_TOKEN": "<your-token>" } } } }`

**Antigravity**

Edit (or create) `~/.gemini/config/mcp_config.json` and add `tf-module-scaffolder` under `mcpServers`
(if the file already has other servers, merge it into the existing `mcpServers` object):

```json
{
  "mcpServers": {
    "tf-module-scaffolder": {
      "command": "/absolute/path/to/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder",
      "env": {
        "GITHUB_TOKEN": "<your-token>"
      }
    }
  }
}
```

- Start a new conversation (or reload) for Antigravity to pick up the new server.
- Verify in the UI under **Additional Options (...) → MCP Servers** — `tf-module-scaffolder` should appear with its 6 tools.

**Cursor**

Edit (or create) `~/.cursor/mcp.json` for global access across all projects, or open it from the UI via
**Cursor Settings → Tools & MCP → New MCP Server**:

```json
{
  "mcpServers": {
    "tf-module-scaffolder": {
      "command": "/absolute/path/to/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder",
      "env": {
        "GITHUB_TOKEN": "<your-token>"
      }
    }
  }
}
```

- Use the global `~/.cursor/mcp.json` rather than a project-level `.cursor/mcp.json` so your `GITHUB_TOKEN` is never committed to git.
- Reload Cursor (or toggle the server off/on in **Cursor Settings → Tools & MCP**) and confirm it shows a green status indicator with 6 tools.

**Any other client that uses a JSON config** (add to its MCP servers file):

```json
{
  "mcpServers": {
    "tf-module-scaffolder": {
      "command": "/absolute/path/to/mcp/tf-module-scaffolder/.venv/bin/tf-module-scaffolder",
      "env": { "GITHUB_TOKEN": "<your-token>" }
    }
  }
}
```

Restart the client (or reload its MCP servers) afterwards.

### Step 6: Verify the connection

Ask the agent: **"List the Terraform modules the scaffolder supports."**
It should call `list_modules` and return `bigquery` with its tags (currently `v1.1.0`).
If nothing is returned, see [Troubleshooting](#troubleshooting).

### Step 7 (optional): Install the agent skill

The `terraform-module-consumer` skill teaches the agent the correct order of tool calls.

```bash
cd ../..          # repository root
./install.sh --skill terraform-module-consumer --platform claude   # or antigravity, codex, cursor, agents
```

## Part 2: Create a repository (step by step)

You can do this in plain language; the agent calls the tools below. The exact flow:

### Step 1: Choose the module version

Ask for the available tags (`list_modules`) and pick one, e.g. `v1.1.0`. The repo always pins to this tag.

### Step 2: Read what the module needs

The agent calls `get_module_spec(module="bigquery", version="v1.1.0")`. For the `dataset` submodule:

| Variable                                                                                          | Required              | Notes                                                                   |
| ------------------------------------------------------------------------------------------------- | --------------------- | ----------------------------------------------------------------------- |
| `dataset_id`                                                                                      | yes                   | Letters, numbers, underscores                                           |
| `location`                                                                                        | no (default `US`)     | e.g. `EU`, `europe-west2`                                               |
| `description`, `friendly_name`                                                                    | no                    |                                                                         |
| `labels`                                                                                          | no                    | Lowercase keys/values, max 63 chars                                     |
| `access`                                                                                          | no                    | `[{ "READ": ["group@example.com"] }]`; groups and service accounts only |
| `custom_role_map`                                                                                 | no                    | Extra role keys, e.g. `{ "OWNER": "roles/bigquery.dataOwner" }`         |
| `deletion_policy`                                                                                 | no (default `DELETE`) | `DELETE`, `ABANDON`, `PREVENT`                                          |
| `delete_contents_on_destroy`                                                                      | no                    | Cannot be combined with `PREVENT`                                       |
| `kms_key_name`, `default_table_expiration_ms`, `default_partition_expiration_ms`, `resource_tags` | no                    |                                                                         |

Always trust `get_module_spec` over this table: it is generated from the module at your chosen tag.

### Step 3: Gather your inputs

| Input                 | Required    | Example                                              |
| --------------------- | ----------- | ---------------------------------------------------- |
| `team`                | yes         | `data`                                               |
| `env`                 | yes         | `dev`                                                |
| `project_id`          | yes         | `my-proj-123`                                        |
| GitHub `owner`        | yes         | `my-org` (or your username)                          |
| `state_bucket`        | recommended | `my-tfstate-bucket` (placeholder is used if omitted) |
| `state_prefix`        | no          | default `bigquery/<team>/<env>`                      |
| `region`              | no          | default `us-central1` (provider region)              |
| `resources.dataset[]` | yes         | at least one dataset                                 |

### Step 4: Validate

Example request (`validate_config_tool`):

```json
{
  "module": "bigquery",
  "version": "v1.1.0",
  "config": {
    "team": "data",
    "env": "dev",
    "project_id": "my-proj-123",
    "state_bucket": "my-tfstate-bucket",
    "resources": {
      "dataset": [
        {
          "dataset_id": "sales",
          "location": "EU",
          "labels": { "team": "data" },
          "access": [{ "READ": ["analysts@example.com"], "WRITE": ["etl@my-proj-123.iam.gserviceaccount.com"] }]
        }
      ]
    }
  }
}
```

The reply is `{ "valid": true, "errors": [], "warnings": [] }`. If `valid` is false, fix each error and
validate again. Common errors:

| Error                                                             | Fix                                                            |
| ----------------------------------------------------------------- | -------------------------------------------------------------- |
| `...: unknown variable`                                           | The variable name is not in the module at that tag             |
| `...access...must be a Google Group or Service Account email`     | Remove `user:`/`domain:`/public principals                     |
| `unknown role key`                                                | Use `ADMIN`, `WRITE`, `READ` or define it in `custom_role_map` |
| `delete_contents_on_destroy and deletion_policy=PREVENT conflict` | Disable one of them                                            |

### Step 5: Preview (nothing is created)

Call `preview_repo` with the same arguments. It returns the repo name (`tf-data-bigquery-dev`),
any warnings, and every file. Review `main.tf`; it will look like:

```hcl
module "dataset_sales" {
  source     = "git::https://github.com/zubayr-ahmed/tf-bigquery-module.git//modules/dataset?ref=v1.1.0"
  project_id = var.project_id
  dataset_id = "sales"
  location   = "EU"
  ...
}
```

### Step 6: Create the repository

Only after you approve the preview, call `create_repo` with the same `module`, `version`, `config`, plus:

| Argument  | Meaning                                                                                   |
| --------- | ----------------------------------------------------------------------------------------- |
| `owner`   | GitHub user or org that will own the repo                                                 |
| `confirm` | Must be `true`; otherwise nothing happens                                                 |
| `private` | Default `true`                                                                            |
| `open_pr` | `false` (default): commit to `main`. `true`: push branch `scaffold/initial` and open a PR |

The reply contains `repo_url` (and `pull_request_url` when `open_pr` is true).

## Part 3: After the repo is created

1. Clone the new repo.
2. If you did not pass `state_bucket`, edit `backend.tf` and replace `REPLACE_ME_TFSTATE_BUCKET`.
3. Authenticate to GCP locally (`gcloud auth application-default login`) and run:

   ```bash
   terraform init
   terraform plan
   ```

4. For CI `plan` after code is pushed to `main`, add repository **variables**
   `GCP_WORKLOAD_IDENTITY_PROVIDER` and `GCP_SERVICE_ACCOUNT` (Workload Identity Federation).
   Pull requests run `fmt` and `validate` without cloud credentials.
5. Run `terraform apply` yourself when you are satisfied. The generated CI never applies.
6. To upgrade the module, change `?ref=` in `main.tf` and review the plan.

## Part 4: Configuration reference

| Environment variable        | Purpose                                               | Default                             |
| --------------------------- | ----------------------------------------------------- | ----------------------------------- |
| `GITHUB_TOKEN`              | Token used by `create_repo`                           | none (required for creation)        |
| `TFSCAFFOLD_CACHE`          | Where module checkouts are cached                     | system temp dir `/tfscaffold-cache` |
| `TFSCAFFOLD_LOCAL_BIGQUERY` | Use a local checkout instead of cloning (offline/dev) | unset                               |

To support another module, add it to `MODULES` in `src/tfscaffold/catalog.py` (and, for extra checks,
`RULES` in `src/tfscaffold/validate.py`).

## Troubleshooting

| Symptom                                                           | Cause and fix                                                                                                                            |
| ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Server fails to start with `No module named 'mcp.server.fastmcp'` | `mcp` 2.x installed. Run `.venv/bin/pip install -e ".[dev]"` again (the project pins `mcp<2`)                                            |
| Client shows no tools                                             | Wrong command path (must be absolute) or client not restarted                                                                            |
| `git clone ... failed` / unpublished ref                          | The tag does not exist or there is no network. Use a published tag from `list_modules`                                                   |
| `GITHUB_TOKEN is not set`                                         | Add it to the `env` of the MCP server config, then restart the client                                                                    |
| `POST ... -> 403/404` on create                                   | Token lacks permissions or owner is wrong (needs rights to create repos for that owner)                                                  |
| `repository ... already exists`                                   | The server never overwrites. Change `team`/`env` or delete the repo                                                                      |
| A stale spec after a module tag was updated                       | Delete `$TFSCAFFOLD_CACHE`. Use release tags and avoid retargeting published tags because generated repositories reference the tag name. |
