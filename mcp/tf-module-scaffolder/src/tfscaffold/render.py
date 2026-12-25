"""Render the files of a consumer repository (no credentials are ever written)."""
from __future__ import annotations

import json
import re
from typing import Any

from .catalog import ModuleSpec

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")


class Raw(str):
    """An HCL expression emitted verbatim (e.g. ``var.project_id``)."""


def hcl(v: Any, indent: int = 0) -> str:
    """Serialize a JSON-like value as an HCL expression (terraform fmt style)."""
    pad = "  " * indent
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, Raw):
        return str(v)
    if isinstance(v, str):
        return json.dumps(v).replace("${", "$${").replace("%{", "%%{")
    if isinstance(v, list):
        if all(isinstance(x, (str, int, float, bool)) for x in v):
            return "[" + ", ".join(hcl(x) for x in v) + "]"
        inner = "".join(f"{pad}  {hcl(x, indent + 1)},\n" for x in v)
        return f"[\n{inner}{pad}]"
    if isinstance(v, dict):
        return "{\n" + attrs(v, indent + 1) + f"{pad}}}"
    raise TypeError(f"unsupported value {v!r}")


def attrs(d: dict[str, Any], indent: int) -> str:
    """Attribute lines; ``=`` aligned across consecutive single-line entries like terraform fmt."""
    pad = "  " * indent
    items = [(k, hcl(val, indent)) for k, val in d.items() if val is not None]
    out, group = [], []

    def flush():
        w = max((len(k if _IDENT.match(k) else json.dumps(k)) for k, _ in group), default=0)
        for k, val in group:
            key = k if _IDENT.match(k) else json.dumps(k)
            out.append(f"{pad}{key.ljust(w)} = {val}\n")
        group.clear()

    for k, val in items:
        if "\n" in val:  # multi-line value breaks the alignment group
            flush()
            out.append(f"{pad}{k if _IDENT.match(k) else json.dumps(k)} = {val}\n")
        else:
            group.append((k, val))
    flush()
    return "".join(out)


def _label(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def repo_name(team: str, env: str, module: str) -> str:
    return f"tf-{team}-{module}-{env}"


def render_repo(spec: ModuleSpec, config: dict[str, Any]) -> dict[str, str]:
    team, env, pid = config["team"], config["env"], config["project_id"]
    region = config.get("region", "us-central1")
    bucket = config.get("state_bucket", "REPLACE_ME_TFSTATE_BUCKET")
    prefix = config.get("state_prefix", f"{spec.module}/{team}/{env}")
    name = repo_name(team, env, spec.module)

    blocks, outputs, summary = [], [], []
    for sub, instances in config["resources"].items():
        out_names = {o.name for o in spec.submodules[sub].outputs}
        for inst in instances:
            ident = inst.get("dataset_id") or inst.get("name") or f"{sub}_{len(summary)}"
            lbl = f"{sub}_{_label(str(ident))}"
            pid_expr = hcl(inst["project_id"]) if inst.get("project_id") else "var.project_id"
            body = {"source": spec.source(sub), "project_id": Raw(pid_expr)}
            body.update({k: v for k, v in inst.items() if k != "project_id"})
            text = f'module "{lbl}" {{\n' + attrs(body, 1) + "}\n"
            blocks.append(text)
            for o in sorted(out_names & {"dataset_id", "self_link"}):
                outputs.append(f'output "{lbl}_{o}" {{\n  value = module.{lbl}.{o}\n}}\n')
            summary.append(f"| `{sub}` | `{ident}` | `{lbl}` |")

    main = "\n".join(blocks)
    files = {
        "main.tf": main,
        "versions.tf": 'terraform {\n  required_version = ">= 1.5.0"\n\n  required_providers {\n    google = {\n      source  = "hashicorp/google"\n      version = ">= 5.2.0"\n    }\n  }\n}\n',
        "providers.tf": 'provider "google" {\n  project = var.project_id\n  region  = var.region\n}\n',
        "backend.tf": f'terraform {{\n  backend "gcs" {{\n    bucket = {hcl(bucket)}\n    prefix = {hcl(prefix)}\n  }}\n}}\n',
        "variables.tf": 'variable "project_id" {\n  description = "GCP project ID that owns the resources."\n  type        = string\n}\n\nvariable "region" {\n  description = "Default provider region."\n  type        = string\n  default     = "us-central1"\n}\n',
        "terraform.tfvars": f"project_id = {hcl(pid)}\nregion     = {hcl(region)}\n",
        "outputs.tf": "\n".join(outputs) or "# No outputs.\n",
        ".gitignore": ".terraform/\n*.tfstate\n*.tfstate.*\ncrash.log\n*.tfplan\noverride.tf\noverride.tf.json\n*_override.tf\n*_override.tf.json\n",
        ".github/workflows/terraform.yml": _workflow(),
        "README.md": _readme(spec, name, team, env, pid, bucket, prefix, summary),
    }
    return {k: v for k, v in files.items()}


def warnings(config: dict[str, Any]) -> list[str]:
    w = []
    if "state_bucket" not in config:
        w.append("state_bucket not provided: backend.tf uses placeholder REPLACE_ME_TFSTATE_BUCKET; set it before `terraform init`.")
    return w


def _workflow() -> str:
    return """name: terraform

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform fmt -check -recursive
      - run: terraform init -backend=false
      - run: terraform validate

  plan:
    # Requires repo variables GCP_WORKLOAD_IDENTITY_PROVIDER and GCP_SERVICE_ACCOUNT.
    if: github.event_name == 'push' && vars.GCP_WORKLOAD_IDENTITY_PROVIDER != ''
    needs: validate
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: ${{ vars.GCP_WORKLOAD_IDENTITY_PROVIDER }}
          service_account: ${{ vars.GCP_SERVICE_ACCOUNT }}
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
      - run: terraform plan -input=false -lock=false
"""


def _readme(spec, name, team, env, pid, bucket, prefix, summary) -> str:
    rows = "\n".join(summary)
    return f"""# {name}

Terraform consumer repository for team `{team}` / environment `{env}`, generated by
`tf-module-scaffolder`. Resources come from the core module
[`{spec.repo.removesuffix('.git')}`]({spec.repo.removesuffix('.git')}) pinned at `{spec.ref}`.

| Item | Value |
| --- | --- |
| GCP project | `{pid}` |
| State bucket / prefix | `{bucket}` / `{prefix}` |
| Module ref | `{spec.ref}` |

## Resources

| Submodule | ID | Terraform label |
| --- | --- | --- |
{rows}

## Usage

```bash
terraform init
terraform plan
```

`terraform apply` is intentionally not automated. Bump the `?ref=` in `main.tf` to upgrade the module.

## CI

`.github/workflows/terraform.yml` runs fmt/validate on every PR and `plan` when the repo variables
`GCP_WORKLOAD_IDENTITY_PROVIDER` and `GCP_SERVICE_ACCOUNT` are set (Workload Identity Federation, no keys).
"""
