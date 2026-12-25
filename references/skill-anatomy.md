# Skill Anatomy Reference

This guide defines the standard structure for a portable, high-reliability `SKILL.md` file compatible with modern agent skill loaders (Agent Skills open specification, Antigravity, Claude Code, Codex, Cursor).

---

## 1. Directory Layout

Every skill lives in its own kebab-case directory whose name matches the `name:` field in frontmatter:

```text
<skill-name>/
├── SKILL.md              # Required: frontmatter + concise instructions (< 500 lines)
├── references/           # Optional: detailed docs, rubrics, schemas loaded on demand
├── scripts/              # Optional: deterministic helper/validation scripts
├── assets/               # Optional: templates, boilerplate, static files
└── evals/                # Optional: test cases & grading rubrics
```

---

## 2. YAML Frontmatter (Required)

```yaml
---
name: my-skill-name
description: >
  Third-person summary of what the skill accomplishes and when the agent should
  load it. Include at least 5 natural trigger phrases users actually say.
  End with explicit negative boundaries: DO NOT use this for X, Y, or Z.
---
```

### Naming Rules
- Lowercase ASCII letters, digits, and hyphens only (`^[a-z0-9]+(-[a-z0-9]+)*$`).
- Maximum 64 characters.
- No spaces, underscores, uppercase letters, or leading/trailing hyphens.
- Prefer action-oriented names (`release-notes-writer`, `sql-query-reviewer`, `skill-creator`).

### Description Rules
- **Length:** 50+ words (recommended 60–140 words; keep under 1024 characters).
- **Voice:** Third person ("Creates...", "Analyzes...", "Migrates..."), never first person ("I help you...").
- **Triggers:** Include 5+ varied phrasings users might type, including indirect phrasing.
- **Negative boundaries:** Explicitly state 2–4 adjacent tasks that must NOT trigger the skill (`DO NOT use this for...`).

---

## 3. Core Markdown Sections

### Title & Overview
- `# Skill: <name>` followed by 1–2 sentences summarizing what goes in, what comes out, and any safety/QA guarantees.

### Before You Begin
- List required CLIs, APIs, permissions, files, or environment variables.
- Clearly distinguish required items from `**Optional:**` items.

### Workflow
- Numbered sequential steps.
- **One atomic action per step.** Avoid packing 3–4 operations into a single bullet.
- **Explicit decision points:** Use `IF <condition> -> <action>` so branches are unambiguous.
- **Parameterization:** Never hardcode user-specific paths, repo names, or IDs; use `<placeholder>` tokens.

### Quality Standard (or Output Format)
- Define what a "good" output looks like (format, required fields, tone, constraints).
- List explicit anti-patterns to avoid.

### Edge Cases
- Document at least 3 realistic failure modes:
  1. Missing, empty, or malformed input.
  2. Missing prerequisite or external tool failure.
  3. Ambiguous or out-of-scope user request.

---

## 4. Progressive Disclosure

Keep `SKILL.md` lean and scannable (**under 500 lines**):
- Put core triggers, workflow steps, decision points, and essential guardrails in `SKILL.md`.
- Move long reference tables, JSON schemas, regex catalogs, or multi-page examples into `references/<topic>.md` and link them by relative path.
- Move deterministic checks or repetitive shell logic into `scripts/<tool>.sh` so the agent executes rather than improvises.
