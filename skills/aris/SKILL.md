---
name: aris
description: ARIS 自动化科研工作流合集（197 个子技能）：文献检索、创意发现、实验设计与 GPU 运行、交叉模型审稿、论文写作/绘图/编译、rebuttal、专利与演讲。
---

# aris

本目录是 wanshuiyin/Auto-claude-code-research-in-sleep 完整仓库，子技能位于 `skills/<name>/SKILL.md`，Codex 原生镜像位于 `skills/skills-codex/<name>/SKILL.md`。

## 使用方法
1. 先识别任务类型（idea-discovery / research-pipeline / experiment / paper-writing / auto-review-loop / rebuttal 等），读取对应编排器 SKILL.md。
2. 编排器会指引调用其它子技能；按需读取，不要一次性加载全部技能。
3. 部分技能需要 Codex MCP 交叉评审、GPU、LaTeX 或外部 API（见各 SKILL.md 的 Requires）。

## 运行依赖
核心流程只需 Markdown 与本地脚本；高级流程可选 Codex MCP、Gemini/Exa/OpenAlex 等 API key、 Modal/Vast.ai GPU、LaTeX。仓库内 `tools/` 与 `mcp-servers/` 为可选辅助工具，不要未经确认执行安装脚本。

