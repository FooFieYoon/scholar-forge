# ScholarForge / 学术匠心工坊

> 作者自建的 WorkBuddy AI 技能合集，覆盖学术写作、AIGC 降重、PPT 与多模态生成、文档处理、知识管理和技能管理；同时收录 34 个第三方科研技能合集，保留原始来源与许可信息。

[![Skills](https://img.shields.io/badge/Skills-52-blue)](skills/)
[![Stars](https://img.shields.io/github/stars/FooFieYoon/scholar-forge?style=social)](https://github.com/FooFieYoon/scholar-forge)
[![Commits](https://img.shields.io/github/commit-activity/m/FooFieYoon/scholar-forge)](https://github.com/FooFieYoon/scholar-forge)

---

## 简介

本仓库收录作者自行创建的 **18 个 AI 技能**，并原样收录 **34 个第三方技能合集**，共 52 个顶层技能目录。每个技能以 `SKILL.md` 定义触发条件与工作流程，并可按需附带 `references/`、`scripts/`、`assets/`、`agents/` 等目录。适用于 WorkBuddy、Codex 等支持自定义技能指令的平台。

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

## 收录的第三方技能合集

以下 34 个合集 **原样收录**，保留原始目录结构、作者署名与许可信息；它们不是作者自建技能。Nature Skills 系列来源为 `Yuan1z0825/nature-skills`，个别技能保留独立上游仓库与许可，详情见各技能的 `SKILL.md` / `README.md`。

### 科研综合与工作流

| 合集 | 用途 | 来源 |
|---|---|---|
| [`academic-research-skills-codex`](skills/academic-research-skills-codex/) | ARS 学术研究全流程：深度研究、论文写作、多视角审稿、流水线编排。 | Imbad0202/academic-research-skills |
| [`aris`](skills/aris/) | ARIS 自动化科研工作流（197 个子技能）：检索、创意、实验、审稿、写作与专利。 | wanshuiyin/Auto-claude-code-research-in-sleep |
| [`auto-empirical-research-skills`](skills/auto-empirical-research-skills/) | 实证研究全流程技能目录，涵盖因果推断、计量复现与论文产出。 | brycewang-stanford/Auto-Empirical-Research-Skills（CC-BY-SA-4.0） |
| [`claude-scholar`](skills/claude-scholar/) | 半自动科研助手（46 个子技能）：构思、Zotero、Obsidian、实验与写作。 | Galaxy-Dawn/claude-scholar |
| [`scientific-agent-skills`](skills/scientific-agent-skills/) | 科研技能合集（177 个子技能）：生信、化学、医学影像、机器学习与材料等。 | K-Dense-AI/scientific-agent-skills |
| [`nature-literature-pipeline`](skills/nature-literature-pipeline/) | 自动化文献发现流水线：多源检索、六维评分、精读与归档。 | Nature Skills 系列 |
| [`nature-shared`](skills/nature-shared/) | Nature Skills 内部共享参考包，供其他 Nature 技能按需加载。 | Nature Skills 系列 |
| [`nature-skills`](skills/nature-skills/) | Nature Skills 总合集（24 个子技能）：科研图、写作、审稿、检索与转换。 | Nature Skills 系列 |

### 论文写作、阅读与润色

| 合集 | 用途 | 来源 |
|---|---|---|
| [`academic-humanizer`](skills/academic-humanizer/) | 学术英文与基金申请文本润色，保持作者声音和证据边界。 | 见技能内文档（MIT） |
| [`deeppapernote`](skills/deeppapernote/) | 单篇论文深读笔记，证据充分、图表可溯源、可沉淀到 Obsidian。 | 917Dhj/DeepPaperNote |
| [`research-paper-writing`](skills/research-paper-writing/) | 论文各章节写作、段落衔接、claim-evidence 对齐与投稿前自审。 | pengsida/learning_research |
| [`paper-craft-skills`](skills/paper-craft-skills/) | 论文视觉化：方法图解、AIGC 幻灯片、深度长文与漫画式解读。 | zsyggg/paper-craft-skills |
| [`nature-writing`](skills/nature-writing/) | 从作者证据起草或重构论文论证、章节与首次投稿材料。 | Nature Skills 系列 |
| [`nature-polishing`](skills/nature-polishing/) | 学术论文语言润色、翻译、精简与 LaTeX 排版修正。 | Nature Skills 系列 |
| [`nature-reader`](skills/nature-reader/) | 中英对照论文精读，图文公式对齐并保留出处。 | Nature Skills 系列 |
| [`nature-paper-xray`](skills/nature-paper-xray/) | 深度拆解单篇论文的真实研究路径、关键公式与证据边界。 | Nature Skills 系列 |
| [`nature-paper-card`](skills/nature-paper-card/) | 单篇论文精读卡：方法、实验到主张的证据链与局限。 | Nature Skills 系列 |
| [`nature-response`](skills/nature-response/) | 审稿意见回复、返修信与逐点回复草稿的起草和审计。 | Nature Skills 系列 |
| [`nature-reviewer`](skills/nature-reviewer/) | 基于证据的模拟同行评审，覆盖意义、有效性与主要问题。 | Nature Skills 系列 |
| [`nature-ref-verifier`](skills/nature-ref-verifier/) | 参考文献多源交叉验证，核对作者、年份、卷期与 DOI。 | Nature Skills 系列 |
| [`nature-social-science`](skills/nature-social-science/) | 社科选题构思、文献梳理、论证组织与学术表达。 | Nature Skills 系列 |
| [`nature-statistics`](skills/nature-statistics/) | 审稿统计报告，检查实验单位、重复、不确定性与图表统计。 | Nature Skills 系列 |
| [`nature-proposal-writer`](skills/nature-proposal-writer/) | 研究计划、开题报告与项目申请书的撰写和审计。 | Nature Skills 系列 |
| [`nature-experiment-log`](skills/nature-experiment-log/) | 实验日志标准化，支持图片、语音和文字输入并可选集成飞书/Obsidian。 | Nature Skills 系列 |

### 文献、数据与全文获取

| 合集 | 用途 | 来源 |
|---|---|---|
| [`nature-academic-search`](skills/nature-academic-search/) | 多源文献检索、引文核对、参考文献管理与 MeSH 策略。 | Nature Skills 系列 |
| [`nature-citation`](skills/nature-citation/) | Nature/CNS 系列支撑文献查找、主张到来源映射与导出。 | Nature Skills 系列 |
| [`nature-data`](skills/nature-data/) | 数据/代码可用性声明、数据仓库选择与 FAIR 元数据。 | Nature Skills 系列 |
| [`nature-downloader`](skills/nature-downloader/) | 合规获取学术全文、机构访问、开放获取与支持材料下载。 | Nature Skills 系列 |

### 可视化、演示与格式转换

| 合集 | 用途 | 来源 |
|---|---|---|
| [`nature-figure`](skills/nature-figure/) | Python/R 科研配图的创建、修订、审计与投稿级导出。 | Nature Skills 系列 |
| [`nature-image2ppt`](skills/nature-image2ppt/) | 图片、截图或扫描 PPT 重建为对象级可编辑 PowerPoint。 | Paul-Jeo/Image2PPT |
| [`nature-paper-to-patent`](skills/nature-paper-to-patent/) | 论文或发明材料转为中文发明专利交底书与技术披露书。 | Nature Skills 系列 |
| [`nature-paper-trans`](skills/nature-paper-trans/) | 英文论文 PDF 逐页翻译为保留版式的中文图片型 PDF。 | Yuan1z0825/nature-skills |
| [`nature-paper2ppt`](skills/nature-paper2ppt/) | 论文或阅读笔记生成中文学术 PPTX，含原图与演讲备注。 | Nature Skills 系列 |
| [`nature-paper2word`](skills/nature-paper2word/) | 学术 Markdown 导出为符合期刊/学位规范的 Word 文档。 | ls-open/md-to-word |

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

- 作者自建技能与第三方收录合集在 `skills/` 下平铺存放；第三方合集保持原始目录结构和来源信息，不视为作者原创。
- `aigc-dedup-workflow` 是调度层，实际改写依赖本机已安装的下游降重技能。
- 第三方合集的许可与作者以各自 `SKILL.md` / `README.md` / `LICENSE` 为准；使用前请遵守原始许可。
- 各技能的触发词、步骤与依赖以对应 `SKILL.md` 为准。

---

## 更新日志

- **2026-12-03**：同步 18 个自建技能；新增 `aigc-dedup-workflow`；重写 README 为简明技能索引。
- **2026-12-03**：原样收录 34 个第三方技能合集（约 623 MB、16489 个文件），新增“收录的第三方技能合集”章节并保留来源信息。
