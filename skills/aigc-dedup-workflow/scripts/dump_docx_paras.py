#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导出 docx 的段落索引清单，供 replace_body_docx.py 构造改写映射时核对。

用法:
    python dump_docx_paras.py 稿件.docx
    python dump_docx_paras.py 稿件.docx --json paras.json --min-len 30

输出每段的：索引 / 样式 / 字数 / 是否含加粗 run / 是否含引用编号 / 正文预览。
索引从 0 起，与 rewrite JSON 的键一致。
"""
import argparse
import json
import re
import sys

import docx
from docx.oxml.ns import qn

REF = re.compile(r"\[\d+\]")


def vert_aligns(para):
    """返回段落中带上标/下标的 run 文本"""
    out = []
    for r in para.runs:
        rpr = r._element.find(qn("w:rPr"))
        if rpr is None:
            continue
        va = rpr.find(qn("w:vertAlign"))
        if va is not None and va.get(qn("w:val")) == "superscript":
            out.append(r.text)
    return out


def main():
    ap = argparse.ArgumentParser(description="导出 docx 段落索引清单")
    ap.add_argument("src")
    ap.add_argument("--json", dest="json_path", help="同时导出完整文本 JSON")
    ap.add_argument("--min-len", type=int, default=0,
                    help="只显示正文长度 ≥ 该值的段落（默认全部显示）")
    ap.add_argument("--all-styles", action="store_true",
                    help="包含非 Normal 样式段落（默认也包含，仅供筛选参考）")
    args = ap.parse_args()

    doc = docx.Document(args.src)
    rows, payload = [], {}
    for i, p in enumerate(doc.paragraphs):
        t = p.text
        payload[str(i)] = {"text": t, "style": p.style.name}
        if len(t.strip()) < args.min_len or not t.strip():
            continue
        bolds = [r.text for r in p.runs if r.bold and r.text.strip()]
        sups = vert_aligns(p)
        rows.append((i, p.style.name, len(t), bolds, sups, t.replace("\n", " ")))

    print("段落总数: %d" % len(doc.paragraphs))
    print("%-5s %-12s %-5s %-8s %-8s %s" % ("idx", "style", "字数", "加粗run", "上标", "正文预览"))
    print("-" * 100)
    for i, style, n, bolds, sups, t in rows:
        preview = t[:52] + ("…" if len(t) > 52 else "")
        print("%-5d %-12s %-5d %-8s %-8s %s"
              % (i, style, n, len(bolds) or "-", len(sups) or "-", preview))

    print()
    print("提示: 只有 style=Normal 且段内格式统一的段落才适合用 replace_body_docx.py 回写；")
    print("      段首有加粗标签（如「摘  要：」）的段落用 \"keep_lead_runs\": 1。")

    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print("JSON 已写出: %s" % args.json_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())
