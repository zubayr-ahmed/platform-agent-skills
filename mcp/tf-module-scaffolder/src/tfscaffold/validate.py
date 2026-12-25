"""Validation of a scaffold request against the module spec and module-specific rules."""
from __future__ import annotations

import re
from typing import Any

from .catalog import ModuleSpec

SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{0,30}[a-z0-9]$")
PROJECT_RE = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]$")
BUCKET_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,220}[a-z0-9]$")
DEFAULT_ROLES = {"ADMIN", "WRITE", "READ"}


def _split_args(s: str) -> str:
    return s[s.index("(") + 1 : s.rindex(")")]


def check_type(t: str, v: Any, path: str) -> list[str]:
    """Check value v against a Terraform type constraint string."""
    t = t.strip()
    if t == "any":
        return []
    if t == "string":
        return [] if isinstance(v, str) else [f"{path}: expected string"]
    if t == "number":
        ok = isinstance(v, (int, float)) and not isinstance(v, bool)
        return [] if ok else [f"{path}: expected number"]
    if t == "bool":
        return [] if isinstance(v, bool) else [f"{path}: expected bool"]
    if t.startswith(("list(", "set(")):
        if not isinstance(v, list):
            return [f"{path}: expected list"]
        return [e for i, x in enumerate(v) for e in check_type(_split_args(t), x, f"{path}[{i}]")]
    if t.startswith("map("):
        if not isinstance(v, dict):
            return [f"{path}: expected map"]
        return [e for k, x in v.items() for e in check_type(_split_args(t), x, f"{path}.{k}")]
    return []  # unsupported constraint (e.g. object): defer to terraform validate


def _dataset_rules(inst: dict[str, Any], p: str) -> list[str]:
    """Python mirror of modules/dataset validations (terraform validate stays authoritative)."""
    e: list[str] = []
    did = inst.get("dataset_id")
    if isinstance(did, str) and not re.fullmatch(r"[A-Za-z0-9_]{1,1024}", did):
        e.append(f"{p}.dataset_id: only letters, numbers and underscores")
    loc = inst.get("location")
    if isinstance(loc, str) and not loc.strip():
        e.append(f"{p}.location: must be non-empty")
    v = inst.get("default_table_expiration_ms")
    if isinstance(v, (int, float)) and v < 3600000:
        e.append(f"{p}.default_table_expiration_ms: must be >= 3600000")
    v = inst.get("default_partition_expiration_ms")
    if isinstance(v, (int, float)) and v < 0:
        e.append(f"{p}.default_partition_expiration_ms: must be >= 0")
    labels = inst.get("labels")
    if isinstance(labels, dict):
        for k, val in labels.items():
            if not re.fullmatch(r"[a-z][a-z0-9_-]{0,62}", str(k)) or not isinstance(val, str) \
                    or len(val) > 63 or not re.fullmatch(r"[a-z0-9_-]*", val):
                e.append(f"{p}.labels[{k}]: lowercase letters/digits/_/- only (max 63)")
    pol = inst.get("deletion_policy", "DELETE")
    if isinstance(pol, str) and pol.upper() not in {"DELETE", "ABANDON", "PREVENT"}:
        e.append(f"{p}.deletion_policy: must be DELETE, ABANDON or PREVENT")
    if inst.get("delete_contents_on_destroy") is True and str(pol).upper() == "PREVENT":
        e.append(f"{p}: delete_contents_on_destroy and deletion_policy=PREVENT conflict")
    kms = inst.get("kms_key_name")
    if isinstance(kms, str) and not re.fullmatch(
        r"projects/[a-z][a-z0-9-]{4,28}[a-z0-9]/locations/[A-Za-z0-9-]+/keyRings/[A-Za-z0-9_-]+/cryptoKeys/[A-Za-z0-9_-]+", kms
    ):
        e.append(f"{p}.kms_key_name: must be a full CryptoKey resource ID")
    roles = set(DEFAULT_ROLES)
    crm = inst.get("custom_role_map")
    if isinstance(crm, dict):
        for k, val in crm.items():
            if not isinstance(val, str) or not re.fullmatch(
                r"(roles/|projects/[^/]+/roles/|organizations/[^/]+/roles/)[A-Za-z0-9._-]+", val
            ):
                e.append(f"{p}.custom_role_map[{k}]: invalid IAM role ID")
            roles.add(str(k).upper())
    acc = inst.get("access")
    if isinstance(acc, list):
        for i, entry in enumerate(acc):
            if not isinstance(entry, dict):
                continue
            for role_key, members in entry.items():
                if str(role_key).upper() not in roles:
                    e.append(f"{p}.access[{i}].{role_key}: unknown role key (ADMIN/WRITE/READ or custom_role_map)")
                for m in members if isinstance(members, list) else []:
                    if not isinstance(m, str) or m.startswith(("user:", "domain:")) \
                            or m in ("allUsers", "allAuthenticatedUsers") \
                            or not re.fullmatch(r"(group:|serviceAccount:)?[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", m):
                        e.append(f"{p}.access[{i}].{role_key}: '{m}' must be a Google Group or Service Account email")
    return e


RULES = {"dataset": _dataset_rules}


def validate_config(spec: ModuleSpec, config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("team", "env"):
        if not isinstance(config.get(key), str) or not SLUG_RE.match(config[key]):
            errors.append(f"{key}: required, lowercase slug (letters/digits/hyphens, 2-32 chars)")
    pid = config.get("project_id")
    if not isinstance(pid, str) or not PROJECT_RE.match(pid):
        errors.append("project_id: required, valid GCP project ID")
    bucket = config.get("state_bucket")
    if bucket is not None and (not isinstance(bucket, str) or not BUCKET_RE.match(bucket)):
        errors.append("state_bucket: invalid GCS bucket name")
    resources = config.get("resources")
    if not isinstance(resources, dict) or not resources:
        errors.append("resources: required, e.g. {\"dataset\": [{...}]}")
        return errors
    for sub, instances in resources.items():
        if sub not in spec.submodules:
            errors.append(f"resources.{sub}: unknown submodule (available: {', '.join(spec.submodules)})")
            continue
        if not isinstance(instances, list) or not instances:
            errors.append(f"resources.{sub}: expected non-empty list of instances")
            continue
        vars_ = {v.name: v for v in spec.submodules[sub].variables}
        for i, inst in enumerate(instances):
            p = f"resources.{sub}[{i}]"
            if not isinstance(inst, dict):
                errors.append(f"{p}: expected object")
                continue
            for k in inst:
                if k not in vars_:
                    errors.append(f"{p}.{k}: unknown variable")
            for v in vars_.values():
                if v.name == "project_id":
                    continue  # inherited from top-level project_id unless overridden
                if v.required and v.name not in inst:
                    errors.append(f"{p}.{v.name}: required ({v.description})")
                if v.name in inst and inst[v.name] is not None:
                    errors += check_type(v.type, inst[v.name], f"{p}.{v.name}")
            if "project_id" in inst and not (isinstance(inst["project_id"], str) and PROJECT_RE.match(inst["project_id"])):
                errors.append(f"{p}.project_id: invalid GCP project ID")
            if sub in RULES:
                errors += RULES[sub](inst, p)
        ids = [i.get("dataset_id") for i in instances if isinstance(i, dict)] if sub == "dataset" else []
        dup = {x for x in ids if ids.count(x) > 1}
        if dup:
            errors.append(f"resources.{sub}: duplicate dataset_id {sorted(dup)}")
    return errors
