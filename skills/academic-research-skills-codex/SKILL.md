---
name: academic-research-skills-codex
description: ARS 学术研究全流程技能包（Codex 版）：深度研究、论文写作、多视角审稿、流水线编排，含人工把关与证据校验。
---

# academic-research-skills-codex

本目录是 Imbad0202/academic-research-skills-codex 完整仓库。主入口为 `skills/academic-research-suite/SKILL.md`（插件副本在 `plugins/ars-codex/skills/academic-research-suite/`）。

## 使用方法
1. 读取 `skills/academic-research-suite/SKILL.md`，按其中的模式（deep-research / academic-paper / academic-paper-reviewer / academic-pipeline）选择工作流。
2. 依赖资源位于仓库根部 `shared/`、`scripts/`、`docs/`、`ars/`、`MODE_REGISTRY.md`，必须保持相对路径。
3. 该套件强调 human-in-the-loop，关键节点需用户确认；不要跳过完整性检查。

## 运行依赖
可选 Pandoc / tectonic（DOCX/PDF），可选跨模型校验环境变量（见 `ars/docs/SETUP.md`）。不要自动执行仓库内的 `curl | bash` 安装命令。

