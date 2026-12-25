# Platform Skill Installation Paths

Use this reference during the **Delivery & Saving** phase when the user hasn't specified where to save the generated skill.

| Platform / Agent | Global (User) Skills Directory | Project (Workspace) Skills Directory |
| --- | --- | --- |
| **Agent Skills Standard (Cross-agent)** | `~/.agents/skills/<skill-name>/` | `./.agents/skills/<skill-name>/` |
| **Antigravity** | `~/.gemini/antigravity/skills/<skill-name>/` | `./.agents/skills/<skill-name>/` |
| **Claude Code** | `~/.claude/skills/<skill-name>/` | `./.claude/skills/<skill-name>/` |
| **Codex** | `~/.codex/skills/<skill-name>/` | `./.agents/skills/<skill-name>/` |
| **Cursor** | `~/.cursor/skills/<skill-name>/` | `./.cursor/skills/<skill-name>/` |
| **Generic / Local Repository** | — | `./skills/<skill-name>/` |

---

## Saving Conventions

1. Create a folder matching the exact `name` in frontmatter (e.g., `skill-creator/`).
2. Save the main file as `SKILL.md` (uppercase `SKILL`, lowercase `.md`).
3. Keep companion files inside `references/`, `scripts/`, `assets/`, and `evals/` relative to that folder.
4. Make any shell or Python helper scripts in `scripts/` executable (`chmod +x`).
5. **Optional Git backup:** If the destination is inside a Git repo, commit with a clear message such as `feat(skills): add <skill-name> skill`. Never push to a remote unless explicitly asked.
