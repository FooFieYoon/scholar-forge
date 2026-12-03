#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
原位按段落索引回写 docx 正文（保留段落级与 run 级格式）。

适用场景：稿件 DOCX **没有 Heading 样式**（整篇 Normal + 直接格式），
此时 aigc-deslop/scripts/replace_docx.py 的「按标题切章 + 顺序对应」逻辑会
一段都匹配不到（打印"替换完成：0 段"后正常退出，产出文件一字未改）。

本脚本不依赖标题样式，直接按段落索引替换，并：
  - 保留原段落 w:pPr（缩进、行距、对齐、首行缩进）
  - 以被替换的第一个 run 的 w:rPr 深拷贝为新 run 模板（字体/字号/加粗）
  - 自动把 [N] 引用编号拆成独立 run 并设为上标（w:vertAlign）
  - `keep_lead_runs` 可保留段首若干 run（如「摘  要：」这种加粗标签）

用法:
    python replace_body_docx.py 原.docx 改写.json 输出.docx [--keep-lead "3:1,7:1"]

改写.json 格式（段落索引从 0 起，可用 dump_docx_paras.py 先导出核对）:
    {"3": "改写后的整段文本", "14": {"text": "……", "keep_lead_runs": 1}}
"""
import argparse
import copy
import json
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

REF = re.compile(r"(\[\d+\])")


def make_run(para, rpr_xml, text, superscript=False):
    r = para.add_run()
    if rpr_xml is not None:
        r._element.insert(0, copy.deepcopy(rpr_xml))
    rpr = r._element.get_or_add_rPr()
    for old in rpr.findall(qn("w:vertAlign")):
        rpr.remove(old)
    if superscript:
        va = OxmlElement("w:vertAlign")
        va.set(qn("w:val"), "superscript")
        rpr.append(va)
    r.text = text
    return r


def replace_para(para, text, keep_lead=0):
    runs = list(para.runs)
    if not runs:
        raise SystemExit("段落无 run，无法确定字体模板：%r" % para.text[:30])
    template = runs[min(keep_lead, len(runs) - 1)]
    rpr = template._element.find(qn("w:rPr"))
    rpr_xml = copy.deepcopy(rpr) if rpr is not None else None

    for run in runs[keep_lead:]:
        run._element.getparent().remove(run._element)

    for part in REF.split(text):
        if part:
            make_run(para, rpr_xml, part, superscript=bool(REF.fullmatch(part)))


def main():
    ap = argparse.ArgumentParser(description="按段落索引原位回写 docx（无 Heading 样式亦可用）")
    ap.add_argument("src")
    ap.add_argument("map_json")
    ap.add_argument("dst")
    ap.add_argument("--keep-lead", default="", help='保留段首 run 数，如 "3:1,7:1"')
    ap.add_argument("--register", default="journal", choices=["journal", "thesis"],
                    help="journal 时校验改写文本不得含第一人称/口语化词")
    args = ap.parse_args()

    keep_map = {}
    for item in filter(None, args.keep_lead.split(",")):
        k, v = item.split(":")
        keep_map[int(k)] = int(v)

    rewrite = {int(k): v for k, v in json.load(open(args.map_json, encoding="utf-8")).items()}

    BAN = ["我", "我们", "笔者", "咱们", "说白了", "这个", "那个", "搞", "弄", "其实", "反正", "挺"]
    doc = docx.Document(args.src)
    old = {}
    for idx in sorted(rewrite):
        spec = rewrite[idx]
        keep = keep_map.get(idx, 0)
        text = spec
        if isinstance(spec, dict):
            text = spec["text"]
            keep = spec.get("keep_lead_runs", keep)
        if args.register == "journal":
            hit = [w for w in BAN if w in text]
            if hit:
                sys.exit("第 %d 段命中期刊语体红线（%s），请先改掉" % (idx, "、".join(hit)))
        old[idx] = doc.paragraphs[idx].text
        replace_para(doc.paragraphs[idx], text, keep)

    doc.save(args.dst)

    # 回读校验
    chk = docx.Document(args.dst)
    bad = []
    for idx in rewrite:
        expect = rewrite[idx]["text"] if isinstance(rewrite[idx], dict) else rewrite[idx]
        got = chk.paragraphs[idx].text
        if got != expect and got != "摘  要：" + expect:
            bad.append(idx)

    print("已回写 %d 段 -> %s" % (len(rewrite), args.dst))
    print("校验异常段落:", bad if bad else "无")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
