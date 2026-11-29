# Autonomous Agent Toolkit

A full-stack operational skill for AI coding and automation agents combining third-party skill security vetting, persistent `.learnings/` self-improvement memory, structured web and browser verification, safe CLI workspace integrations, and UI/UX accessibility checks.

## Capabilities

1. **Skill Security Vetting & Prompt-Injection Defense** (`scripts/skill_vetter.py`) — Audits local skill folders for YAML frontmatter integrity, `network + shell` permission risk combos, instruction-override phrases, zero-width Unicode smuggling, credential path scraping, pipe-to-shell commands, and obfuscated execution (`LOW` / `MEDIUM` / `HIGH` / `CRITICAL`).
2. **Persistent Memory & Controlled Evolution** (`scripts/learnings_cli.py`) — Maintains `.learnings/` logs (`LEARNINGS.md`, `ERRORS.md`, `FEATURE_REQUESTS.md`, `EVOLUTION.md`), supports task-start `search`, and distills `>= 3` recurring tags into `pending_review` Strategy Capsules.
3. **Web Research & Browser Verification** — Token-efficient multi-source search, clean content extraction, and live HTTP/console/screenshot QA playbooks.
4. **CLI-First Workspace Integrations** — Safe read-first and confirm-before-mutation patterns for `gh`, Google Workspace, Notion, and messaging CLIs.
5. **UI/UX Design Intelligence & WCAG Checker** (`scripts/ui_contrast_check.py`) — Priority 1–10 UI/UX standards plus exact WCAG 2.1 AA (`4.5:1`), AA-Large (`3.0:1`), and AAA (`7.0:1`) contrast calculation with accessible shade suggestions.

## Installation

Install with the Skills CLI:

```bash
npx skills add https://github.com/Rishisharma029/autonomous-agent-toolkit
```

Or copy this folder into your global or project skills directory:

- Global Antigravity: `~/.gemini/config/skills/autonomous-agent-toolkit/`
- Project workspace: `<workspace>/.agents/skills/autonomous-agent-toolkit/`

## Helper Tools (Zero-Dependency Python 3.10+)

```bash
# Audit a skill folder
python scripts/skill_vetter.py ./path/to/skill --strict

# Initialize, log, search, and evolve .learnings memory
python scripts/learnings_cli.py init --dir .learnings
python scripts/learnings_cli.py search "powershell" --dir .learnings
python scripts/learnings_cli.py evolve --dir .learnings --threshold 3 --write-capsules

# Check WCAG 2.1 contrast and suggest accessible colors
python scripts/ui_contrast_check.py check "#64748B" "#0F172A" --suggest
```

## Repository Structure

```text
autonomous-agent-toolkit/
├── SKILL.md
├── examples/
│   ├── learnings-template.md
│   └── vetting-report-sample.md
├── references/
│   ├── cli-workspace-integrations.md
│   ├── security-vetting.md
│   ├── self-improvement-evolution.md
│   ├── ui-ux-design-intelligence.md
│   └── web-research-and-browser.md
└── scripts/
    ├── learnings_cli.py
    ├── skill_vetter.py
    └── ui_contrast_check.py
```
