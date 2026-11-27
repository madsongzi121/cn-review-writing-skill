#!/usr/bin/env python3
"""Validate a DSH SKILL.md: frontmatter `name` (kebab-case) and `description`.

Pure stdlib (no PyYAML needed): parses the leading `---` frontmatter block as
flat `key: value` lines, which is sufficient for the fields this skill uses.

Exit 0 when valid; exit 1 with a message otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_DESCRIPTION = 500


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("frontmatter 未闭合（缺少第二个 `---`）")

    data: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        data[key.strip()] = value.strip()
    return data


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"文件不存在: {path}"]
    text = path.read_text(encoding="utf-8")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        return [str(exc)]

    name = fm.get("name", "")
    description = fm.get("description", "")

    if not name:
        errors.append("缺少 frontmatter `name`")
    elif not KEBAB_RE.match(name):
        errors.append(f"`name` 不是 kebab-case: {name!r}")
    if not description:
        errors.append("缺少 frontmatter `description`")
    elif len(description) > MAX_DESCRIPTION:
        errors.append(f"`description` 超长: {len(description)} > {MAX_DESCRIPTION}")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: validate_skill.py <SKILL.md>", file=sys.stderr)
        return 2
    errors = validate(Path(sys.argv[1]))
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"OK: {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
