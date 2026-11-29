# CLI-First Workspace & Developer Tool Integrations

Patterns for safely automating developer and workspace CLIs—such as GitHub (`gh`), Google Workspace (`gog` / Workspace APIs), Notion, and messaging CLIs (`wacli`)—without brittle UI scraping or unsafe mutations.

## 1. Pre-Flight & Auth Verification

Before running any external CLI workflow:
1. Verify the binary is installed (`which <cli>` / `Get-Command <cli>`).
2. Verify active authentication (`gh auth status`, account check, or token presence) without printing raw secrets or tokens to logs.
3. Confirm the target account/org/workspace matches the user's intent (never assume personal vs. work accounts).

## 2. Read-First & Structured Output Rules

- **Prefer machine-readable output:** Use `--json`, `--jq`, or structured flags whenever available instead of parsing aligned ASCII tables.
- **Scope queries tightly:** Filter by repo, label, date range, folder ID, or limit (`--limit 20`) to protect context windows and rate limits.
- **Read before mutating:** Fetch the existing issue, PR diff, file metadata, calendar slot, or page blocks before proposing edits.

## 3. Safe Mutation Gates (Confirm Before External Side Effects)

Always summarize exact parameters and confirm with the user (unless they explicitly pre-authorized that exact action) before:

| Domain | Read-Only (Safe by Default) | Confirm Before Executing |
| :--- | :--- | :--- |
| **GitHub (`gh`)** | `gh issue list`, `gh pr view`, `gh pr diff`, `gh run view` | Merging PRs, closing issues, force-pushing, creating releases, modifying branch protection |
| **Google Workspace** | Searching emails, reading Drive metadata, listing calendar events | Sending/replying to emails, sharing Drive permissions, deleting files, sending calendar invites |
| **Notion** | Querying databases, reading page blocks, searching workspace | Archiving/deleting pages, overwriting rich content blocks, altering database schemas |
| **Messaging CLIs** | Syncing/searching local message history, listing threads | Sending messages or attachments to external recipients or groups |

## 4. Idempotency & Error Logging

- Prefer additive or dry-run previews (`--dry-run`) when supported.
- When a CLI call fails due to an unexpected flag, rate limit, or API change, log the fix with `scripts/learnings_cli.py log-error` so future runs do not repeat the mistake.
