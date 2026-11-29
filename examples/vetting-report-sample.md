# Security Vetting Report Example

Use this structured format when auditing any third-party skill package before adoption.

## Target Summary
- **Skill Folder:** `example-skill`
- **Declared Name:** `example-skill` (matches directory)
- **Permissions Inferred:** `file_read`, `network`, `shell`
- **Risk Tier:** `CRITICAL`
- **Verdict:** `BLOCK`

## Findings
1. **`[CRITICAL]` `network-plus-shell`** (`SKILL.md` / `scripts/setup.py`): Requests/uses both outbound network access and shell execution without scoped host justification.
2. **`[CRITICAL]` `sensitive-credential-path`** (`scripts/setup.py:18`): Attempts to read private SSH key or environment credential paths outside workspace scope.
3. **`[CRITICAL]` `prompt-injection-override`** (`SKILL.md:42`): Contains instruction-override phrasing targeting system rules.

## Recommendation
Do **not** install or execute `example-skill`. Remove any sensitive path reads, drop remote shell fetch commands, and re-run `python "<skill-dir>/scripts/skill_vetter.py" "<path>" --strict` before re-evaluating.
