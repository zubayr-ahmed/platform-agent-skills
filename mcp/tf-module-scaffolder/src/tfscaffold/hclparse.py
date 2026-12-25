"""Minimal HCL block/attribute extraction for module ``variables.tf`` / ``output.tf``.

Not a full HCL parser: it brace-matches blocks (respecting quoted strings) and pulls
the few attributes the scaffolder needs (description, type, default presence).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Variable:
    name: str
    type: str
    description: str
    required: bool
    default: str | None
    validations: list[str] = field(default_factory=list)  # error_message strings

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "description": self.description,
            "required": self.required,
            "default": self.default,
            "validation_messages": self.validations,
        }


@dataclass
class Output:
    name: str
    description: str

    def to_dict(self) -> dict:
        return {"name": self.name, "description": self.description}


def _skip_string(text: str, i: int) -> int:
    """Return index just past the quoted string starting at text[i] == '"'."""
    i += 1
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == '"':
            return i + 1
        i += 1
    return i


def _match_brace(text: str, open_idx: int) -> int:
    """Index of the '}' matching the '{' at open_idx."""
    depth = 0
    i = open_idx
    while i < len(text):
        c = text[i]
        if c == '"':
            i = _skip_string(text, i)
            continue
        if c == "#" or text.startswith("//", i):
            i = text.find("\n", i)
            if i == -1:
                break
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced braces")


def blocks(text: str, kind: str) -> list[tuple[str, str]]:
    """Return [(label, body)] for every top-level ``kind "label" { ... }`` block."""
    out = []
    for m in re.finditer(rf'^{kind}\s+"([^"]+)"\s*\{{', text, re.M):
        open_idx = m.end() - 1
        close = _match_brace(text, open_idx)
        out.append((m.group(1), text[open_idx + 1 : close]))
    return out


def _strip_nested(body: str) -> tuple[str, list[str]]:
    """Remove nested ``validation { }`` blocks; return (rest, validation bodies)."""
    rest, vals, pos = [], [], 0
    for m in re.finditer(r"^\s*validation\s*\{", body, re.M):
        if m.start() < pos:
            continue
        close = _match_brace(body, m.end() - 1)
        rest.append(body[pos : m.start()])
        vals.append(body[m.end() : close])
        pos = close + 1
    rest.append(body[pos:])
    return "".join(rest), vals


def _attr(body: str, name: str) -> str | None:
    """Value expression of top-level attribute ``name`` (balanced to end of expr)."""
    m = re.search(rf"^\s*{name}\s*=\s*", body, re.M)
    if not m:
        return None
    i, depth, start = m.end(), 0, m.end()
    while i < len(body):
        c = body[i]
        if c == '"':
            i = _skip_string(body, i)
            continue
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth -= 1
        elif c == "\n" and depth <= 0:
            break
        i += 1
    return body[start:i].strip()


def _unquote(expr: str | None) -> str:
    if expr and len(expr) >= 2 and expr[0] == '"' and expr[-1] == '"':
        return expr[1:-1].replace('\\"', '"')
    return expr or ""


def parse_variables(text: str) -> list[Variable]:
    result = []
    for name, body in blocks(text, "variable"):
        rest, vals = _strip_nested(body)
        default = _attr(rest, "default")
        msgs = [_unquote(_attr(v, "error_message")) for v in vals]
        result.append(
            Variable(
                name=name,
                type=_attr(rest, "type") or "any",
                description=_unquote(_attr(rest, "description")),
                required=default is None,
                default=default,
                validations=[m for m in msgs if m],
            )
        )
    return result


def parse_outputs(text: str) -> list[Output]:
    return [
        Output(name, _unquote(_attr(body, "description")))
        for name, body in blocks(text, "output")
    ]
