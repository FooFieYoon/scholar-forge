# ScholarForge / 学术匠心工坊

> 作者自建的 WorkBuddy AI 技能合集，覆盖学术写作、AIGC 降重、PPT 与多模态生成、文档处理、知识管理和技能管理。

[![Skills](https://img.shields.io/badge/Skills-18-blue)](skills/)
[![Stars](https://img.shields.io/github/stars/FooFieYoon/scholar-forge?style=social)](https://github.com/FooFieYoon/scholar-forge)
[![Commits](https://img.shields.io/github/commit-activity/m/FooFieYoon/scholar-forge)](https://github.com/FooFieYoon/scholar-forge)

---

## 简介

本仓库收录作者自行创建的 **18 个 AI 技能**。每个技能以 `SKILL.md` 定义触发条件与工作流程，并可按需附带 `references/`、`scripts/`、`assets/`、`agents/` 等目录。适用于 WorkBuddy、Codex 等支持自定义技能指令的平台。

---

## 技能一览

### 学术写作与教研

| 技能 | 用途 |
|---|---|
| [`academic-conference-paper-writer`](skills/academic-conference-paper-writer/) | 根据会议通知与往届文集风格，完成选题、检索、论文写作、图表设计与 Word 排版。 |
| [`academic-paper-writer`](skills/academic-paper-writer/) | 多学科期刊论文、会议论文、研究报告的端到端写作，含选题、大纲、逐章生成与参考文献。 |
| [`edu-research-paper`](skills/edu-research-paper/) | 教师教研论文与课题报告写作指导，覆盖选题、框架、正文规范、图表与自查。 |
| [`aigc-dedup-workflow`](skills/aigc-dedup-workflow/) | AIGC 降重总控：按检测报告分派工具、三轮改写、格式保留回写、硬约束自检与复测门禁。 |

### 内容优化与改写

| 技能 | 用途 |
|---|---|
| [`paperyy-aigc-rewrite`](skills/paperyy-aigc-rewrite/) | 针对 PaperYY 检测规则的论文人工化改写，保留 DOCX 格式、数据与参考文献。 |

### PPT 与多模态生成

| 技能 | 用途 |
|---|---|
| [`academic-ppt-generator`](skills/academic-ppt-generator/) | 从论文或讲稿生成学术汇报 PPT，含 300DPI 图表、版式模板与 Visual QA。 |
| [`agnes-image-video`](skills/agnes-image-video/) | 调用 Agnes AI 进行文生图、图生图、文生视频与图生视频。 |
| [`sensenova-image`](skills/sensenova-image/) | 使用 SenseNova U1 Fast 生成中文信息图、知识图解、海报与图表。 |
| [`video-slide-replica`](skills/video-slide-replica/) | 从教学视频反向复刻可编辑 PPTX：切页、样式提取、python-pptx 重建与 OCR 回验。 |

### 知识产权与文档处理

| 技能 | 用途 |
|---|---|
| [`project-softcopyright-generator`](skills/project-softcopyright-generator/) | 扫描本地项目，生成软著申请所需的系统说明、源代码文档与申请信息。 |
| [`docx-gongwen-reformat`](skills/docx-gongwen-reformat/) | 将既有 DOCX 长文按公文格式全文重排，统一版式、标题、表格与页码。 |
| [`docx-surgical-revision`](skills/docx-surgical-revision/) | 保持原格式按评审意见定向修订 DOCX，并逐段 diff 验收。 |
| [`homework-grader`](skills/homework-grader/) | 从课程材料动态提取评分规则，批量批改作业并生成 Excel 报告。 |

### 知识管理

| 技能 | 用途 |
|---|---|
| [`image-knowledge-extractor`](skills/image-knowledge-extractor/) | 批量 OCR 图片，按类别或标签整理，输出 Markdown、Notion 或 Obsidian。 |
| [`image-knowledge-ocr-ima`](skills/image-knowledge-ocr-ima/) | 图片 OCR 后分类整理为知识笔记，并上传至 IMA 知识库。 |
| [`image-knowledge-ocr`](skills/image-knowledge-ocr/) | 旧版 IMA 图片 OCR 兼容工作流，仅在用户显式调用时使用。 |

### 技能管理

| 技能 | 用途 |
|---|---|
| [`backup-skills-to-github`](skills/backup-skills-to-github/) | 扫描用户技能并增量备份到 GitHub 仓库，只向 README 追加新条目。 |
| [`github-skill-installer`](skills/github-skill-installer/) | 从 GitHub 仓库批量安装第三方技能，并执行目录校验与安全审计。 |

---

## 目录结构

```text
skills/<skill-name>/
├── SKILL.md          # 触发条件与工作流（必需）
├── references/       # 规则、模板、格式参考（可选）
├── scripts/          # 可执行脚本（可选）
├── assets/           # 模板与资源（可选）
└── agents/           # 平台适配配置（可选）
```

---

## 安装与使用

1. 克隆仓库：

   ```bash
   git clone https://github.com/FooFieYoon/scholar-forge.git
   ```

2. 将需要的 `skills/<技能名>` 目录复制到平台的技能目录，例如 WorkBuddy 的 `~/.workbuddy-ai/skills/`。

3. 在对话中用触发词调用，例如「学术论文写作」「降 AIGC」「按公文格式排版」「图片 OCR」。

4. 含脚本的技能可能需要额外 Python 依赖；API 密钥通过环境变量配置（如 `AGNES_API_KEY`、`SENSENOVA_API_KEY`），不要写入仓库。

---

## 说明

- 本仓库只收录作者自建技能；从 GitHub 安装的第三方技能包不包含在内。
- `aigc-dedup-workflow` 是调度层，实际改写依赖本机已安装的下游降重技能。
- 各技能的触发词、步骤与依赖以对应 `SKILL.md` 为准。

---

## 更新日志

- **2026-12-03**：同步 18 个自建技能；新增 `aigc-dedup-workflow`；重写 README 为简明技能索引。
