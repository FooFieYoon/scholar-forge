---
name: backup-skills-to-github
description: >-
  将当前 Codex 用户 Skills 增量备份到指定 GitHub 仓库。仅当用户明确要求"备份 skills"、"上传 skills 到 GitHub"或"sync skills"时使用；执行前确认目标仓库和待上传清单。自动扫描含有效 SKILL.md 的用户 Skill，通过 GitHub API 上传文件，并只向 README 追加新条目。
---

# Backup Skills to GitHub

将当前 Codex 用户 Skills 备份到专用 GitHub 源仓库。

**核心原则：README 增量更新** — 每次备份只添加新 skill 条目到仓库 README，已有内容和手动撰写的部分完全保留不动。

## 触发条件

- 用户说"备份我的 skills"、"备份 skill"
- 用户说"上传 skills 到 github"、"sync to github"
- 用户说"把我的 skills 推送到远程仓库"

## 工作流程

### 第一步：扫描原创 Skills

运行 `scripts/scan_skills.py`。脚本优先读取 `$CODEX_HOME/skills`，随后兼容 `~/.codex/skills` 与 `~/.agents/skills`，并列出含有效 `SKILL.md` 的直接子目录：

```bash
python scripts/scan_skills.py
```

### 第二步：检查 GitHub 认证

```bash
gh auth status
```

未登录时提示用户在终端运行 `gh auth login --web --hostname github.com` 完成授权。

### 第三步：上传文件

先执行预览，向用户展示目标仓库、Skill 清单和文件数量：

```bash
python scripts/backup_skills.py FooFieYoon/codex-skills --all --dry-run
```

用户确认后，再使用同一脚本通过 GitHub REST API 上传文件：

```bash
# 上传所有原创 skill（推荐）
python scripts/backup_skills.py FooFieYoon/codex-skills --all

# 上传指定 skill
python scripts/backup_skills.py FooFieYoon/codex-skills --skill project-softcopyright-generator
```

脚本自动完成：
1. 读取所选用户 Skill 文件，并排除缓存与临时文件
2. Base64 编码内容
3. 通过 `gh api --method PUT` 上传到仓库
4. 如果文件已存在则更新（带 SHA）
5. **增量更新 README.md**：读取现有 README → 解析已有 skill 列表 → 仅追加新条目

### 第四步（可选）：优化仓库结构

上传完成后，若需整理目录结构，运行：

```bash
python scripts/optimize_layout.py FooFieYoon/codex-skills
```

将散落在根目录的 skill 移动到 `skills/` 子目录，同样采用增量 README 更新。

## README 增量更新机制

这是本技能最重要的设计原则：

```
已有 README 内容（手动撰写 + 历史自动生成）
    ↓ 读取
解析现有 skill 表格 → 提取已有 skill 名称集合
    ↓ 对比
本次上传的 skills 中哪些不在已有集合中
    ↓ 追加
只在表格末尾追加新条目，其余内容完全不触碰
```

**不会做的事**：全量重写 README、覆盖手动撰写的说明文字、重新排序已有条目。

## 文件说明

| 文件 | 用途 |
|---|---|
| `scripts/scan_skills.py` | 扫描并列出所有有效用户 Skill |
| `scripts/backup_skills.py` | 通过 API 上传文件 + 增量更新 README |
| `scripts/optimize_layout.py` | 整理仓库目录结构 + 增量更新 README |
| `references/github_api_notes.md` | GitHub REST API 使用要点 |

## 注意事项

- **README 增量模式**：不会覆盖已有内容，每次只追加新 skill
- **不要在 `/tmp` 写临时文件**，Windows 沙箱会拦截 —— 改用项目目录或直接使用内存
- **默认使用 GitHub REST API**，避免让备份流程依赖本地 clone/push 状态
- **写入前确认**：执行上传或目录迁移前，先展示仓库、Skill 和文件清单
- **`gh api` 上传大文件前先检查是否已存在**（GET 获取 SHA，再 PUT 更新）
- 默认目标仓库：`FooFieYoon/codex-skills`

## 一键运行

```bash
python scripts/backup_skills.py FooFieYoon/codex-skills --all
```
