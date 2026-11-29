# Persistent Self-Improvement & Controlled Evolution

Prevent repeated mistakes and "prompt debt" by combining structured workspace logs (`.learnings/`) with auditable, threshold-gated evolution capsules.

## 1. Workspace Memory Files (`.learnings/`)

Store structured operational memory in `<workspace>/.learnings/` (or a user-configured memory root):

- **`LEARNINGS.md`** — Verified user preferences, workspace conventions, architectural decisions, and better tool patterns (`LRN-YYYYMMDD-NNN`).
- **`ERRORS.md`** — Concrete command failures, stack traces, environment gotchas, root causes, and exact fixes (`ERR-YYYYMMDD-NNN`).
- **`FEATURE_REQUESTS.md`** — Missing capabilities or tooling gaps observed during real tasks (`FEAT-YYYYMMDD-NNN`).
- **`EVOLUTION.md`** — Compact, promoted **Strategy Capsules** distilled from recurring patterns (`>= 3` occurrences) after human review.

## 2. Two-Phase Session Loop (Query → Curate)

### Phase A: Query Before Acting
Before touching complex code, configs, or unfamiliar project directories:
```powershell
python "<skill-dir>/scripts/learnings_cli.py" search "<keyword>" --dir "<workspace>/.learnings"
```
Check prior errors and conventions so known traps are avoided on the first pass.

### Phase B: Curate After Key Events
Log an entry whenever:
1. A command or build fails unexpectedly and you find the root fix (`log-error`).
2. The user corrects an assumption, naming convention, or workflow preference (`log-learning`).
3. A reusable optimization solves a recurring multi-step issue (`log-learning`).

```powershell
python "<skill-dir>/scripts/learnings_cli.py" log-error --dir "<workspace>/.learnings" --command "<cmd>" --error "<summary>" --fix "<root fix>" --tags "build,windows"
python "<skill-dir>/scripts/learnings_cli.py" log-learning --dir "<workspace>/.learnings" --title "<short title>" --category "preference" --rule "<concise rule>" --tags "ui,style"
```

## 3. Safe Evolution & Promotion Rules

Unchecked automatic self-modification causes **prompt drift** and bloated instructions. Follow these rules when evolving behavior:

1. **Threshold Gate:** Only propose promoting a rule when a tag or pattern recurs **3 or more times** (or prevents a critical production error).
2. **Compact Capsules over Prose:** Compress promoted guidance into short, testable **Strategy Capsules** (trigger, invariant rule, verification command) rather than appending long paragraphs.
3. **Human Review Gate (`pending_review`):** Run `learnings_cli.py evolve` to surface candidates in `EVOLUTION.md`; ask the user before moving a capsule into permanent workspace rules (`AGENTS.md`, `GEMINI.md`, or `SKILL.md`).
4. **Traceability:** Preserve entry IDs (`ERR-...`, `LRN-...`) so any evolved rule can be audited or rolled back.
