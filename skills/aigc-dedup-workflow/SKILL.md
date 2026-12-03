---
name: aigc-dedup-workflow
description: >
  AIGC 降重总控工作流（期刊稿口径）。当用户要求「降 AIGC 率」「降 AI 率」「去 AI 味」
  「降重」「AIGC 检测过不了」「知网 AIGC」「PaperPass 疑似度」，或上传 AIGC 检测报告、
  说「论文要过 AIGC 审查」时使用。负责编排本机已装的 8 个降重技能：按检测报告分派定位
  工具、执行三轮改写、格式保留回写、硬约束自检、复测门禁验收。
  强制口径：学术书面语体硬底线，禁第一人称与口语化；目标为 paperpass 与知网双平台 <10%。
agent_created: true
author: WorkBuddy
---

# AIGC 降重总控工作流

本技能不自己改写，它是**调度层**：决定每一步用哪个下游技能，并守住两件事 —— 期刊语体不被改坏、保护项不被改丢。

## 怎么调用

**方式一：直接说需求**（最常用，带关键词就会触发）

- 「把这篇论文的 AIGC 率降下来，要过知网和 PaperPass」
- 「这篇稿子 PaperPass 疑似度 23%，帮我降到 10% 以下」
- 「降 AIGC」/「降 AI 率」/「去 AI 味」/「AIGC 检测过不了」/「知网 AIGC 飘红」

然后把**检测报告**和**稿件**一起给我：报告是 HTML 就给 HTML，是 Word 标色版就给 Word。

**方式二：点名调用** —— 说「用 aigc-dedup-workflow 跑一遍」或「走降重工作流」，强制按本流程走。

**方式三：只用脚本，不走对话** —— 见下方「命令行速用」。

> `aigc-dedup-workflow` **当前会话即可显式调用**。但要靠关键词**自动触发**，依赖会话启动时抓取的技能清单，新装的技能需**新开会话**才会自动触发。不确定时直接方式二点名。

## 命令行速用（不经过对话）

```bash
PY="C:/Users/foofi/.workbuddy-ai/binaries/python/envs/nature-skills/Scripts/python.exe"
SK="C:/Users/foofi/.workbuddy-ai/skills"

# 1) 硬约束自检（12 项 + 保护项对比）
"$PY" "$SK/aigc-dedup-workflow/scripts/constraint_check.py" 改后.docx --baseline 原稿.docx --json 自检.json

# 2) PaperPass Word 标色报告 → 提取红橙段
"$PY" "$SK/aigc-reducer-zh/scripts/inspect_marked_docx.py" PaperPass报告.docx

# 3) 没有报告时，本地 9 维扫描定位
"$PY" "$SK/aigc-reduce/scripts/aigc_scan.py" 稿件.txt

# 4) 格式保留回写（md 段必须 ≥30 字，标题逐字一致）
"$PY" "$SK/aigc-deslop/scripts/replace_docx.py" 原.docx 改写后.md 输出.docx

# 4b) 稿件无 Heading 样式时的替代路径（按段落索引原位回写）
"$PY" "$SK/aigc-dedup-workflow/scripts/replace_body_docx.py" 原.docx 改写.json 输出.docx --keep-lead "3:1"
```

脚本的退出码可直接用于判断：`constraint_check.py` 有 FAIL 返回 1，全过返回 0。

---

## 核心纪律（先读，违反即返工）

1. **降重 ≠ 口语化。** 多数降重工具为骗过统计检测器会把文章写口语化，机审过了、编辑人审挂掉。本工作流把「保持学术书面语体」设为硬底线，**优先级高于修改率目标**。
2. **禁止 AI 全量重写。** AI 重写 AI 文本会叠加 AI 指纹。所有改写必须落在具体句段上。
3. **零捏造。** 绝不为降重新增原文没有的事实、数据、文献、案例。
4. **本地脚本分数不是 AIGC 率。** 只有同一平台、同一范围的复测结果才能证明降率。未复测的文件名不得出现「已通过」字样。
5. **别默认「改句子就能降分」。** 2026-09 实测：一篇中文教育学论文，29 个正文段全量 R1+R2+R3 改写后送 PaperPass 免费版复测，
   计分口径 83.7% → 85.1%，**0 段跌破 50%**，且打分与抽象词密度/具象性/数字/引用/句长 CV **全部无相关**。
   该检测器不吃表层句式这一套。**接到「降 AIGC 率」任务时，先确认目标平台口径，并把「内容层具体化」作为主路径**，
   而不是默认跑三轮句式改写。详见 [references/verification.md](references/verification.md) 的实测记录。

---

## 第 0 步：锁定口径

必须先确认三件事，缺一就停下来问：

| 项 | 取值 | 影响 |
|---|---|---|
| 稿件类型 | **期刊投稿** / 学位论文 | 决定语体口径。本工作流默认 `journal` |
| 目标平台 | PaperPass / 知网 / 两者 | 决定用的原理库与复测方式 |
| 达标阈值 | 默认「双平台均 <10%」 | 写进验收标准 |

复测前必须记录基线：平台名、检测时间、检测范围、原始数值。

---

## 第 1 步：定位高风险段（按手上有什么分派）

| 手上有什么 | 用哪个 | 怎么做 |
|---|---|---|
| PaperPass Word 标色报告 | `aigc-reducer-zh/scripts/inspect_marked_docx.py` | 解析红/橙段，**只改红橙段**；黑色未标记段默认不动 |
| **PaperPass「PDF 打印版」报告** | `scripts/inspect_pdf_marked.py` | 标注是**矢量色块**不是文字颜色 —— 按色块 rect 与行 bbox 求交还原红/橙/紫。只读 span 颜色会误判成「报告无标注」 |
| 知网/维普 HTML 报告 | `aigc-down-skill` 的报告驱动流程 | 提取高 AIGC 率标注段 → **先出风险识别报告**（段落位置 + 命中模式编号 + 硬约束命中）→ 等用户确认 |
| 两份都有 | 取**并集** | 任一平台标红的段都列为改写对象 |
| 都没有 | `aigc-reduce/scripts/aigc_scan.py` | 本地 9 维扫描，按风险排序定位 |

**这一步的产出必须先给用户过目，确认后再动笔。** 不要跳过风险识别报告直接改写。

---

## 第 2 步：三轮改写

每轮只动上一轮仍未过关的段，**已达标的白段不为追求统一而重写**。

| 轮次 | 主用技能 | 动作 | 硬禁忌 |
|---|---|---|---|
| **R1 词句层** | `aigc-reduce`（纪律）+ `aigc-down-skill`（16 类模式与硬约束） | 删不承载信息的铺垫与复述；AI 高频词换成**学术同义词**；模板句式拆散 | ❌ 口语化替换<br>❌ 同义词简单轮换 |
| **R2 突发度注入** | `deai-academic-zh` | 制造句长剧烈波动（8 字短句 ↔ 50 字长句交替）；打散段落长度对称 | ❌ 为波动而波动致语义断裂 |
| **R3 结构重组** | `cnki-aigc-skill` | 挪动**术语在句中的角色**（主语位 → 话题/宾语位）；合并或拆分段落；调整语序；补边界条件与限定 | ❌ 不新增事实/数据/文献 |

R2 是**实测对知网/维普最有效的单一手段**（`deai-academic-zh` 实测维普 53.34%→16.32%、知网 0%）。R3 依据知网五模式：句法节奏可预测性、信息密度均匀性、术语句法位置固定、连接词功能重叠。

**最多两轮。** 继续调整若会损害事实、引用、学术限定或作者声音，应停止。

---

## 第 3 步：格式保留回写

**先判断稿件结构，两条回写路径分开走：**

| 稿件结构 | 用哪个 | 机制 |
|---|---|---|
| 有 Heading 样式（标题分级） | `aigc-deslop/scripts/replace_docx.py` | 按 Heading 标题逐字匹配切章，章节内段落按顺序对应 |
| **无 Heading 样式**（整篇 Normal + 直接格式，常见于投稿模板） | `aigc-dedup-workflow/scripts/replace_body_docx.py` | 按**段落索引**原位替换，不依赖标题样式 |

**先判断稿件有没有 Heading 样式** —— 这决定走哪条路。`replace_docx.py` 靠 `w:pStyle` 判定标题，而不少论文模板**通篇是 `Normal` + 直接格式**（标题的加粗黑体写在 run 上而非样式里），此时它一段都匹配不到。

```bash
python "<skill>/scripts/dump_docx_paras.py" 原稿.docx          # 看 style 列，全是 Normal 就走路径 B
```

```python
# 或直接查 OOXML（输出空列表 = 没有 Heading 样式）
import re, zipfile
d = zipfile.ZipFile("原稿.docx").read("word/document.xml").decode("utf-8")
print(re.findall(r'w:pStyle w:val="([^"]+)"', d))
```

### 路径 A：`replace_docx.py`（有 Heading 时）

> ⚠️ **静默失败陷阱，实测确认**：**< 30 字的段落双向丢弃**（md 侧与 docx 侧都有这个阈值）。喂短段进去会打印「替换完成：0 段」、正常退出、产出 docx **一字未改**。

| 行为 | 应对 |
|---|---|
| < 30 字段落被丢弃 | md 里每个改写段必须 ≥ 30 字 |
| 标题对不上 → 整章跳过 | 标题去空白后与 docx 逐字一致 |
| docx 段内有多格式 → 跳过保护 | 预期之内 |
| docx 段样式非 `Normal` → 跳过 | Caption/toc/列表需人工另处理 |
| md 段多于 docx 段 → 自动合并 | 核对合并结果 |
| **md 段少于 docx 段 → 旧文残留** | ⚠️ 最大风险，**必须核对每章显示「替换 N/N ✓」** |

### 路径 B：`replace_body_docx.py`（无 Heading 时）

```bash
# ① 先导出段落索引核对
"<venv>/Scripts/python.exe" "<skill>/scripts/dump_docx_paras.py" 原稿.docx --json paras.json

# ② 写改写映射（键为段落索引，从 0 起）
#    {"3": "改写后的整段文本", "14": {"text": "……", "keep_lead_runs": 1}}

# ③ 回写
"<venv>/Scripts/python.exe" "<skill>/scripts/replace_body_docx.py" 原稿.docx 改写.json 输出.docx
```

它会：保留原段落 `w:pPr`（缩进、行距、对齐）、以被替换的首个 run 的 `w:rPr` 深拷贝为新 run 模板（字体/字号/加粗）、自动把 `[N]` 拆成独立 run 并设上标、回读校验每段是否与映射一致（有异常返回退出码 1）。

- `keep_lead_runs`：段首有加粗标签的段落（如「摘  要：」「关键词：」）设为 1，保留标签不换字体。
- `--register journal`（默认）会在回写前拦截改写文本里的第一人称与口语化词，命中即拒绝写入。
- 回写后比对原稿与改后的 `<w:drawing>` / `<w:tbl>` / `superscript` 计数，三者一致才算格式无损。脚本本身已做逐段回读校验，异常时返回退出码 1。

---

## 第 4 步：硬约束自检

```bash
"<venv>/Scripts/python.exe" "<skill>/scripts/constraint_check.py" 改后.docx \
  --baseline 原稿.docx --json 自检报告.json
```

逐项核查 12 项（`--register journal` 为默认，期刊稿口径）：

| 检查项 | 上限 |
|---|---|
| AI 高频词 | 每段 ≤2 个 |
| 段末总结套句（「此案例印证了」「由此可见」） | 全文 ≤1 处 |
| 整齐三元并列 | 每段 ≤1 链，单链 ≤3 项 |
| 「依据/基于 XX 理论」起笔 | ≤20% 段落数 |
| 正文加粗 | 全文 ≤5 处 |
| 泛化结尾（「具有重要意义」类） | 全文 **0** 处 |
| 模糊归因（「专家认为」无出处） | 全文 **0** 处 |
| 破折号 | 每段 ≤1 个 |
| **第一人称** | 期刊稿 **0** 处 |
| **口语化词** | 期刊稿 **0** 处 |
| 突发度 CV | ≥0.42 为佳，<0.30 不合格 |
| 平均句长 | >45 字/句提示拆分 |

`--baseline` 会额外对比保护项（数字、引用编号、拉丁术语、URL）的多重集差异。**有缺失项必须回溯确认是否误删。**

---

## 第 5 步：复测门禁

| 阶段 | 动作 |
|---|---|
| 复测 | **同一平台、同一范围**重新检测，记录数值 |
| 判定 | 知网 AIGC 与 PaperPass 疑似度**同时 <10%** 才算通过 |
| 未达标 | 回到第 1 步，只处理仍未过关的段，最多两轮 |
| 报告 | 必须写成「已验证：X→Y」或「未验证：未提供/未运行指定平台」 |

自检脚本输出的 JSON 已固定标注 `"target_detector": "not_tested"` —— **在拿到真实复测结果前，不要改动这个字段，也不要把文件名写成「已通过版」。**

---

## 下游技能分工与禁用表

本机共 8 个降重技能，触发词高度重叠。**按本表选用，不要凭技能自述选择。**

| 技能 | 期刊稿 | 用途 / 为何禁用 |
|---|---|---|
| `aigc-reduce` | ✅ **主用** | 纪律骨架。四条铁律、受保护片段、9 维扫描脚本 |
| `cnki-aigc-skill` | ✅ **主用** | 知网五模式，R3 的方法来源 |
| `deai-academic-zh` | ✅ **主用** | 突发度注入三轮法，R2 的方法来源 |
| `aigc-down-skill` | ✅ 用，**须覆盖文体标定** | 报告驱动 + 16 类模式 + 7 条量化硬约束。它的文体标定默认「毕业论文（可用『我』、口语化容忍度中）」，**用前必须改成第一人称禁用 / 口语化低 / 破折号每段 ≤1** |
| `aigc-reducer-zh` | ✅ 用 | 流程纪律与分层验证；`inspect_marked_docx.py` 解析 PaperPass 标色报告 |
| `aigc-deslop` | ⚠️ **只用它的 `replace_docx.py`** | 格式回写可用；其改写策略须受本工作流纪律约束，不得自行套用 |
| `aigc-dedup` | ❌ **禁用** | 其核心策略是**系统性口语化**（古典单字词→双字口语词、压缩结构拆开）。与期刊语体底线**直接冲突**。仅学位论文场景可用 |
| `paperyy-aigc-rewrite` | ❌ **不对口** | 面向 PaperYY 平台，本工作流目标是 PaperPass + 知网 |

---

## 运行环境

| 脚本 | 依赖 | 解释器 |
|---|---|---|
| `constraint_check.py` | 纯标准库；读 `.docx` 需 python-docx | 托管 Python 3.13 可跑 `.txt`/`.md` |
| `replace_docx.py` | `python-docx>=1.1.0` | 托管 Python 3.13 **未装** python-docx，改用 `C:/Users/foofi/.workbuddy-ai/binaries/python/envs/nature-skills/Scripts/python.exe`（已含 1.2.0） |
| `replace_body_docx.py` | `python-docx>=1.1.0` | 同上（无 Heading 样式稿件的原位回写；按段落索引，`[N]` 自动上标） |
| `inspect_pdf_marked.py` | `pymupdf` | 同上 venv（`nature-skills` 已含 pymupdf） |
| `aigc_scan.py` | 纯标准库 | 任意 Python |

装完技能：**当前会话可显式点名调用**；按关键词自动触发需新开会话（自动触发依赖会话启动时抓取的技能清单）。

---

## 交付物清单

每次任务结束时给用户：

1. **风险识别报告**（改写前）—— 段落位置、命中模式、硬约束命中情况
2. **改动清单** —— 每段改了什么、属于哪一轮、为什么
3. **自检报告** —— `constraint_check.py` 的 12 项结果 + 保护项对比
4. **复测结论** —— 平台、时间、范围、前后数值，或明确标注「未验证」
5. 回写后的 `.docx`（格式无损）+ 对应的 `.md`（逐段对照用）

细则见 [references/journal-register.md](references/journal-register.md)（期刊语体正向标准与三级对照）和 [references/verification.md](references/verification.md)（复测与验收分级）。
