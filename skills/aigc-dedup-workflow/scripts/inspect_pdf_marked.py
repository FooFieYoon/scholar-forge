#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaperPass「PDF 打印版 AIGC 检测报告」→ 逐行还原红/橙/紫标注。

为什么需要它：PaperPass 的 PDF 打印版把疑似度标注画成**矢量色块**（矩形 fill），
正文 span 的 color 全是黑或灰。只按文字颜色判断会得出「报告没有标注」的错误结论。
本脚本取 `page.get_drawings()` 里的色块 rect，与 `get_text("dict")` 的 line bbox 求交，
按重叠面积最大的色块给每一行打标签。

色值（PaperPass 首页图例，浮点 RGB）：
  红    (1.0, 0.200, 0.200)  AIGC 疑似度 > 70%  高度疑似
  橙    (1.0, 0.573, 0.141)  60%~70%            中度疑似
  紫    (0.6275, 0.5569, 0.9333) 50%~60%        轻度疑似
  黑（无色块）              < 50%，合格
  灰（文字色 #B0B0B0）      过短片段 / 标题 / 英文，不予检测

用法:
    python inspect_pdf_marked.py 报告.pdf [--txt 输出.txt] [--json 输出.json]
"""
import argparse
import json
import sys

import pymupdf


def classify(fill):
    if fill is None:
        return None
    r, g, b = fill
    if abs(r - 1.0) < 0.05 and abs(g - 0.200) < 0.06 and abs(b - 0.200) < 0.06:
        return "red"
    if abs(r - 1.0) < 0.05 and abs(g - 0.573) < 0.06 and abs(b - 0.141) < 0.06:
        return "orange"
    if abs(r - 0.6275) < 0.06 and abs(g - 0.5569) < 0.06 and abs(b - 0.9333) < 0.06:
        return "purple"
    return None


def main():
    ap = argparse.ArgumentParser(description="PaperPass PDF 检测报告按色块还原标注")
    ap.add_argument("pdf")
    ap.add_argument("--txt")
    ap.add_argument("--json")
    args = ap.parse_args()

    doc = pymupdf.open(args.pdf)
    pages = []
    for pno in range(len(doc)):
        page = doc[pno]
        rects = []
        for dr in page.get_drawings():
            c = classify(dr.get("fill"))
            if c:
                rects.append((c, dr["rect"]))

        lines = []
        for block in page.get_text("dict")["blocks"]:
            if block.get("type") != 0:
                continue
            for ln in block["lines"]:
                txt = "".join(s["text"] for s in ln["spans"])
                if not txt.strip():
                    continue
                lb = pymupdf.Rect(ln["bbox"])
                label, best = None, 0.0
                for c, r in rects:
                    inter = lb & r
                    if inter.is_empty:
                        continue
                    a = inter.get_area()
                    if a > best:
                        best, label = a, c
                lines.append({"text": txt, "bbox": list(ln["bbox"]), "label": label})
        pages.append({"page": pno + 1, "lines": lines})

    out = []
    for pg in pages:
        out.append("########## PAGE %d ##########" % pg["page"])
        for ln in pg["lines"]:
            out.append("[%s] %s" % (ln["label"] or "-", ln["text"]))
    text = "\n".join(out)

    print(text)
    if args.txt:
        open(args.txt, "w", encoding="utf-8").write(text)
    if args.json:
        json.dump(pages, open(args.json, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
