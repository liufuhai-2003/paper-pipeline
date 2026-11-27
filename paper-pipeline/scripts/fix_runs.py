# -*- coding: utf-8 -*-
"""fix_runs.py — 修掉自动化改写常见的 run 级事故

用法：
  python fix_runs.py paper.docx --out fixed.docx [--abstract-unbold] [--strip-hyperlink-text]

处理：
  1) --abstract-unbold  摘要段落只保留“摘要：”标签的加粗，正文去粗体并去掉字体覆盖
  2) --strip-hyperlink-text  删除正文里形如 HYPERLINK \\l "ref_x" 的残留文字 run
  3) 始终执行：删除空超链接
"""
import sys, re, copy, argparse
sys.stdout.reconfigure(encoding="utf-8")
from docx import Document
from lxml import etree
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def q(t): return W + t
def rtext(el): return "".join(t.text or "" for t in el.iter(q("t")))

def unabstract_bold(doc):
    label_pat = re.compile(r"^\s*摘\s*要\s*[：:]|^\s*Abstract\s*[：:]", re.I)
    for p in doc.paragraphs[:15]:
        if not label_pat.match(p.text):
            continue
        pe = p._p
        runs = list(pe.iter(q("r")))
        if not runs:
            continue
        # 找出标签所在的 run：文本里含冒号的那个
        lab_idx = None
        for i, r in enumerate(runs):
            if "：" in rtext(r) or ":" in rtext(r):
                lab_idx = i
                break
        if lab_idx is None:
            lab_idx = 0
        # 标签 run 里“冒号之后”的内容要拆出去
        lab = runs[lab_idx]
        lt = rtext(lab)
        m = re.match(r"^(.*?[：:])(.*)$", lt, re.S)
        if m and m.group(2):
            tail = copy.deepcopy(lab)
            rPr = tail.find(q("rPr"))
            if rPr is not None:
                for tag in ("b", "bCs"):
                    for e in rPr.findall(q(tag)):
                        rPr.remove(e)
            for t in tail.iter(q("t")):
                t.text = ""
            ts = list(tail.iter(q("t")))
            ts[0].text = m.group(2)
            ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            lab.addnext(tail)
            for t in lab.iter(q("t")):
                t.text = m.group(1)
        # 其余 run 去粗体、去字体覆盖
        for r in pe.iter(q("r")):
            rPr = r.find(q("rPr"))
            if rPr is None:
                continue
            for tag in ("b", "bCs"):
                for e in rPr.findall(q(tag)):
                    rPr.remove(e)
            rf = rPr.find(q("rFonts"))
            if rf is not None:
                rPr.remove(rf)
        return True
    return False

def strip_hyperlink_text(doc):
    n = 0
    for p in doc.paragraphs:
        for r in list(p._p.iter(q("r"))):
            if re.match(r"^\s*HYPERLINK\b", rtext(r)):
                r.getparent().remove(r); n += 1
    return n

def drop_empty_links(doc):
    n = 0
    for p in doc.paragraphs:
        for h in list(p._p.iter(q("hyperlink"))):
            if not rtext(h).strip():
                h.getparent().remove(h); n += 1
    return n

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--out")
    ap.add_argument("--abstract-unbold", action="store_true")
    ap.add_argument("--strip-hyperlink-text", action="store_true")
    a = ap.parse_args()
    d = Document(a.docx)
    if a.abstract_unbold:
        print("摘要去粗体:", "已处理" if unabstract_bold(d) else "未找到摘要段")
    if a.strip_hyperlink_text:
        print("删除 HYPERLINK 残留:", strip_hyperlink_text(d), "处")
    print("删除空超链接:", drop_empty_links(d), "处")
    out = a.out or a.docx
    d.save(out)
    print("已保存:", out)
