# Changelog

## v1.3.2

- Expand MCP onboarding with setup guidance for Gemini CLI, Antigravity, and Cursor, plus a new MCP basics guide.

## v1.3.1

- Document Gemini CLI setup and token-scope safeguards for the Terraform module scaffolder.

## v1.3.0

- Run authenticated Terraform plans only after changes reach `main`; pull requests validate without cloud credentials.
- Reject remote module refs that are not published tags.

## v1.2.0

- Added the `terraform-module-consumer` skill, which guides an agent through creating a new GitHub repository that references a pinned core Terraform module.
- Added the `tf-module-scaffolder` MCP server (`mcp/tf-module-scaffolder/`) that reads a module's inputs at a given tag, validates a request, previews the generated files, and creates a `tf-<team>-<module>-<env>` repo. The first supported module is `tf-bigquery-module`.
- Generated repositories include Terraform configuration pinned to a module tag, a GCS backend, a README, and a CI workflow that runs format, validate, and plan (never apply).
- Access settings accept only Google Groups and Service Accounts.

## v1.1.1

- Release notes now include descriptions from pull requests merged since the previous release.

## v1.1.0

- Added a changelog skill for generating release notes from recent commits.
- Made the skill available through `./install.sh --skill changelog`.

## v1.0.0

- Added two portable Agent Skills: `skill-creator` and `terraform-module-creator`.
- Added an automated skill validator and 10-point QA rubric.
- Added evaluation suites for trigger accuracy and functional behavior.
- Added a multi-platform skill installer with dry-run and uninstall support.
- Added repository guidance for Copilot, Claude, and agent-compatible assistants.