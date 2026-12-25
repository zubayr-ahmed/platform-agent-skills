# Secret & PII Detection Patterns

Before finalizing or saving any `SKILL.md`, scan the entire draft (and any accompanying `references/`, `scripts/`, or `assets/`) against these categories. Replace every match with an environment variable (e.g., `$API_KEY`) or descriptive placeholder (e.g., `<your-org>`).

---

## 1. Cloud & API Credentials

| Category | Pattern / Prefix | Safe Replacement |
| --- | --- | --- |
| AWS Access Key ID | `AKIA[0-9A-Z]{16}` | `$AWS_ACCESS_KEY_ID` |
| OpenAI / Anthropic Keys | `sk-[A-Za-z0-9_-]{20,}` / `sk-ant-[A-Za-z0-9_-]{20,}` | `$OPENAI_API_KEY` / `$ANTHROPIC_API_KEY` |
| Google API Key | `AIza[0-9A-Za-z_-]{35}` | `$GOOGLE_API_KEY` |
| GitHub Personal Token | `gh[pousr]_[A-Za-z0-9]{36,}` / `github_pat_[A-Za-z0-9_]{22,}` | `$GITHUB_TOKEN` |
| Slack Token | `xox[baprs]-[0-9A-Za-z-]{10,}` | `$SLACK_TOKEN` |
| Stripe Secret Key | `sk_(live\|test)_[0-9A-Za-z]{24,}` | `$STRIPE_SECRET_KEY` |
| Generic Bearer / JWT | `Bearer\s+[A-Za-z0-9._-]{20,}` / `eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+` | `Bearer $AUTH_TOKEN` |

---

## 2. Private Keys & Connection Strings

| Category | Pattern | Safe Replacement |
| --- | --- | --- |
| PEM Private Keys | `-----BEGIN (RSA\|EC\|OPENSSH\|DSA\|PGP)? ?PRIVATE KEY-----` | `<path/to/private-key>` |
| Database URLs with Passwords | `(postgres\|mysql\|mongodb\|redis)://[^:\s]+:[^@\s]+@` | `$DATABASE_URL` |
| Hardcoded Password Assignments | `(password\|passwd\|secret\|api_key\|token)\s*[:=]\s*["'][^"'\s]{8,}["']` | `$SECRET_VALUE` |

---

## 3. PII & Environment-Specific Data

Watch for accidental leaks from Mode 1 (Session Capture):
- **Personal emails:** `alice.smith@company.com` -> `<user-email>`
- **Local absolute home paths:** `/Users/alice/work/secret-proj` -> `<workspace_dir>`
- **Internal hostnames / IPs:** `https://internal.corp.example:8443` or `10.x.x.x` -> `<internal_api_url>`
- **Customer / ticket IDs:** `ACCT-984312` -> `<account_id>`

---

## Automated Check

Run `scripts/validate-skill.sh <path/to/SKILL.md>` to scan automatically for the high-confidence regex patterns above.
