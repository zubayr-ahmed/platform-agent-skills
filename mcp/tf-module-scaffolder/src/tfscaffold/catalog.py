"""Module catalog: discovers a Terraform module's submodules, inputs and outputs at a pinned ref."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .hclparse import Output, Variable, parse_outputs, parse_variables

# Registry of supported core modules. Add entries here to serve other modules.
MODULES: dict[str, dict[str, str]] = {
    "bigquery": {
        "repo": "https://github.com/zubayr-ahmed/tf-bigquery-module.git",
        "description": "BigQuery datasets (and IAM via group/service-account-only access).",
    },
}

CACHE_DIR = Path(os.environ.get("TFSCAFFOLD_CACHE", Path(tempfile.gettempdir()) / "tfscaffold-cache"))
_REF_RE = re.compile(r"^[A-Za-z0-9._/-]{1,100}$")


class CatalogError(Exception):
    pass


@dataclass
class SubmoduleSpec:
    name: str
    variables: list[Variable]
    outputs: list[Output]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "variables": [v.to_dict() for v in self.variables],
            "outputs": [o.to_dict() for o in self.outputs],
        }


@dataclass
class ModuleSpec:
    module: str
    repo: str
    ref: str
    submodules: dict[str, SubmoduleSpec] = field(default_factory=dict)

    def source(self, submodule: str) -> str:
        return f"git::{self.repo}//modules/{submodule}?ref={self.ref}"

    def to_dict(self) -> dict:
        return {
            "module": self.module,
            "repo": self.repo,
            "ref": self.ref,
            "submodules": {k: v.to_dict() for k, v in self.submodules.items()},
        }


def _git(*args: str, cwd: Path | None = None) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise CatalogError(f"git failed: {e}") from e
    if r.returncode != 0:
        raise CatalogError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def _registry(module: str) -> dict[str, str]:
    if module not in MODULES:
        raise CatalogError(f"unknown module '{module}'. Known: {', '.join(sorted(MODULES))}")
    return MODULES[module]


def list_tags(module: str) -> list[str]:
    """Tags published on the module repo, newest-sorted by version where possible."""
    out = _git("ls-remote", "--tags", "--refs", _registry(module)["repo"])
    tags = [line.split("refs/tags/", 1)[1] for line in out.splitlines() if "refs/tags/" in line]
    return sorted(tags, key=lambda t: [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-v]", t)])


def _checkout(module: str, ref: str) -> Path:
    """Return a local path of the module at ref (env override for tests/offline)."""
    override = os.environ.get(f"TFSCAFFOLD_LOCAL_{module.upper()}")
    if override:
        return Path(override)
    if not _REF_RE.fullmatch(ref) or ref.startswith("-"):
        raise CatalogError(f"invalid ref '{ref}'")
    if ref not in list_tags(module):
        raise CatalogError(f"ref '{ref}' is not a published tag for module '{module}'")
    dest = CACHE_DIR / module / ref.replace("/", "_")
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            _git("clone", "--depth", "1", "--branch", ref, _registry(module)["repo"], str(dest))
        except CatalogError:
            shutil.rmtree(dest, ignore_errors=True)
            raise
    return dest


def load_spec(module: str, ref: str) -> ModuleSpec:
    reg = _registry(module)
    root = _checkout(module, ref)
    spec = ModuleSpec(module=module, repo=reg["repo"], ref=ref)
    mods = root / "modules"
    if not mods.is_dir():
        raise CatalogError(f"{module}@{ref} has no modules/ directory")
    for d in sorted(p for p in mods.iterdir() if (p / "variables.tf").is_file()):
        outs = []
        for name in ("outputs.tf", "output.tf"):
            if (d / name).is_file():
                outs = parse_outputs((d / name).read_text())
        spec.submodules[d.name] = SubmoduleSpec(
            d.name, parse_variables((d / "variables.tf").read_text()), outs
        )
    if not spec.submodules:
        raise CatalogError(f"{module}@{ref} has no submodules with variables.tf")
    return spec


def read_examples(module: str, ref: str) -> dict[str, str]:
    root = _checkout(module, ref) / "examples"
    if not root.is_dir():
        return {}
    return {p.name: (p / "main.tf").read_text() for p in sorted(root.iterdir()) if (p / "main.tf").is_file()}
