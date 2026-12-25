# skill-creator

A portable, reusable AI agent skill for creating production-ready `SKILL.md` files from completed sessions, existing workflows, or brand-new ideas—complete with a 10-point automated QA rubric, secret/PII scanning, and an evaluation suite.

---

## Features

- **3 Adaptive Modes:**
  1. **Session Capture** — Distills a completed conversation into a parameterized, reusable skill (main flow, decision points, and resolved edge cases).
  2. **Workflow Analysis** — Parses notes, SOPs, or step-by-step instructions into atomic workflow steps and conditionals.
  3. **Guided Interview** — Walks through a 4-phase interview (Task Definition, Triggers, Quality Standard, Brief Confirmation) for new ideas.
- **10-Point Automated QA:** Verifies kebab-case naming, description quality (50+ words, triggers, negative boundaries), atomic steps, explicit conditionals, edge cases, prerequisites, line budget, and valid internal links.
- **Secret & PII Hygiene:** Scans drafts for API keys, tokens, private keys, database credentials, and personal emails before saving.
- **Automated Validator CLI:** Includes `scripts/validate-skill.sh` for fast, zero-dependency mechanical checks.
- **Evaluation Suite:** Ships with `evals/evals.json` and `evals/grading-rubric.md` to test trigger accuracy, mode detection, and redaction.

---

## Installation

### Quick Install (`install.sh`)

```bash
# Default: cross-agent standard (~/.agents/skills/skill-creator)
./install.sh

# Or target a specific platform:
./install.sh --platform antigravity   # ~/.gemini/antigravity/skills/skill-creator
./install.sh --platform claude        # ~/.claude/skills/skill-creator
./install.sh --platform codex         # ~/.codex/skills/skill-creator
./install.sh --platform cursor        # ~/.cursor/skills/skill-creator
./install.sh --platform local         # ./.agents/skills/skill-creator

# Or install to a custom directory:
./install.sh --target ./skills
```

Preview without making changes using `--dry-run`, or remove with `--uninstall`.

---

## Usage

Once installed, invoke the skill naturally in your AI agent:

- **Mode 1 (Session Capture):** *"Save what we just did as a skill."*
- **Mode 2 (Workflow Analysis):** *"Turn this checklist into a skill: 1. Run tests... 2. If green, tag release..."*
- **Mode 3 (Interview):** *"I want to make a skill for triaging customer bug reports."*

### Validating Any `SKILL.md`

Run the bundled QA validator against any generated skill:

```bash
./scripts/validate-skill.sh path/to/your-skill/SKILL.md
```

---

## Repository Structure

```text
.
├── SKILL.md                       # Main skill definition (modes, QA, delivery, edge cases)
├── README.md                      # Documentation and quickstart
├── install.sh                     # Cross-platform installer script
├── assets/
│   └── SKILL.template.md          # Starter template for new skills
├── references/
│   ├── skill-anatomy.md           # Canonical SKILL.md structure & progressive disclosure guide
│   ├── qa-rubric.md               # Pass/fail criteria for all 10 QA checks
│   ├── secret-patterns.md         # Credential & PII detection patterns and replacements
│   └── platform-paths.md          # Standard skill directories across AI agent platforms
├── scripts/
│   └── validate-skill.sh          # Zero-dependency automated QA & secret validator
└── evals/
    ├── evals.json                 # Trigger, mode detection, functional, and redaction test cases
    └── grading-rubric.md          # Scoring criteria for evaluating skill-creator runs
```

---

## Running Evaluations

Use `evals/evals.json` with your agent evaluation harness (or manually test prompts in a fresh session) and score outputs using `evals/grading-rubric.md`.
