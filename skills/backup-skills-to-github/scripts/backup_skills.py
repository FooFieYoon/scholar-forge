#!/usr/bin/env python3
"""
Backup original skills to a GitHub source repository via REST API.
Avoids git clone/push on Windows (schannel / sandbox issues).

README 更新策略：增量模式（每次只添加新 skill 条目，保留已有内容不变）。

Usage:
    python3 backup_skills.py <owner>/<repo> [--dir <subdir>] [--all] [--optimize]

Examples:
    python3 backup_skills.py FooFieYoon/codex-skills --all
    python3 backup_skills.py FooFieYoon/codex-skills --skill my-skill
"""
import os
import sys
import json
import base64
import argparse
import subprocess
import urllib.request
import urllib.error
import re

from scan_skills import read_frontmatter, resolve_skills_dir, scan_skills

SKILLS_DIR = resolve_skills_dir()


def get_gh_token():
    result = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    token = result.stdout.strip()
    if not token:
        print("ERROR: Not logged into GitHub. Run: gh auth login --web")
        sys.exit(1)
    return token


def make_headers(token):
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json",
    }


def api_request(url, method="GET", data=None, headers=None):
    """Make a GitHub API request. Returns (response_dict, error_dict)."""
    req = urllib.request.Request(url, headers=headers, method=method)
    if data is not None:
        req.data = json.dumps(data).encode("utf-8")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read()), None
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read())
        except Exception:
            err = {"message": str(e)}
        return None, err


def scan_original_skills():
    """Scan SKILLS_DIR for direct child folders containing valid skills."""
    return [skill["name"] for skill in scan_skills(SKILLS_DIR)]


def collect_skill_files(skill_name):
    """Collect all files under a skill directory."""
    if not re.fullmatch(r"[a-z0-9-]+", skill_name):
        raise ValueError(f"Invalid skill name: {skill_name}")
    skill_path = os.path.join(SKILLS_DIR, skill_name)
    if not os.path.isfile(os.path.join(skill_path, "SKILL.md")):
        raise ValueError(f"Skill not found: {skill_name}")
    files = []
    for root, dirs, fnames in os.walk(skill_path):
        dirs[:] = [item for item in dirs if item not in {".git", "__pycache__"}]
        for fname in fnames:
            if fname in {".DS_Store", "Thumbs.db"} or fname.endswith((".pyc", ".pyo")):
                continue
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, SKILLS_DIR).replace(os.sep, "/")
            files.append((rel, fpath))
    return files


def upload_file(repo, file_rel, file_local, headers, subdir=""):
    """Upload a single file to GitHub via REST API."""
    repo_path = f"{subdir}/{file_rel}" if subdir else file_rel
    repo_path = repo_path.lstrip("/")
    url = f"https://api.github.com/repos/{repo}/contents/{repo_path}"

    with open(file_local, "rb") as f:
        content_bytes = f.read()
    content_b64 = base64.b64encode(content_bytes).decode("utf-8")

    # Check if file exists (to get SHA for update)
    _, err = api_request(url, "GET", headers=headers)
    if err and err.get("message", "").startswith("Not Found"):
        data = {"message": f"Add {repo_path}", "content": content_b64}
        _, err = api_request(url, "PUT", data=data, headers=headers)
        if err:
            print(f"  FAIL (create): {repo_path} — {err.get('message')}")
            return False
        print(f"  Created: {repo_path}")
        return True
    else:
        existing, _ = api_request(url, "GET", headers=headers)
        sha = existing.get("sha", "")
        data = {"message": f"Update {repo_path}", "content": content_b64, "sha": sha}
        _, err = api_request(url, "PUT", data=data, headers=headers)
        if err:
            print(f"  FAIL (update): {repo_path} — {err.get('message')}")
            return False
        print(f"  Updated: {repo_path}")
        return True


def get_skill_description(skill_name):
    """Extract description from a skill's SKILL.md frontmatter."""
    skill_md_path = os.path.join(SKILLS_DIR, skill_name, "SKILL.md")
    try:
        return read_frontmatter(skill_md_path).get("description", "")
    except (OSError, UnicodeError):
        pass
    return ""


def build_initial_readme(skills):
    """Build a fresh README from scratch (used only when README doesn't exist yet)."""
    rows = []
    for s in sorted(skills):
        desc = get_skill_description(s)
        rows.append(f"| `{s}` | {desc} |")
    skills_table = "\n".join(rows)

    return f"""# Codex Skills

> FooFieYoon 的个人 Codex Skill 源仓库。

---

## 包含的 Skills

| Skill 名称 | 功能说明 |
|---|---|
{skills_table}

---

> 本 README 由备份脚本自动生成。完整文档和详细使用说明请参阅仓库主 README。
> 仓库地址：[github.com/FooFieYoon/codex-skills](https://github.com/FooFieYoon/codex-skills)

---
*Maintained by FooFieYoon*
"""


def parse_existing_skills_from_readme(readme_text):
    """Parse skill names already listed in the README skills table.
    Returns set of skill names found."""
    existing = set()
    for line in readme_text.splitlines():
        m = re.match(r'^\|\s*`([^`]+)`\s*\|', line)
        if m:
            existing.add(m.group(1))
    return existing


def generate_readme_incremental(existing_readme, new_skills):
    """Incrementally add new skill entries to existing README.
    Only adds rows for skills NOT already in the table. Preserves all other content."""
    existing_skills = parse_existing_skills_from_readme(existing_readme)
    truly_new = sorted([s for s in new_skills if s not in existing_skills])

    if not truly_new:
        return None  # Nothing to add

    # Build new table rows
    new_rows = []
    for s in truly_new:
        desc = get_skill_description(s)
        new_rows.append(f"| `{s}` | {desc} |")

    # Find the last table row position (after the header row)
    lines = existing_readme.splitlines()
    last_skill_row = -1
    for i, line in enumerate(lines):
        if re.match(r'^\|\s*`[^`]+`\s*\|', line):
            last_skill_row = i

    if last_skill_row >= 0:
        # Insert new rows after the last existing skill row
        lines = lines[:last_skill_row + 1] + new_rows + lines[last_skill_row + 1:]
    else:
        # No skill table found — append one before the footer
        footer_marker = "> 本 README 由备份脚本自动生成"
        inserted = False
        for i, line in enumerate(lines):
            if footer_marker in line:
                # Insert skills table section before footer
                table_section = [
                    "",
                    "## 包含的 Skills",
                    "",
                    "| Skill 名称 | 功能说明 |",
                    "|---|---|",
                ] + new_rows + [""]
                lines = lines[:i] + table_section + lines[i:]
                inserted = True
                break
        if not inserted:
            # Just append at end
            table_section = [
                "",
                "## 包含的 Skills",
                "",
                "| Skill 名称 | 功能说明 |",
                "|---|---|",
            ] + new_rows + [""]
            lines = lines + table_section

    new_readme = "\n".join(lines)
    print(f"  README: adding {len(truly_new)} new skill(s): {', '.join(truly_new)}")
    return new_readme


def upload_readme_incremental(repo, headers, skills):
    """Fetch existing README, incrementally add new skill entries, upload."""
    url = f"https://api.github.com/repos/{repo}/contents/README.md"
    existing, err = api_request(url, "GET", headers=headers)

    if err and err.get("message", "").startswith("Not Found"):
        # README doesn't exist — create from scratch
        readme_content = build_initial_readme(skills)
        data = {"message": "Add README.md", "content": base64.b64encode(readme_content.encode("utf-8")).decode("utf-8")}
        _, put_err = api_request(url, "PUT", data=data, headers=headers)
        if put_err:
            print(f"  README create FAIL: {put_err.get('message')}")
            return False
        print("  README.md created (initial)")
        return True

    # README exists — incremental update
    existing_content = base64.b64decode(existing["content"]).decode("utf-8")
    new_content = generate_readme_incremental(existing_content, skills)

    if new_content is None:
        print("  README already up to date (no new skills to add)")
        return True

    content_b64 = base64.b64encode(new_content.encode("utf-8")).decode("utf-8")
    data = {
        "message": "Add new skills to README (incremental)",
        "content": content_b64,
        "sha": existing["sha"],
    }
    _, put_err = api_request(url, "PUT", data=data, headers=headers)
    if put_err:
        print(f"  README update FAIL: {put_err.get('message')}")
        return False
    print("  README.md updated (incremental)")
    return True


def main():
    global SKILLS_DIR

    parser = argparse.ArgumentParser(description="Backup Codex skills to GitHub")
    parser.add_argument("repo", help="GitHub repo, e.g. owner/repo")
    parser.add_argument("--dir", default="skills", help="Subdirectory in repo (default: skills)")
    parser.add_argument("--all", action="store_true", help="Auto-scan and upload all valid user skills")
    parser.add_argument("--skill", action="append", help="Specify skill name(s) to upload")
    parser.add_argument("--path", help="Override the local Codex skills directory")
    parser.add_argument("--dry-run", action="store_true", help="List planned writes without calling GitHub")
    args = parser.parse_args()

    SKILLS_DIR = resolve_skills_dir(args.path)
    if not os.path.isdir(SKILLS_DIR):
        print(f"ERROR: Skills directory not found: {SKILLS_DIR}")
        sys.exit(1)

    # Determine skills to upload
    if args.all:
        skills = scan_original_skills()
        if not skills:
            print("No valid user skills found.")
            sys.exit(0)
        print(f"Found {len(skills)} user skill(s): {', '.join(skills)}")
    elif args.skill:
        skills = args.skill
    else:
        print("ERROR: Specify --all or --skill <name>")
        sys.exit(1)

    # Collect all files
    all_files = []
    for skill in skills:
        files = collect_skill_files(skill)
        all_files.extend(files)
        print(f"  {skill}: {len(files)} file(s)")

    if not all_files:
        print("No files to upload.")
        sys.exit(0)

    print(f"\nTotal files to upload: {len(all_files)}")

    if args.dry_run:
        print("\nPlanned repository writes:")
        for rel, _local in all_files:
            repo_path = f"{args.dir}/{rel}" if args.dir else rel
            print(f"  - {repo_path.lstrip('/')}")
        print("  - README.md (incremental update if needed)")
        print("\nDry run only; no GitHub API calls were made.")
        return

    token = get_gh_token()
    headers = make_headers(token)

    # Upload each file
    ok = 0
    fail = 0
    for rel, local in all_files:
        if upload_file(args.repo, rel, local, headers, subdir=args.dir):
            ok += 1
        else:
            fail += 1

    # Upload README (incremental — only adds new skill entries)
    print("\nUpdating README.md (incremental)...")
    upload_readme_incremental(args.repo, headers, skills)

    print(f"\nDone! Success: {ok}, Failed: {fail}")
    print(f"Repo: https://github.com/{args.repo}")


if __name__ == "__main__":
    main()
