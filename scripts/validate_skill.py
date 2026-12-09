#!/usr/bin/env python3
"""Validate TestWise Agent Skill structure, frontmatter, and progressive disclosure.

Usage:
    python scripts/validate_skill.py [ROOT] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_LINES = 250
MAX_BYTES = 15000
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".agents"}
MACHINE_PATH_RE = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/|/home/)")


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    """Parse YAML-subset frontmatter delimited by --- using stdlib only."""
    errors: list[str] = []
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text, ["SKILL.md must start with YAML frontmatter '---'."]
    lines = text.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text, ["SKILL.md frontmatter is missing closing '---'."]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict = {}
    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw.startswith((" ", "\t")):
            errors.append(f"Unexpected indentation in frontmatter line {i + 2}: {raw}")
            i += 1
            continue
        if ":" not in raw:
            errors.append(f"Invalid frontmatter line {i + 2}: {raw}")
            i += 1
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">-", ">", "|-", "|"):
            fold = val.startswith(">")
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith((" ", "\t")) or not fm_lines[i].strip()):
                block.append(fm_lines[i].strip())
                i += 1
            data[key] = (" ".join(b for b in block if b) if fold else "\n".join(block)).strip()
            continue
        if val == "":
            nested: dict[str, str] = {}
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith((" ", "\t")) or not fm_lines[i].strip()):
                sub = fm_lines[i].strip()
                if sub and not sub.startswith("#") and ":" in sub:
                    sk, sv = sub.split(":", 1)
                    nested[sk.strip()] = sv.strip().strip("\"'")
                i += 1
            data[key] = nested
            continue
        data[key] = val.strip("\"'")
        i += 1
    return data, body, errors


def iter_outside_fences(text: str):
    """Yield (lineno, line) outside variable-length Markdown code fences."""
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


def validate_skill(root: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    if not root.exists() or not root.is_dir():
        return {"ok": False, "errors": [f"Root is not an existing directory: {root}"], "warnings": []}

    skill_path = root / "SKILL.md"
    if not skill_path.is_file():
        return {"ok": False, "errors": [f"Missing SKILL.md in {root}"], "warnings": []}

    raw_bytes = skill_path.read_bytes()
    text = raw_bytes.decode("utf-8", errors="replace")
    line_count = len(text.splitlines())
    byte_count = len(raw_bytes)

    fm, body, fm_errors = parse_frontmatter(text)
    errors.extend(fm_errors)

    name = fm.get("name", "")
    if not isinstance(name, str) or not name:
        errors.append("Frontmatter 'name' is required.")
    else:
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(f"Frontmatter 'name' must match ^[a-z0-9]+(-[a-z0-9]+)*$ (<=64 chars): {name!r}")
        if name != "testwise":
            errors.append(f"Frontmatter 'name' must be 'testwise', got {name!r}")
        if root.resolve().name.lower() not in ("testwise",) and root.resolve().name != name:
            warnings.append(f"Directory name {root.resolve().name!r} differs from skill name {name!r}.")

    desc = fm.get("description", "")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("Frontmatter 'description' is required and non-empty.")
    elif len(desc) > 1024:
        errors.append(f"Frontmatter 'description' exceeds 1024 chars ({len(desc)}).")

    compat = fm.get("compatibility", "")
    if isinstance(compat, str) and len(compat) > 500:
        errors.append(f"Frontmatter 'compatibility' exceeds 500 chars ({len(compat)}).")

    if line_count > MAX_LINES:
        errors.append(f"SKILL.md exceeds {MAX_LINES} lines ({line_count}).")
    if byte_count > MAX_BYTES:
        errors.append(f"SKILL.md exceeds {MAX_BYTES} bytes ({byte_count}).")

    required_tokens = [
        ("Safety-first principle", ["Safety over optimization", "Safety-First"]),
        ("Stage checks", ["Stage Check 1", "Stage Check 2", "Stage Check 3", "Stage Check 4", "Stage Check 5"]),
        ("Testing hierarchy L1-L4", ["L1", "L2", "L3", "L4"]),
        ("All 6 classifications", ["REQUIRED", "VALUABLE", "REDUNDANT", "LOW-VALUE", "DEFERRED", "BLOCKED"]),
        ("E2E decision gate", ["UNNECESSARY", "OPTIONAL", "REQUIRED", "BLOCKED", "ESCALATED"]),
        ("Guardrails", ["Guardrails"]),
        ("References", ["References"]),
    ]
    for label, tokens in required_tokens:
        if not all(tok in body for tok in tokens):
            missing = [t for t in tokens if t not in body]
            errors.append(f"SKILL.md missing required {label} tokens: {missing}")

    for req_dir in ("references", "templates", "scripts"):
        d = root / req_dir
        if not d.is_dir():
            errors.append(f"Missing required directory: {req_dir}/")
        elif not any(d.iterdir()):
            errors.append(f"Required directory is empty: {req_dir}/")

    for folder in ("references", "templates"):
        d = root / folder
        if d.is_dir():
            for md in sorted(d.glob("*.md")):
                rel = f"{folder}/{md.name}"
                if rel not in body:
                    errors.append(f"Unreferenced {folder} file in SKILL.md: {rel}")

    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file():
            if path.stat().st_size == 0:
                errors.append(f"Empty 0-byte file detected: {path.relative_to(root).as_posix()}")
                continue
            if path.suffix.lower() in (".md", ".txt", ".py", ".json"):
                content = path.read_text(encoding="utf-8", errors="replace")
                stripped = content.strip()
                if stripped in ("TODO", "TBD", "PLACEHOLDER"):
                    errors.append(f"Placeholder-only file detected: {path.relative_to(root).as_posix()}")
                if path.suffix.lower() == ".md":
                    for lineno, line in iter_outside_fences(content):
                        if MACHINE_PATH_RE.search(line):
                            errors.append(
                                f"Machine-specific path in {path.relative_to(root).as_posix()}:{lineno}"
                            )

    return {
        "ok": len(errors) == 0,
        "skill_name": name,
        "skill_lines": line_count,
        "skill_bytes": byte_count,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate TestWise skill structure and metadata.")
    parser.add_argument("root", nargs="?", default=".", help="Path to the TestWise skill root.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not root.exists() or not root.is_dir():
        msg = f"Invalid root directory: {args.root}"
        if args.json:
            print(json.dumps({"ok": False, "errors": [msg]}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 2

    result = validate_skill(root)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"validate_skill: {status} (SKILL.md: {result.get('skill_lines')} lines, {result.get('skill_bytes')} bytes)")
        for w in result["warnings"]:
            print(f"  WARN: {w}")
        for e in result["errors"]:
            print(f"  ERROR: {e}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
