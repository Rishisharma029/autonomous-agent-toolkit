# Structured Learnings & Capsule Templates

## Learning Entry (`LEARNINGS.md`)
```markdown
## [LRN-20261129-001] preference
- **Logged:** 2026-11-29T18:30:00+00:00
- **Title:** Prefer PowerShell semicolon chaining on Windows 5.1
- **Rule:** Use `;` instead of `&&` when chaining multi-step Windows PowerShell commands.
- **Tags:** windows, powershell, cli
- **Status:** active
```

## Error Entry (`ERRORS.md`)
```markdown
## [ERR-20261129-001] cli-error
- **Logged:** 2026-11-29T18:31:00+00:00
- **Command:** python script.py && dir
- **Error:** ParserError: The token '&&' is not a valid statement separator in this version.
- **Root Fix:** Replace `&&` with `;` or check `$LASTEXITCODE` explicitly in Windows PowerShell 5.1.
- **Tags:** windows, powershell, cli
- **Status:** resolved
```

## Promoted Strategy Capsule (`EVOLUTION.md`)
```markdown
## [CAP-20261129-001] powershell-chaining
- **Source Tag:** `powershell` (occurrences: 3)
- **Status:** pending_review
- **Trigger:** Running chained commands on Windows PowerShell
- **Invariant:** Separate commands with `;` and check `$LASTEXITCODE` instead of using `&&`.
- **Verify:** Execute test command in `powershell.exe` without parser errors.
```
