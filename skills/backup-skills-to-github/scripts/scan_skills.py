#!/usr/bin/env python3
"""
Scan a Codex user skills directory and list valid skill folders.

Usage:
    python3 scan_skills.py
    python3 scan_skills.py --json
    python3 scan_skills.py --path /custom/skills/path
"""
import os
import sys
import re
import json
import argparse


def resolve_skills_dir(path=None):
    """Resolve the active user skills directory with Codex-compatible fallbacks."""
    if path:
        return os.path.abspath(os.path.expanduser(path))

    candidates = []
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        candidates.append(os.path.join(codex_home, "skills"))
    candidates.extend(
        [
            os.path.expanduser("~/.codex/skills"),
            os.path.expanduser("~/.agents/skills"),
        ]
    )
    return next((item for item in candidates if os.path.isdir(item)), candidates[0])


DEFAULT_SKILLS_DIR = resolve_skills_dir()


def read_frontmatter(skill_md):
    """Read the simple YAML fields used by Codex skills without extra dependencies."""
    with open(skill_md, "r", encoding="utf-8") as handle:
        content = handle.read()
    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}

    fields = {}
    current_key = None
    for line in match.group(1).splitlines():
        if line and not line[0].isspace() and ":" in line:
            key, value = line.split(":", 1)
            current_key = key.strip()
            value = value.strip().strip("\"'")
            fields[current_key] = "" if value in {">", ">-", "|", "|-"} else value
        elif current_key and line[:1].isspace():
            fields[current_key] = f"{fields[current_key]} {line.strip()}".strip()
    return fields


def scan_skills(skills_dir):
    """List direct child folders that contain a valid SKILL.md."""
    results = []
    if not os.path.isdir(skills_dir):
        return results

    for entry in sorted(os.scandir(skills_dir), key=lambda item: item.name.lower()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        skill_md = os.path.join(entry.path, "SKILL.md")
        if not os.path.isfile(skill_md):
            continue
        try:
            frontmatter = read_frontmatter(skill_md)
        except (OSError, UnicodeError):
            continue
        if frontmatter.get("name") and frontmatter.get("description"):
            results.append(
                {
                    "name": entry.name,
                    "path": entry.path,
                    "description": frontmatter["description"],
                }
            )
    return results


def main():
    parser = argparse.ArgumentParser(description="Scan Codex user skills")
    parser.add_argument("--path", default=DEFAULT_SKILLS_DIR, help="Skills directory path")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    skills = scan_skills(resolve_skills_dir(args.path))
    if args.json:
        print(json.dumps(skills, ensure_ascii=False, indent=2))
    else:
        if not skills:
            print("No valid user skills found.")
            sys.exit(0)
        print(f"Found {len(skills)} user skill(s):\n")
        for s in skills:
            print(f"  - {s['name']}")
            if s["description"]:
                desc = s["description"][:80] + ("..." if len(s["description"]) > 80 else "")
                print(f"    {desc}")
        print(f"\nTotal: {len(skills)} skill(s)")


if __name__ == "__main__":
    main()
