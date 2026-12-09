#!/usr/bin/env python3
"""Validate relative Markdown links across the repository.

Fixes known pitfalls in lightweight link checkers:
- Fails with exit code 2 on missing/non-directory ROOT or unknown CLI flags.
- Respects .gitignore directory entries and standard ignored folders.
- Tracks variable-length Markdown code fences (``` vs ````).

Usage:
    python scripts/validate_links.py [ROOT] [--skip DIR ...] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DEFAULT_SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", ".agents"}
LINK_RE = re.compile(r"\[[^\]]*\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "file://", "tel:")


def load_gitignore_dirs(root: Path) -> set[str]:
    gi = root / ".gitignore"
    ignored: set[str] = set()
    if not gi.is_file():
        return ignored
    for line in gi.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("!"):
            continue
        if s.endswith("/"):
            ignored.add(s.rstrip("/").lstrip("/"))
    return ignored


def lines_outside_fences(text: str):
    fence_char = None
    fence_len = 0
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            ch = stripped[0]
            run = 0
            while run < len(stripped) and stripped[run] == ch:
                run += 1
            if fence_char is None:
                fence_char, fence_len = ch, run
                continue
            if ch == fence_char and run >= fence_len and stripped[run:].strip() == "":
                fence_char, fence_len = None, 0
                continue
        if fence_char is None:
            yield lineno, line


def should_skip(rel_parts: tuple[str, ...], skip_names: set[str], gitignore_dirs: set[str]) -> bool:
    for part in rel_parts[:-1]:
        if part in skip_names:
            return True
    rel_dir = "/".join(rel_parts[:-1])
    for pattern in gitignore_dirs:
        if rel_dir == pattern or rel_dir.startswith(pattern + "/"):
            return True
    return False


def check_links(root: Path, extra_skip: set[str]) -> dict:
    skip_names = DEFAULT_SKIP | extra_skip
    gitignore_dirs = load_gitignore_dirs(root)
    checked_files = 0
    checked_links = 0
    broken: list[dict] = []

    for md in sorted(root.rglob("*.md")):
        rel = md.relative_to(root)
        if should_skip(rel.parts, skip_names, gitignore_dirs):
            continue
        checked_files += 1
        text = md.read_text(encoding="utf-8", errors="replace")
        for lineno, line in lines_outside_fences(text):
            for match in LINK_RE.finditer(line):
                target = match.group(1).strip()
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1].strip()
                if not target or target.startswith("#") or target.startswith(EXTERNAL_PREFIXES):
                    continue
                if "{" in target or "}" in target:
                    continue
                path_part = target.split("#", 1)[0].split("?", 1)[0]
                if not path_part:
                    continue
                path_part = urllib.parse.unquote(path_part)
                checked_links += 1
                resolved = (md.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append(
                        {
                            "file": rel.as_posix(),
                            "line": lineno,
                            "target": target,
                        }
                    )

    return {
        "ok": len(broken) == 0,
        "checked_files": checked_files,
        "checked_links": checked_links,
        "broken_links": broken,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate relative Markdown links.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root directory.")
    parser.add_argument("--skip", action="append", default=[], help="Additional directory name to skip.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not root.exists() or not root.is_dir():
        msg = f"Invalid root directory: {args.root}"
        if args.json:
            print(json.dumps({"ok": False, "error": msg}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 2

    result = check_links(root, set(args.skip))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"validate_links: {status} "
            f"({result['checked_files']} files, {result['checked_links']} links, "
            f"{len(result['broken_links'])} broken)"
        )
        for item in result["broken_links"]:
            print(f"  BROKEN {item['file']}:{item['line']} -> {item['target']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
