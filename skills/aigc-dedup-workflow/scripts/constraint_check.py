#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
降重硬约束自检引擎（期刊稿口径）

对 .docx / .txt / .md 运行，逐项核查改写后的稿件是否踩了期刊语体红线。
输出 PASS / WARN / FAIL 三态报告，可选与基线文件对比保护项（数字、引用、术语）。

用法:
    python constraint_check.py 稿件.docx
    python constraint_check.py 改后.docx --baseline 原稿.docx --json 报告.json
    python constraint_check.py 稿件.docx --register thesis    # 学位论文口径（放宽口语化）

注意：本脚本输出的是**编辑诊断指标**，不是 AIGC 率。不得用它的结果声称降率成功。
"""

import argparse
import json
import os
import re
import statistics
import sys

# ─────────────── 词表 ───────────────

# AI 高频词（学术腔套话，期刊稿按每段 ≤2 控制）
AI_WORDS = [
    "深刻揭示", "具有重要意义", "综合运用", "旨在", "赋能", "抓手", "深度融合",
    "有机融合", "有效提升", "显著提升", "进一步", "从而", "进而", "与此同时",
    "不可否认", "值得注意的是", "综上所述", "总而言之", "由此可见", "毋庸置疑",
    "至关重要", "核心要义", "内在逻辑", "现实路径", "优化路径", "多维度",
    "全方位", "系统性", "彰显", "凸显", "赋予", "驱动", "助力", "夯实",
    "筑牢", "崭新", "磅礴", "深刻变革", "内在要求", "必然选择", "题中之义",
    "有效路径", "重要引擎", "关键纽带", "日益凸显", "日趋", "势必",
]

# 口语化词（期刊稿红线：正文出现即需清除）
COLLOQUIAL = [
    "说白了", "也就是说", "换句话说", "这个", "那个", "东西", "搞", "弄",
    "咱们", "挺", "特别", "非常", "超级", "基本上", "差不多", "大概",
    "其实", "反正", "嘛", "吧", "呢", "啊", "蛮", "贼", "有点儿", "一点",
    "很多很多", "一大堆", "更好地", "好好地",
]

# 第一人称（期刊稿红线；「我们」优先整体匹配，避免「我」重复计数）
PRONOUN_RE = re.compile(r"我们|笔者|咱们|我")

# 并列连接词（用于识别排比链）
PARALLEL_CONN = re.compile(r"^(也是|更是|同时也是|又|既|还|不仅|而且|同时|以及|并且|进而|从而)")

# 泛化结尾（全文 0 容忍）
GENERIC_END = [
    "具有重要意义", "前景广阔", "意义重大", "注入新动能", "提供有益借鉴",
    "具有重要参考价值", "开辟新路径", "具有重要价值", "意义深远",
    "提供新思路", "指明方向",
]

# 模糊归因（全文 0 容忍；若紧邻引用标记则不报）
VAGUE_ATTR = [
    "专家认为", "研究表明", "有学者指出", "相关研究显示", "普遍认为",
    "业界认为", "学界认为", "大量研究", "众多学者", "研究者普遍",
]

# 段末总结套句（全文 ≤1）
TEMPLATE_END = [
    "此案例印证了", "此案例挑战了", "此案例揭示了", "由此可见",
    "综上所述", "总而言之", "这印证了", "这说明", "这充分说明",
]

# 「依据/基于 XX 理论」起笔（≤20% 段落数）
THEORY_OPENER = re.compile(r"^(依据|基于|根据)[^，。；]{0,24}(理论|框架|视角|范式|模型|机理)")

# 整齐三元并列的启发式信号
REF_INLINE = re.compile(r"\[\d+(?:\s*[-,–]\s*\d+)*\]")


def find_parallel_chains(para):
    """找句内的排比链。
    有并列连接词（也是/更是/又/既/还/不仅…）起头的链，≥3 项即算；
    无连接词、仅靠长度相近的链，要 ≥4 项才算 ——
    避免把「谁来定培养方案，谁承担试错成本，违约如何处置」这类正常中文三元结构误判。
    返回 [(句序, 项数)]"""
    chains = []
    for si, sent in enumerate(split_sentences(para)):
        clauses = [c.strip() for c in re.split(r"[，、；]", sent) if c.strip()]
        if len(clauses) < 3:
            continue
        run, items, has_conn, best, best_conn = 1, 1, bool(PARALLEL_CONN.match(clauses[0])), 1, False
        for k in range(1, len(clauses)):
            lp, lc = cjk_len(clauses[k - 1]), cjk_len(clauses[k])
            conn = bool(PARALLEL_CONN.match(clauses[k]))
            similar = bool(lp and lc and 0.7 <= lp / lc <= 1.45)
            if similar or conn:
                run += 1
                has_conn = has_conn or conn
            else:
                if run > best or (run == best and has_conn and not best_conn):
                    best, best_conn = run, has_conn
                run, has_conn = 1, conn
        if run > best or (run == best and has_conn and not best_conn):
            best, best_conn = run, has_conn
        if best >= 4 or (best >= 3 and best_conn):
            chains.append((si + 1, best))
    return chains

DASH = re.compile(r"——|—{2}")
CITATION_HINT = re.compile(r"\[\d+\]|（[^）]{1,24}\d{4}[^）]{0,12}）|\([^)]{1,24}\d{4}[^)]{0,12}\)")


# ─────────────── 读取 ───────────────

def read_docx(path):
    """返回 (段落文本列表, 加粗 run 文本列表)"""
    from docx import Document
    doc = Document(path)
    paras, bolds = [], []
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        style = (p.style.name or "").lower()
        if "toc" in style:
            continue
        paras.append(t)
        for run in p.runs:
            if run.bold and run.text.strip():
                bolds.append(run.text.strip())
    return paras, bolds


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    paras = [x.strip() for x in re.split(r"\n\s*\n|\n", raw) if x.strip()]
    bolds = re.findall(r"\*\*(.+?)\*\*", raw)
    return paras, bolds


def load(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        try:
            return read_docx(path)
        except ImportError:
            sys.exit("需要 python-docx。请用 envs/nature-skills/Scripts/python.exe 运行，"
                     "或先 pip install python-docx")
    return read_text(path)


def split_sentences(para):
    parts = re.split(r"(?<=[。！？!?])", para)
    return [s.strip() for s in parts if s.strip()]


def cjk_len(s):
    return len(re.sub(r"\s", "", s))


# ─────────────── 检查项 ───────────────

def check(paras, bolds, register):
    R = []          # (级别, 检查项, 说明)
    stats = {}
    if not paras:
        return R, stats

    total_chars = sum(cjk_len(p) for p in paras)
    sents = [s for p in paras for s in split_sentences(p)]
    lens = [cjk_len(s) for s in sents] or [0]
    mean_len = statistics.mean(lens)
    cv = (statistics.pstdev(lens) / mean_len) if mean_len else 0
    stats["段落数"] = len(paras)
    stats["总字数"] = total_chars
    stats["句数"] = len(sents)
    stats["平均句长"] = round(mean_len, 1)
    stats["句长变异系数CV"] = round(cv, 3)
    stats["段长标准差"] = round(statistics.pstdev([cjk_len(p) for p in paras]), 1)

    # 1. AI 高频词 / 段
    worst, worst_p = 0, -1
    for i, p in enumerate(paras):
        c = sum(p.count(w) for w in AI_WORDS)
        if c > worst:
            worst, worst_p = c, i
    if worst > 2:
        R.append(("FAIL", "AI高频词密度", f"第 {worst_p+1} 段命中 {worst} 个（上限 2 / 段）"))
    elif worst == 2:
        R.append(("WARN", "AI高频词密度", f"第 {worst_p+1} 段恰为 2 个，已贴上限"))
    else:
        R.append(("PASS", "AI高频词密度", f"单段最多 {worst} 个"))

    # 2. 段末总结套句（全文 ≤1）
    hits = []
    for i, p in enumerate(paras):
        tail = p[-24:]
        for w in TEMPLATE_END:
            if w in tail:
                hits.append((i + 1, w))
    if len(hits) > 1:
        R.append(("FAIL", "段末总结套句", f"全文 {len(hits)} 处（上限 1）: {hits[:5]}"))
    elif len(hits) == 1:
        R.append(("WARN", "段末总结套句", f"已用满 1 处: {hits[0]}"))
    else:
        R.append(("PASS", "段末总结套句", "0 处"))

    # 3. 整齐三元并列（每段 ≤1 链，且单链 ≤3 项）
    per_para = {}
    max_items = 0
    for i, p in enumerate(paras):
        ch = find_parallel_chains(p)
        if ch:
            per_para[i + 1] = ch
            max_items = max(max_items, max(n for _, n in ch))
    multi = [(k, v) for k, v in per_para.items() if len(v) > 1]
    if max_items >= 4:
        where = [(k, v) for k, v in per_para.items() if any(n >= 4 for _, n in v)]
        R.append(("FAIL", "整齐三元并列", f"出现 {max_items} 重排比链（上限 3 项）: {where[:4]}"))
    elif multi:
        R.append(("FAIL", "整齐三元并列", f"单段多链: {multi[:4]}（上限 1 链 / 段）"))
    elif per_para:
        R.append(("WARN", "整齐三元并列", f"有 {len(per_para)} 段含三元链，已贴上限: {sorted(per_para)[:5]}"))
    else:
        R.append(("PASS", "整齐三元并列", "未检出三元链"))

    # 4. 「依据/基于 XX 理论」起笔（≤20% 段落数）
    theory = [i + 1 for i, p in enumerate(paras) if THEORY_OPENER.match(p)]
    ratio = len(theory) / len(paras)
    if ratio > 0.20:
        R.append(("FAIL", "理论式起笔", f"{len(theory)}/{len(paras)} 段 = {ratio:.0%}（上限 20%）: {theory[:6]}"))
    elif ratio > 0.10:
        R.append(("WARN", "理论式起笔", f"{len(theory)}/{len(paras)} 段 = {ratio:.0%}，接近上限"))
    else:
        R.append(("PASS", "理论式起笔", f"{len(theory)}/{len(paras)} 段 = {ratio:.0%}"))

    # 5. 正文加粗（≤5 处）
    nb = len(bolds)
    if nb > 5:
        R.append(("FAIL", "正文加粗", f"{nb} 处（上限 5）"))
    elif nb > 0:
        R.append(("WARN", "正文加粗", f"{nb} 处，注意是否必要"))
    else:
        R.append(("PASS", "正文加粗", "0 处"))

    # 6. 泛化结尾（0）
    g = [(i + 1, w) for i, p in enumerate(paras) for w in GENERIC_END if w in p[-30:]]
    if g:
        R.append(("FAIL", "泛化结尾", f"{len(g)} 处（上限 0）: {g[:5]}"))
    else:
        R.append(("PASS", "泛化结尾", "0 处"))

    # 7. 模糊归因（0；紧邻引用标记的不报）
    v = []
    for i, p in enumerate(paras):
        for w in VAGUE_ATTR:
            for m in re.finditer(re.escape(w), p):
                seg = p[max(0, m.start() - 30): m.end() + 40]
                if REF_INLINE.search(seg) or CITATION_HINT.search(seg):
                    continue
                v.append((i + 1, w))
    if v:
        R.append(("FAIL", "模糊归因", f"{len(v)} 处（上限 0）: {v[:5]}"))
    else:
        R.append(("PASS", "模糊归因", "0 处"))

    # 8. 破折号密度（每段 ≤1）
    dash_bad = [(i + 1, len(DASH.findall(p))) for i, p in enumerate(paras)
                if len(DASH.findall(p)) > 1]
    total_dash = sum(len(DASH.findall(p)) for p in paras)
    if dash_bad:
        R.append(("FAIL", "破折号密度", f"超限段落: {dash_bad[:5]}（上限 1 / 段）"))
    else:
        R.append(("PASS", "破折号密度", f"共 {total_dash} 处，无超限段"))

    # 9. 第一人称
    pron = []
    for i, p in enumerate(paras):
        for m in PRONOUN_RE.finditer(p):
            pron.append((i + 1, m.group()))
    total_pron = len(pron)
    if register == "journal":
        if total_pron:
            R.append(("FAIL", "第一人称", f"期刊稿禁用，共 {total_pron} 处: {pron[:8]}"))
        else:
            R.append(("PASS", "第一人称", "0 处"))
    else:
        R.append(("PASS" if total_pron <= 3 else "WARN", "第一人称",
                  f"{total_pron} 处（学位论文口径允许）"))

    # 10. 口语化
    col = [(i + 1, w) for i, p in enumerate(paras) for w in COLLOQUIAL if w in p]
    if register == "journal":
        # 排除「也就是说/换句话说」这类学术书面语中可接受的
        col = [(i, w) for i, w in col if w not in ("也就是说", "换句话说")]
        if col:
            R.append(("FAIL", "口语化词", f"期刊稿红线，{len(col)} 处: {col[:6]}"))
        else:
            R.append(("PASS", "口语化词", "0 处"))
        # 「也就是说/换句话说」单独提示
        semi = [(i + 1, w) for i, p in enumerate(paras) for w in ("也就是说", "换句话说") if w in p]
        if semi:
            R.append(("WARN", "口语化连词", f"{len(semi)} 处（学术稿可接受，但注意密度）: {semi[:4]}"))
    else:
        R.append(("PASS" if len(col) <= 5 else "WARN", "口语化词", f"{len(col)} 处"))

    # 11. 突发度（CV）
    if cv < 0.30:
        R.append(("FAIL", "突发度", f"CV={cv:.3f} < 0.30，句长过于均匀（AI 分布特征）"))
    elif cv < 0.42:
        R.append(("WARN", "突发度", f"CV={cv:.3f}，偏低，建议继续拉开长短句"))
    else:
        R.append(("PASS", "突发度", f"CV={cv:.3f}"))

    # 12. 平均句长
    if mean_len > 45:
        R.append(("WARN", "平均句长", f"{mean_len:.1f} 字/句，偏长，建议拆分"))
    else:
        R.append(("PASS", "平均句长", f"{mean_len:.1f} 字/句"))

    return R, stats


def compare_protected(before_path, after_path):
    """对比保护项：数字、引用编号、拉丁术语、URL。
    用多重集做差（同名项出现次数变化也算），只输出差异，不评分。"""
    from collections import Counter

    def extract(path):
        if os.path.splitext(path)[1].lower() == ".docx":
            paras, _ = read_docx(path)
            txt = "\n".join(paras)
        else:
            txt = open(path, encoding="utf-8", errors="replace").read()
        return {
            "数字": Counter(re.findall(r"\d+(?:\.\d+)?%?", txt)),
            "引用编号": Counter(REF_INLINE.findall(txt)),
            "拉丁术语": Counter(re.findall(r"[A-Za-z][A-Za-z0-9\-\.]{2,}", txt)),
            "URL": Counter(re.findall(r"https?://\S+", txt)),
        }

    b, a = extract(before_path), extract(after_path)
    out = {}
    for k in b:
        miss = {x: n for x, n in (b[k] - a[k]).items()}
        add = {x: n for x, n in (a[k] - b[k]).items()}
        out[k] = {
            "缺失": [f"{x}({n})" if n > 1 else x for x, n in sorted(miss.items())][:20],
            "新增": [f"{x}({n})" if n > 1 else x for x, n in sorted(add.items())][:20],
            "缺失数": sum(miss.values()),
            "新增数": sum(add.values()),
        }
    return out


# ─────────────── 输出 ───────────────

ORDER = {"FAIL": 0, "WARN": 1, "PASS": 2}
ICON = {"FAIL": "[FAIL]", "WARN": "[WARN]", "PASS": "[ OK ]"}


def main():
    ap = argparse.ArgumentParser(description="降重硬约束自检（期刊稿口径）")
    ap.add_argument("file", help="待检文件 .docx / .txt / .md")
    ap.add_argument("--baseline", help="基线文件，用于对比保护项")
    ap.add_argument("--register", choices=["journal", "thesis"], default="journal",
                    help="语体口径，默认 journal（期刊稿）")
    ap.add_argument("--json", dest="json_path", help="把结果另存为 JSON")
    args = ap.parse_args()

    paras, bolds = load(args.file)
    results, stats = check(paras, bolds, args.register)

    print("=" * 62)
    print("  降重硬约束自检  —  口径: %s" % ("期刊稿" if args.register == "journal" else "学位论文"))
    print("=" * 62)
    print("  文件: %s" % args.file)
    for k, v in stats.items():
        print("  %s: %s" % (k, v))
    print("-" * 62)

    for lvl, name, msg in sorted(results, key=lambda x: ORDER[x[0]]):
        print("  %s %-12s %s" % (ICON[lvl], name, msg))

    n_fail = sum(1 for r in results if r[0] == "FAIL")
    n_warn = sum(1 for r in results if r[0] == "WARN")
    print("-" * 62)
    print("  汇总: FAIL %d / WARN %d / PASS %d"
          % (n_fail, n_warn, sum(1 for r in results if r[0] == "PASS")))

    if args.baseline:
        print()
        print("=" * 62)
        print("  保护项对比（基线 → 本稿）")
        print("=" * 62)
        cmp = compare_protected(args.baseline, args.file)
        for k, v in cmp.items():
            flag = "!!" if (v["缺失数"] or v["新增数"]) else "OK"
            print("  [%s] %-8s 缺失 %d / 新增 %d" % (flag, k, v["缺失数"], v["新增数"]))
            if v["缺失"]:
                print("        缺失: %s" % v["缺失"])
            if v["新增"]:
                print("        新增: %s" % v["新增"])
        if any(v["缺失数"] for v in cmp.values()):
            print("\n  !! 有保护项缺失 —— 必须回溯确认是否为误删")

    print()
    print("  提示: 以上均为编辑诊断指标，不是 AIGC 率。")
    print("       降率结论只能由同一平台的复测结果给出。")

    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as f:
            json.dump({
                "file": args.file,
                "register": args.register,
                "target_detector": "not_tested",
                "stats": stats,
                "checks": [{"level": l, "name": n, "message": m} for l, n, m in results],
                "summary": {"fail": n_fail, "warn": n_warn},
                "protected": compare_protected(args.baseline, args.file) if args.baseline else None,
            }, f, ensure_ascii=False, indent=2)
        print("  JSON 已写出: %s" % args.json_path)

    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
