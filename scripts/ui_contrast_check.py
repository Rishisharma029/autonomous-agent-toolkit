#!/usr/bin/env python3
"""WCAG 2.1 contrast ratio checker and accessible color shade suggester."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex(value: str) -> tuple[int, int, int]:
    """Parse #RGB or #RRGGBB into (r, g, b) ints 0..255."""
    m = HEX_RE.match(value.strip())
    if not m:
        raise ValueError(f"Invalid hex color: '{value}'")
    raw = m.group(1)
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def fmt_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    """Compute WCAG 2.1 relative luminance."""
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def blend(rgb: tuple[int, int, int], target: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(rgb[i] + (target[i] - rgb[i]) * t) for i in range(3))  # type: ignore[return-value]


def suggest_accessible_fg(fg: tuple[int, int, int], bg: tuple[int, int, int], target_ratio: float = 4.5) -> str | None:
    """Nudge fg toward white or black until contrast meets target_ratio."""
    bg_lum = relative_luminance(bg)
    pole = (255, 255, 255) if bg_lum < 0.5 else (0, 0, 0)
    if contrast_ratio(pole, bg) < target_ratio:
        pole = (0, 0, 0) if pole == (255, 255, 255) else (255, 255, 255)

    for step in range(1, 201):
        cand = blend(fg, pole, step / 200.0)
        if contrast_ratio(cand, bg) >= target_ratio:
            return fmt_hex(cand)
    return None


def evaluate_pair(fg_str: str, bg_str: str, suggest: bool) -> dict[str, object]:
    fg = parse_hex(fg_str)
    bg = parse_hex(bg_str)
    ratio = contrast_ratio(fg, bg)
    aa_normal = ratio >= 4.5
    aa_large = ratio >= 3.0
    aaa_normal = ratio >= 7.0
    result: dict[str, object] = {
        "fg": fmt_hex(fg),
        "bg": fmt_hex(bg),
        "ratio": round(ratio, 2),
        "aa_normal": aa_normal,
        "aa_large": aa_large,
        "aaa_normal": aaa_normal,
    }
    if suggest and not aa_normal:
        result["suggested_aa"] = suggest_accessible_fg(fg, bg, 4.5)
        result["suggested_aaa"] = suggest_accessible_fg(fg, bg, 7.0)
    return result


def print_result(item: dict[str, object]) -> None:
    aa = "PASS" if item["aa_normal"] else "FAIL"
    lg = "PASS" if item["aa_large"] else "FAIL"
    aaa = "PASS" if item["aaa_normal"] else "FAIL"
    print(f"{item['fg']} on {item['bg']} -> {item['ratio']}:1 | AA(4.5): {aa} | AA-Large(3.0): {lg} | AAA(7.0): {aaa}")
    if "suggested_aa" in item:
        print(f"  Suggested accessible fg -> AA: {item['suggested_aa']} | AAA: {item['suggested_aaa']}")


def main() -> int:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    parser = argparse.ArgumentParser(description="Check WCAG 2.1 color contrast ratios.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Check one foreground/background hex pair.")
    p_chk.add_argument("fg", help="Foreground hex (#RRGGBB or #RGB).")
    p_chk.add_argument("bg", help="Background hex (#RRGGBB or #RGB).")
    p_chk.add_argument("--suggest", action="store_true", help="Suggest adjusted fg hex if AA normal fails.")
    p_chk.add_argument("--json", action="store_true")

    p_pal = sub.add_parser("palette", help="Check comma-separated fg hex colors against one bg.")
    p_pal.add_argument("bg", help="Background hex.")
    p_pal.add_argument("fgs", help="Comma-separated foreground hex colors.")
    p_pal.add_argument("--suggest", action="store_true")
    p_pal.add_argument("--json", action="store_true")

    args = parser.parse_args()
    try:
        if args.command == "check":
            res = evaluate_pair(args.fg, args.bg, args.suggest)
            if args.json:
                print(json.dumps(res, indent=2))
            else:
                print_result(res)
            return 0 if res["aa_normal"] else 2

        items = [evaluate_pair(fg, args.bg, args.suggest) for fg in args.fgs.split(",") if fg.strip()]
        if args.json:
            print(json.dumps(items, indent=2))
        else:
            for item in items:
                print_result(item)
        return 0 if all(item["aa_normal"] for item in items) else 2
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
