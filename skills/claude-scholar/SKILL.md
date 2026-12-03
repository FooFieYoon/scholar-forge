---
name: claude-scholar
description: Claude Scholar 半自动科研助手（46 个子技能）：研究构思、Zotero 文献、Obsidian 知识库、实验分析、结果报告、论文写作与技能自进化。
---

# claude-scholar

本目录是 Galaxy-Dawn/claude-scholar 完整仓库，子技能位于 `skills/<name>/SKILL.md`，另有 `agents/`、`commands/`、`hooks/`、`rules/`、`scripts/` 与 MCP 配置模板。

## 使用方法
1. 按任务在 `skills/` 下匹配子技能（research-ideation、results-analysis、results-report、expression-skill、nature-writing、citation-verification 等），读取 SKILL.md 后执行。
2. Zotero / Obsidian 工作流所需配置见 `MCP_SETUP.md`、`OBSIDIAN_SETUP.md`。
3. 注意：`skills/obsidian-project-kb-core/scripts/project_kb.py` 的 purge_project 会删除绑定项目目录，仅可在用户明确要求清除时调用。

## 运行依赖
可选 Zotero（Galaxy-Dawn/zotero-mcp）、Obsidian、Python + uv；不要自动运行 `scripts/setup.sh`。

