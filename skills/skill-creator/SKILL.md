---
name: skill-creator
description: >
  Creates a complete, reusable SKILL.md based on any workflow, completed session, or new idea. Trigger this when the user asks to create, assemble, build, or save a "skill"—even if they don't explicitly use the word "skill." Triggers include: "create a skill," "turn this into a skill," "I want to automate this process," "save what you just did as a skill," "make a skill for...", "how do I create a skill for...", "/create-skill," "turn this session into a skill," or "I want to repeat this automatically." Also activate this at the end of long sessions when the user asks to capture what has been accomplished. DO NOT use this for executing existing skills, creating other types of files, refactoring code, or any tasks unrelated to building new skills.
license: MIT
metadata:
  version: "1.0.0"
  spec: "https://agentskills.io/specification"
---

# Skill: skill-creator

Creates a complete, production-ready `SKILL.md` compliant with the [Agent Skills Specification](https://agentskills.io/specification) from existing workflows, completed sessions, or new ideas. It guides structure extraction, runs a 10-point automated QA check, scans for exposed credentials or PII, and outputs the skill ready to be saved to your platform's skills directory (with optional version control backup).

---

## Before You Begin

This skill requires:
- An AI assistant or agent environment that supports markdown-based skills or system prompts
- A designated directory or storage location for saving your skills (e.g., `./skills/` — see `references/platform-paths.md` for platform defaults)
- **Optional:** A version control system (such as Git) for backing up skills
- **Optional:** A secrets manager or environment variable store for securing credentials

---

## Mode Detection

Before taking any action, identify the appropriate mode based on the current context:

| Condition | Mode |
| --- | --- |
| Invoked without input AND there is a history of tasks performed during the session | **Mode 1: Session Capture** |
| Input contains numbered steps, action bullets, or words like "first/then/if/when" | **Mode 2: Workflow Analysis** |
| Input is a vague description, idea, or intention without defined steps | **Mode 3: Interview** |
| Ambiguous | Ask: "Would you like to capture what we did in this session, analyze a workflow you've provided, or create something new from scratch?" |

---

## Mode 1: Session Capture

**When:** Invoked without specific input following the completion of a task within the same session.

1. Review the entire history of the current conversation.
2. Extract three layers:
   - **Main flow:** all actions performed in sequential order, stripped of one-off detours and dead ends.
   - **Decision points:** identified conditionals (e.g., "IF login has expired -> renew session before proceeding").
   - **Edge cases:** errors that occurred during the session and how they were resolved.
3. Parameterize any session-specific values (file paths, repo names, IDs, dates) into reusable placeholders (e.g., `<project_dir>`, `<target_branch>`).
4. Draft the `SKILL.md` file following `references/skill-anatomy.md` (and `assets/SKILL.template.md`).
5. Present the draft summary: "I've identified these steps. Is this correct? I can adjust any step before we proceed."
6. Await user confirmation or corrections.
7. Upon confirmation, proceed to **Automated QA**.

---

## Mode 2: Workflow Analysis

**When:** The user provides text containing steps, notes, SOPs, or a described process.

1. Parse the process structure within the provided text.
2. Extract:
   - Sequential actions -> **Workflow** section (one atomic action per step).
   - Conditionals ("if", "when", "unless", "otherwise") -> explicit **Decision Points** within the Workflow.
   - Mentioned failure scenarios or caveats -> **Edge Cases** section.
   - Tools, CLIs, or environment requirements -> **Before You Begin** section.
3. IF any critical step, input, or output is ambiguous -> ask a maximum of 2 clarifying questions before drafting.
4. Draft the `SKILL.md` file following `references/skill-anatomy.md` (and `assets/SKILL.template.md`).
5. Proceed to **Automated QA**.

---

## Mode 3: Interview

**When:** The user describes an idea without a defined process structure.

### Phase 1 — Task Definition
1. Ask: "What does this skill do? Describe the specific input and output."
2. IF the response is vague (e.g., "it helps with emails") -> ask: "Could you provide a concrete example? What exactly goes in, and what comes out?"
3. Confirm in one sentence: "So, this skill takes [X] and produces [Y]. Is that correct?"
4. Do not proceed until you have explicit confirmation.

### Phase 2 — Triggers
1. Ask: "What are 5 different ways you might type a request to activate this skill?"
2. Suggest 3-5 additional natural phrases the user likely hasn't mentioned.
3. Ask: "What should NOT trigger this skill? Which similar—but distinct—requests should it ignore?"

### Phase 3 — Quality Standard
1. Ask: "What does a perfect output look like? If possible, provide a real-world example."
2. Ask: "What does a failed output look like? What would you prefer not to see?"
3. Ask: "What is the most 'broken' or incomplete input this skill might receive? How should it respond?"

### Phase 4 — Confirm Brief
Compile and present:

```text
Suggested name: [kebab-case]
Purpose: [1 sentence]
Triggers: [list]
Negative boundaries: [list]
Input: [description]
Output: [description]
Edge cases: [list]
```

1. Ask: "Is this correct? I can adjust any field before generating."
2. Once confirmed, generate `SKILL.md` using `references/skill-anatomy.md` (and `assets/SKILL.template.md`) and proceed to **Automated QA**.

---

## Automated QA

Perform ALL 10 checks before displaying the generated `SKILL.md`. Do not skip any. See `references/qa-rubric.md` for detailed pass/fail criteria.

- [ ] 1. **Name in kebab-case?** Lowercase letters, digits, and hyphens only (no spaces, underscores, or uppercase letters; matches directory name).
- [ ] 2. **Description complete?** 50+ words, written in third person, includes 5+ distinct trigger phrases, and states explicit negative boundaries ("DO NOT use this for...").
- [ ] 3. **Atomic workflow steps?** Each numbered step in the Workflow represents a single, concrete action rather than bundled multi-step paragraphs.
- [ ] 4. **Explicit decision points?** Every conditional branch uses clear `IF <condition> -> <action>` logic with no ambiguous hand-waving.
- [ ] 5. **Edge cases covered?** At least 3 realistic failure, empty-input, or recovery scenarios are documented with concrete handling instructions.
- [ ] 6. **Zero exposed secrets or PII?** No API keys, tokens, passwords, private keys, internal URLs, or personal emails appear anywhere in the draft (verify against `references/secret-patterns.md`). Replace any found values with `<ENV_VAR>` or `<placeholder>` references.
- [ ] 7. **Prerequisites declared?** Required tools, permissions, environment variables, or files are listed upfront in **Before You Begin**.
- [ ] 8. **Clear output & quality criteria?** The expected output format, structure, or verification step is explicitly specified.
- [ ] 9. **Progressive disclosure & conciseness?** `SKILL.md` stays focused and under 500 lines; bulky templates, schemas, or lookup tables are moved into `references/` or `assets/`.
- [ ] 10. **Valid internal links?** Every referenced file (`references/...`, `scripts/...`, `assets/...`) either exists or is explicitly flagged to be created alongside `SKILL.md`.

IF any check fails -> fix the draft immediately and re-run the failed checks before presenting the output.

When shell access is available, also run `scripts/validate-skill.sh <path/to/SKILL.md>` to mechanically verify frontmatter, naming, word count, line budget, links, and secret patterns.

---

## Delivery & Saving

After all 10 QA checks pass:

1. Present the complete `SKILL.md` (and any companion `references/` or `scripts/` files if needed).
2. Summarize the QA results briefly (e.g., "All 10 QA checks passed; 0 credential patterns detected").
3. Offer to save the skill to the appropriate skills directory (consult `references/platform-paths.md` if the user hasn't specified one).
4. IF the target directory is inside a Git repository -> offer to stage/commit the new skill as a backup (do not push unless explicitly asked).
5. Suggest 2-3 sample prompts (1 positive trigger, 1 edge case, 1 negative boundary) the user can try immediately to verify the new skill behaves as expected.

---

## Edge Cases

- **Mode 1 invoked with no prior task history:** Inform the user there is no completed workflow in the current session to capture, and offer to switch to Mode 2 (paste a workflow) or Mode 3 (guided interview).
- **User input contains credentials or secrets:** Immediately redact them from the generated skill, replace them with environment variable placeholders (e.g., `$API_KEY`), and warn the user not to commit raw secrets.
- **Scope is too broad (multiple unrelated workflows):** Recommend splitting into smaller, single-purpose skills and ask which one to build first.
- **Updating an existing skill:** If the user asks to modify an existing `SKILL.md` rather than create a new one, read the existing file first, preserve working triggers/structure, apply targeted edits, and still run all 10 QA checks.
- **User skips Interview questions:** Fill sensible defaults marked `[CONFIRM]` in the Phase 4 brief so the user can review and approve them before generation.
