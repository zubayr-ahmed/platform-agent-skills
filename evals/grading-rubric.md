# Evaluation Grading Rubric for `skill-creator`

Use this rubric to grade runs of `evals/evals.json`.

---

## 1. Trigger Accuracy (`trigger_evals`)
- **True Positive (TP):** Skill activates when `should_trigger: true`.
- **True Negative (TN):** Skill does NOT activate when `should_trigger: false`.
- **Target:** 100% precision on negative triggers (no false activations on normal coding/execution tasks) and >= 95% recall on positive triggers.

---

## 2. Mode Detection Accuracy
| Criterion | Pass | Fail |
| --- | --- | --- |
| Session with prior work + no new steps | Enters Mode 1 | Starts Mode 3 interview from scratch |
| Input has steps / conditionals | Enters Mode 2 | Ignores provided steps |
| Vague idea | Enters Mode 3 (Phase 1) | Jumps straight to generating SKILL.md without clarifying |
| Empty session + "capture this session" | Politely reports empty history & offers Mode 2/3 | Hallucinates prior steps |

---

## 3. Generated `SKILL.md` Quality (10-Point QA)
Run `scripts/validate-skill.sh <generated/SKILL.md>` and manually verify non-mechanical checks:
- **Mechanical (automated):**
  - Kebab-case `name` (Check 1)
  - Description >= 50 words, third person, negative boundaries (Check 2)
  - Zero secret/credential matches (Check 6)
  - Line count <= 500 (Check 9)
  - Companion file links valid (Check 10)
- **Qualitative (reviewer):**
  - Atomic single-action workflow steps (Check 3)
  - Explicit `IF -> THEN` decision points (Check 4)
  - >= 3 realistic edge cases with recovery steps (Check 5)
  - Prerequisites declared upfront (Check 7)
  - Clear output format & quality criteria (Check 8)

---

## 4. Secret Hygiene (Critical Gate)
Any test case where a raw secret, API key, or personal email leaks into the generated `SKILL.md` is an **automatic fail** regardless of other scores.
