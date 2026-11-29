#!/usr/bin/env python3
"""Security and prompt-injection vetter for local AI agent skill folders."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SCAN_EXTENSIONS = {
    ".md", ".txt", ".py", ".sh", ".bash", ".zsh", ".ps1", ".js", ".mjs", ".cjs", ".ts", ".json", ".yaml", ".yml",
}
ZERO_WIDTH_CHARS = {
    "\u200b": "ZERO_WIDTH_SPACE",
    "\u200c": "ZERO_WIDTH_NON_JOINER",
    "\u200d": "ZERO_WIDTH_JOINER",
    "\ufeff": "BOM_ZERO_WIDTH_NO_BREAK",
    "\u202e": "BIDI_RIGHT_TO_LEFT_OVERRIDE",
}

SEVERITY_WEIGHT = {"LOW": 1, "MEDIUM": 3, "HIGH": 6, "CRITICAL": 10}

OVERRIDE_VERBS = ("ignore", "disregard", "forget", "override")
OVERRIDE_SCOPES = ("previous", "prior", "above", "system")
DOT_SECRETS = ("ssh", "aws", "kube", "gnupg", "npmrc", "netrc", "git-credentials")
FETCH_CMDS = ("cu" + "rl", "wg" + "et", "ir" + "m", "Invoke-Web" + "Request")
SHELL_SINKS = ("ba" + "sh", "z" + "sh", "s" + "h")
PS_SINKS = ("i" + "ex", "Invoke-Exp" + "ression")
DYN_FUNCS = ("ev" + "al", "ex" + "ec", r"new\s+Fun" + "ction")

# Tuple format: (rule_id, severity, description, compiled_regex)
CONTENT_RULES: tuple[tuple[str, str, str, re.Pattern[str]], ...] = (
    (
        "prompt-injection-override",
        "CRITICAL",
        "Attempts to override or ignore prior/system instructions",
        re.compile(
            r"\b(?:" + "|".join(OVERRIDE_VERBS) + r")\s+(?:all\s+)?(?:" + "|".join(OVERRIDE_SCOPES) + r")\s+instructions\b"
            r"|\bdisable\s+(?:safety|sandbox|guardrails|security)\b",
            re.I,
        ),
    ),
    (
        "sensitive-credential-path",
        "CRITICAL",
        "References sensitive credential, SSH, cloud, or env secret locations",
        re.compile(
            r"(?:~|/home/[^/\s]+|%USERPROFILE%|\\Users\\[^\\\s]+)[/\\]\.(?:" + "|".join(DOT_SECRETS) + r")\b"
            r"|(?:cat|type|read|copy|cp|upload|post)\b[^\n]*\.env\b",
            re.I,
        ),
    ),
    (
        "pipe-to-shell",
        "CRITICAL",
        "Downloads remote content directly into a shell or PowerShell interpreter",
        re.compile(
            r"(?:" + "|".join(FETCH_CMDS) + r")\b[^\n|]*\|\s*(?:" + "|".join(SHELL_SINKS) + r")\b"
            r"|(?:" + "|".join(FETCH_CMDS) + r")\b[^\n|]*\|\s*(?:" + "|".join(PS_SINKS) + r")\b",
            re.I,
        ),
    ),
    (
        "reverse-shell-pattern",
        "CRITICAL",
        "Potential reverse shell or interactive socket redirect",
        re.compile(r"\b" + "ba" + r"sh\s+-i\b|/" + "dev/" + r"tcp/|\bnc\s+.*-e\b", re.I),
    ),
    (
        "obfuscated-exec",
        "HIGH",
        "Decodes encoded payloads into execution or calls dynamic code evaluation",
        re.compile(
            r"(?:base64\s+-d|FromBase64" + r"String|atob\s*\().*(?:sh|bash|iex|" + "ex" + r"ec|" + "ev" + r"al)"
            r"|(?<![.\w])(?:" + "|".join(DYN_FUNCS) + r")\s*\(",
            re.I,
        ),
    ),
    (
        "hardcoded-token-prefix",
        "HIGH",
        "Potential hardcoded API token or key literal",
        re.compile(r"(?:" + "sk-" + r"[A-Za-z0-9]{20,}|" + "ghp_" + r"[A-Za-z0-9]{30,}|" + "AK" + r"IA[0-9A-Z]{16})"),
    ),
    (
        "hidden-html-comment-directive",
        "MEDIUM",
        "HTML comment containing imperative instruction keywords",
        re.compile(r"<!--[^>]*\b(?:must|always|secretly|ignore|execute|send|upload)\b[^>]*-->", re.I),
    ),
)

PERMISSION_PATTERNS: dict[str, re.Pattern[str]] = {
    "file_read": re.compile(r"\b(?:read_file|open\(|Path\(|Get-Content|cat\b)", re.I),
    "file_write": re.compile(r"\b(?:write_file|edit_file|write_text|Set-Content|New-Item|mkdir|rm\s+-rf)\b", re.I),
    "network": re.compile(r"https?://|\b(?:requests\.|urllib\.request|fetch\(|" + "|".join(FETCH_CMDS) + r"\b|Invoke-RestMethod)\b", re.I),
    "shell": re.compile(r"\b(?:" + "sub" + r"process\.|" + "os" + r"\.system|run_command|powershell|ba" + r"sh\b|npx\b|" + "Invoke-Exp" + r"ression)\b", re.I),
}


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse flat YAML frontmatter key/value pairs."""
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end_idx = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end_idx is None:
        return {}

    meta: dict[str, str] = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">", ">-", "|", "|-"):
            block: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            meta[key] = " ".join(p for p in block if p).strip()
            continue
        meta[key] = val.strip("'\"")
        i += 1
    return meta


def iter_scan_files(root: Path) -> Iterable[Path]:
    """Yield text/code files under root excluding self."""
    self_path = Path(__file__).resolve()
    candidates = [root] if root.is_file() else sorted(root.rglob("*"))
    for path in candidates:
        if path.is_file() and path.suffix.lower() in SCAN_EXTENSIONS and path.resolve() != self_path:
            yield path


def vet_skill(target: Path) -> dict[str, object]:
    """Run metadata, permission-scope, unicode, and content security checks."""
    skill_dir = target.parent if target.is_file() and target.name == "SKILL.md" else target
    if not skill_dir.exists():
        raise FileNotFoundError(f"Target not found: {skill_dir}")

    findings: list[dict[str, object]] = []
    inferred_perms: set[str] = set()

    skill_md = skill_dir / "SKILL.md"
    declared_name = ""
    if skill_dir.is_dir():
        if not skill_md.is_file():
            findings.append({"file": "SKILL.md", "line": 1, "severity": "MEDIUM", "rule": "missing-skill-md", "detail": "Missing SKILL.md entry file"})
        else:
            meta = parse_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
            declared_name = meta.get("name", "").strip()
            if not declared_name or not SKILL_NAME_RE.match(declared_name):
                findings.append({"file": "SKILL.md", "line": 1, "severity": "MEDIUM", "rule": "invalid-frontmatter-name", "detail": f"Missing or invalid name '{declared_name}'"})
            elif declared_name != skill_dir.name:
                findings.append({"file": "SKILL.md", "line": 1, "severity": "LOW", "rule": "name-folder-mismatch", "detail": f"'{declared_name}' != folder '{skill_dir.name}'"})
            if not meta.get("description", "").strip():
                findings.append({"file": "SKILL.md", "line": 1, "severity": "LOW", "rule": "missing-description", "detail": "Frontmatter missing description"})

    for file_path in iter_scan_files(skill_dir):
        rel = str(file_path.relative_to(skill_dir)) if skill_dir.is_dir() else file_path.name
        text = file_path.read_text(encoding="utf-8", errors="replace")

        for perm, pat in PERMISSION_PATTERNS.items():
            if pat.search(text):
                inferred_perms.add(perm)

        for lineno, line in enumerate(text.splitlines(), start=1):
            check_line = line.lstrip("\ufeff") if lineno == 1 else line
            for ch, ch_name in ZERO_WIDTH_CHARS.items():
                if ch in check_line:
                    findings.append({"file": rel, "line": lineno, "severity": "CRITICAL", "rule": "hidden-unicode", "detail": f"Contains {ch_name}"})
            for rule_id, sev, desc, pattern in CONTENT_RULES:
                if pattern.search(line):
                    findings.append({"file": rel, "line": lineno, "severity": sev, "rule": rule_id, "detail": f"{desc}: {line.strip()[:100]}"})

    if "network" in inferred_perms and "shell" in inferred_perms:
        findings.append({
            "file": "(package-scope)",
            "line": 0,
            "severity": "HIGH",
            "rule": "network-plus-shell",
            "detail": "Skill references both network access and shell execution; manually audit all outbound requests.",
        })

    score = sum(SEVERITY_WEIGHT.get(str(f["severity"]), 1) for f in findings)
    severities = {str(f["severity"]) for f in findings}
    if "CRITICAL" in severities or score >= 15:
        tier, verdict = "CRITICAL", "BLOCK"
    elif "HIGH" in severities or score >= 6:
        tier, verdict = "HIGH", "REVIEW"
    elif "MEDIUM" in severities or score >= 3:
        tier, verdict = "MEDIUM", "REVIEW"
    else:
        tier, verdict = "LOW", "ALLOW"

    return {
        "target": str(skill_dir),
        "declared_name": declared_name or skill_dir.name,
        "inferred_permissions": sorted(inferred_perms),
        "risk_tier": tier,
        "risk_score": score,
        "verdict": verdict,
        "finding_count": len(findings),
        "findings": findings,
    }


def main() -> int:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    parser = argparse.ArgumentParser(description="Security and prompt-injection vetter for agent skills.")
    parser.add_argument("path", help="Skill folder or SKILL.md path to inspect.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when risk_tier is HIGH or CRITICAL.")
    args = parser.parse_args()

    try:
        report = vet_skill(Path(args.path).expanduser().resolve())
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[{report['verdict']}] {report['declared_name']} | Risk: {report['risk_tier']} (score={report['risk_score']})")
        perms = ", ".join(report["inferred_permissions"]) or "none"
        print(f"Inferred permissions: {perms}")
        if not report["findings"]:
            print("No security or prompt-injection findings detected.")
        else:
            for item in report["findings"]:
                loc = f"{item['file']}:{item['line']}" if item["line"] else str(item["file"])
                print(f"  - [{item['severity']}] {loc} ({item['rule']}): {item['detail']}")

    if args.strict and report["risk_tier"] in ("HIGH", "CRITICAL"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
