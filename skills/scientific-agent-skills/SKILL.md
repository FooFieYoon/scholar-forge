---
name: scientific-agent-skills
description: Scientific Agent Skills 科研技能合集（177 个子技能）：生物信息、化学/药物发现、组学、临床与医学影像、机器学习、材料/物理、地理空间、实验室自动化、科学写作与可视化。收到科研任务时按路径加载本合集内对应子技能。
---

# scientific-agent-skills

本目录是 K-Dense-AI/scientific-agent-skills 完整仓库，包含 177 个子技能，位于 `skills/<skill-name>/SKILL.md`。

## 使用方法
1. 根据用户任务关键词，用 Glob/Grep 在 `skills/` 下检索相关的 `SKILL.md`（例如 rdkit、scanpy、bioinformatics、scientific-writing、statistical-analysis）。
2. 读取匹配子技能的 `SKILL.md` 及其 `references/`、`scripts/` 等相对资源后执行；不要一次性读取全部子技能。
3. 子技能之间的相对路径依赖同级目录，请保持目录结构不变。

## 运行依赖
多数子技能依赖 Python 科学计算包（rdkit、scanpy、biopython、pandas 等），按所选子技能的 SKILL.md 安装；数据库类技能可能需要公开 API 或用户自带 key。

