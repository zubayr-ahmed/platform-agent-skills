# Automated QA Rubric (10-Point Checklist)

Use this rubric during the **Automated QA** phase of `skill-creator`. Every check must pass before presenting or saving the generated `SKILL.md`.

---

## Check 1 — Kebab-Case Name
- **Pass:** `name` matches `^[a-z0-9]+(-[a-z0-9]+)*$` and is <= 64 chars (e.g., `pr-review-checklist`).
- **Fail:** `PR_Review`, `My Skill`, `skill_creator`, `-bad-name-`.

## Check 2 — Complete Description
- **Pass:** >= 50 words, third-person voice, >= 5 distinct trigger phrases, and an explicit negative boundary clause (`DO NOT use this for...` or `Do not use for...`).
- **Fail:** "Helps with git commits." (too short, no triggers, no negative boundaries) or "I will help you..." (first person).

## Check 3 — Atomic Workflow Steps
- **Pass:** Each numbered step performs one clear action (e.g., "1. Run `git diff --staged` to inspect pending changes.").
- **Fail:** "1. Check git diff, write a changelog, bump package.json, tag the release, and push to origin."

## Check 4 — Explicit Decision Points
- **Pass:** Branches are written as explicit conditionals: `IF tests fail -> stop and report failing test names before committing.`
- **Fail:** "Handle errors appropriately" or "Check if anything looks wrong."

## Check 5 — Edge Cases Covered
- **Pass:** At least 3 concrete edge cases with actionable recovery instructions (e.g., empty input, missing dependency, conflicting state).
- **Fail:** No Edge Cases section, or generic advice like "Ask the user if stuck."

## Check 6 — Zero Exposed Secrets or PII
- **Pass:** No API keys, bearer tokens, private keys, passwords, database URLs with credentials, internal hostnames, or personal emails/phone numbers. Uses placeholders like `$OPENAI_API_KEY` or `<user_email>`.
- **Fail:** Any literal token (`sk-...`, `ghp_...`, `AKIA...`), hardcoded password, or real user email. See `references/secret-patterns.md`.

## Check 7 — Prerequisites Declared
- **Pass:** **Before You Begin** lists required tools, permissions, environment variables, and optional dependencies.
- **Fail:** Workflow suddenly invokes `jq`, `gh`, or `$SLACK_TOKEN` without mentioning them upfront.

## Check 8 — Clear Output & Quality Criteria
- **Pass:** Defines expected output structure/format and explicit pass/fail quality standards or verification steps.
- **Fail:** Ends with "Output the result" without specifying structure or expectations.

## Check 9 — Progressive Disclosure & Conciseness
- **Pass:** `SKILL.md` is <= 500 lines; large schemas, rubrics, or lookup tables are split into `references/` or `assets/`.
- **Fail:** Monolithic 900-line `SKILL.md` embedding raw templates and exhaustive lookup tables inline.

## Check 10 — Valid Internal Links
- **Pass:** Every relative path mentioned in `SKILL.md` (`references/...`, `scripts/...`, `assets/...`) exists on disk or is explicitly scheduled for creation in the same output.
- **Fail:** References `references/template.md` when no such file exists or is planned.
