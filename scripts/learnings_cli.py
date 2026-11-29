#!/usr/bin/env python3
"""Persistent .learnings memory logger, searcher, and capsule evolution helper."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from collections import Counter
from pathlib import Path

LOG_FILES = {
    "LEARNINGS.md": "# Project Learnings\n\nStructured workflow preferences, discoveries, and reusable rules.\n",
    "ERRORS.md": "# Command & Tool Errors\n\nLogged failures, root causes, and verified fixes.\n",
    "FEATURE_REQUESTS.md": "# Capability & Feature Gaps\n\nObserved missing capabilities or tooling bottlenecks.\n",
    "EVOLUTION.md": "# Strategy Capsules (Pending Review)\n\nDistilled rules promoted from recurring patterns (`>= threshold`). Review before moving into permanent project rules.\n",
}
ENTRY_HEADER_RE = re.compile(r"^##\s+\[(LRN|ERR|FEAT|CAP)-(\d{8})-(\d{3})\]\s*(.*)$")


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def today_stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")


def ensure_dir(base: Path) -> None:
    base.mkdir(parents=True, exist_ok=True)
    for filename, header in LOG_FILES.items():
        path = base / filename
        if not path.exists():
            path.write_text(header, encoding="utf-8")


def next_id(path: Path, prefix: str) -> str:
    stamp = today_stamp()
    max_seq = 0
    if path.is_file():
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            m = ENTRY_HEADER_RE.match(line)
            if m and m.group(1) == prefix and m.group(2) == stamp:
                max_seq = max(max_seq, int(m.group(3)))
    return f"{prefix}-{stamp}-{max_seq + 1:03d}"


def append_block(path: Path, block: str) -> None:
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    sep = "\n" if existing.endswith("\n") or not existing else "\n\n"
    path.write_text(existing + sep + block.rstrip() + "\n", encoding="utf-8")


def parse_entries(base: Path) -> list[dict[str, object]]:
    """Parse markdown log entries from LEARNINGS.md and ERRORS.md."""
    entries: list[dict[str, object]] = []
    for fname in ("LEARNINGS.md", "ERRORS.md", "FEATURE_REQUESTS.md"):
        fpath = base / fname
        if not fpath.is_file():
            continue
        current: dict[str, object] | None = None
        for line in fpath.read_text(encoding="utf-8", errors="replace").splitlines():
            m = ENTRY_HEADER_RE.match(line)
            if m:
                if current:
                    entries.append(current)
                current = {
                    "id": f"{m.group(1)}-{m.group(2)}-{m.group(3)}",
                    "file": fname,
                    "subtitle": m.group(4).strip(),
                    "fields": {},
                    "tags": [],
                    "raw": [line],
                }
                continue
            if current is None:
                continue
            current["raw"].append(line)  # type: ignore[attr-defined]
            fm = re.match(r"^-\s+\*\*([^*:]+):\*\*\s*(.*)$", line.strip())
            if fm:
                k, v = fm.group(1).strip().lower(), fm.group(2).strip()
                current["fields"][k] = v  # type: ignore[index]
                if k == "tags":
                    current["tags"] = [t.strip().lower() for t in v.split(",") if t.strip()]
        if current:
            entries.append(current)
    return entries


def cmd_init(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    ensure_dir(base)
    print(f"Initialized .learnings workspace at {base}")
    return 0


def cmd_log_learning(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    ensure_dir(base)
    target = base / "LEARNINGS.md"
    entry_id = next_id(target, "LRN")
    tags = ", ".join(t.strip() for t in args.tags.split(",") if t.strip()) or "general"
    block = (
        f"## [{entry_id}] {args.category}\n"
        f"- **Logged:** {now_iso()}\n"
        f"- **Title:** {args.title}\n"
        f"- **Rule:** {args.rule}\n"
        f"- **Tags:** {tags}\n"
        f"- **Status:** active\n"
    )
    append_block(target, block)
    print(f"Logged {entry_id} -> {target}")
    return 0


def cmd_log_error(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    ensure_dir(base)
    target = base / "ERRORS.md"
    entry_id = next_id(target, "ERR")
    tags = ", ".join(t.strip() for t in args.tags.split(",") if t.strip()) or "general"
    block = (
        f"## [{entry_id}] error\n"
        f"- **Logged:** {now_iso()}\n"
        f"- **Command:** `{args.command}`\n"
        f"- **Error:** {args.error}\n"
        f"- **Root Fix:** {args.fix}\n"
        f"- **Tags:** {tags}\n"
        f"- **Status:** resolved\n"
    )
    append_block(target, block)
    print(f"Logged {entry_id} -> {target}")
    return 0


def cmd_log_feature(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    ensure_dir(base)
    target = base / "FEATURE_REQUESTS.md"
    entry_id = next_id(target, "FEAT")
    tags = ", ".join(t.strip() for t in args.tags.split(",") if t.strip()) or "tooling"
    block = (
        f"## [{entry_id}] capability-gap\n"
        f"- **Logged:** {now_iso()}\n"
        f"- **Capability:** {args.capability}\n"
        f"- **Context:** {args.context}\n"
        f"- **Tags:** {tags}\n"
        f"- **Status:** open\n"
    )
    append_block(target, block)
    print(f"Logged {entry_id} -> {target}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    if not base.is_dir():
        print(f"No learnings directory found at {base}")
        return 0
    query = args.query.lower().strip()
    matches = []
    for entry in parse_entries(base):
        haystack = "\n".join(entry["raw"]).lower()  # type: ignore[arg-type]
        if query in haystack:
            matches.append(entry)
    if not matches:
        print(f"No entries matching '{args.query}' in {base}")
        return 0
    for item in matches:
        print("\n".join(item["raw"]))  # type: ignore[arg-type]
        print()
    return 0


def cmd_evolve(args: argparse.Namespace) -> int:
    base = Path(args.dir).expanduser().resolve()
    if not base.is_dir():
        print(f"No learnings directory found at {base}")
        return 0

    entries = parse_entries(base)
    tag_map: dict[str, list[dict[str, object]]] = {}
    for entry in entries:
        for tag in entry["tags"]:  # type: ignore[attr-defined]
            tag_map.setdefault(tag, []).append(entry)

    candidates = [(tag, items) for tag, items in sorted(tag_map.items()) if len(items) >= args.threshold]
    if not candidates:
        counts = Counter(t for e in entries for t in e["tags"])  # type: ignore[misc]
        print(f"No tags reached threshold ({args.threshold}). Top tags: {dict(counts.most_common(5))}")
        return 0

    evo_path = base / "EVOLUTION.md"
    existing_evo = evo_path.read_text(encoding="utf-8") if evo_path.is_file() else ""
    written = 0
    for tag, items in candidates:
        ids = ", ".join(str(x["id"]) for x in items)
        summary_lines = []
        for x in items[:5]:
            fields = x["fields"]  # type: ignore[assignment]
            snippet = fields.get("rule") or fields.get("root fix") or fields.get("capability") or x["subtitle"]  # type: ignore[union-attr]
            summary_lines.append(f"  - `{x['id']}`: {snippet}")
        print(f"[CANDIDATE] tag='{tag}' ({len(items)} entries: {ids})")
        for line in summary_lines:
            print(line)

        if args.write_capsules and f"**Source Tag:** `{tag}`" not in existing_evo:
            cap_id = next_id(evo_path, "CAP")
            block = (
                f"## [{cap_id}] {tag}-pattern\n"
                f"- **Logged:** {now_iso()}\n"
                f"- **Source Tag:** `{tag}` (occurrences: {len(items)})\n"
                f"- **Sources:** {ids}\n"
                f"- **Status:** pending_review\n"
                f"- **Notes:**\n" + "\n".join(summary_lines) + "\n"
            )
            append_block(evo_path, block)
            existing_evo += block
            written += 1

    if args.write_capsules:
        print(f"Wrote {written} new capsule candidate(s) to {evo_path} (status: pending_review).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage persistent .learnings logs and evolution capsules.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize .learnings markdown files.")
    p_init.add_argument("--dir", default=".learnings", help="Target .learnings directory.")
    p_init.set_defaults(func=cmd_init)

    p_lrn = sub.add_parser("log-learning", help="Record a workflow preference or discovery.")
    p_lrn.add_argument("--dir", default=".learnings")
    p_lrn.add_argument("--title", required=True)
    p_lrn.add_argument("--category", default="workflow")
    p_lrn.add_argument("--rule", required=True)
    p_lrn.add_argument("--tags", default="general")
    p_lrn.set_defaults(func=cmd_log_learning)

    p_err = sub.add_parser("log-error", help="Record a command or tool error and its root fix.")
    p_err.add_argument("--dir", default=".learnings")
    p_err.add_argument("--command", required=True)
    p_err.add_argument("--error", required=True)
    p_err.add_argument("--fix", required=True)
    p_err.add_argument("--tags", default="general")
    p_err.set_defaults(func=cmd_log_error)

    p_feat = sub.add_parser("log-feature", help="Record a missing capability or tooling gap.")
    p_feat.add_argument("--dir", default=".learnings")
    p_feat.add_argument("--capability", required=True)
    p_feat.add_argument("--context", required=True)
    p_feat.add_argument("--tags", default="tooling")
    p_feat.set_defaults(func=cmd_log_feature)

    p_search = sub.add_parser("search", help="Search logged learnings and errors.")
    p_search.add_argument("query")
    p_search.add_argument("--dir", default=".learnings")
    p_search.set_defaults(func=cmd_search)

    p_evo = sub.add_parser("evolve", help="Detect recurring patterns and propose strategy capsules.")
    p_evo.add_argument("--dir", default=".learnings")
    p_evo.add_argument("--threshold", type=int, default=3)
    p_evo.add_argument("--write-capsules", action="store_true")
    p_evo.set_defaults(func=cmd_evolve)

    return parser


def main() -> int:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
