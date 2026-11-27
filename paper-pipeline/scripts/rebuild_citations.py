# -*- coding: utf-8 -*-
"""rebuild_citations.py — 重建正文引用：上标 + 每个编号独立超链接(ref_N) + 上标括号

背景：改写正文时极易破坏引用结构（编号改成普通文字、超链接锚点停在旧编号、
出现空超链接或残留 HYPERLINK 域代码）。本脚本按“阅读顺序”重新生成规范结构。

用法：
  # 1) 看现状（不改动）
  python rebuild_citations.py paper.docx --report

  # 2) 重建（自动识别段落内 [..] 块，另存新文件）
  python rebuild_citations.py paper.docx --out fixed.docx

前提：文末参考文献每条的段落里已有书签 ref_1..ref_N（本流程生成的稿件都满足）。
"""
import sys, re, copy, argparse
sys.stdout.reconfigure(encoding="utf-8")
from docx import Document
from lxml import etree
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def q(t): return W + t
def rtext(el): return "".join(t.text or "" for t in el.iter(q("t")))
def is_sup(r):
    if r.tag != q("r"): return False
    rPr = r.find(q("rPr"))
    return rPr is not None and rPr.find(q("vertAlign")) is not None

def find_template(doc):
    for p in doc.paragraphs:
        for r in p._p.iter(q("r")):
            if is_sup(r) and rtext(r) == "[":
                return copy.deepcopy(r)
    return None

def make_run(tpl, text):
    r = copy.deepcopy(tpl)
    ts = list(r.iter(q("t")))
    if not ts: ts = [etree.SubElement(r, q("t"))]
    ts[0].text = text
    for x in ts[1:]: x.text = ""
    ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r

def make_link(tpl, n):
    h = etree.Element(q("hyperlink"))
    h.set(q("anchor"), "ref_%d" % n)
    h.set(q("history"), "1")
    h.append(make_run(tpl, str(n)))
    return h

def report(doc):
    bookmarks = {b.get(q("name")) for b in doc.element.body.iter(q("bookmarkStart"))}
    print("书签 ref_*: %d 个" % len([b for b in bookmarks if b and b.startswith("ref_")]))
    bad = 0
    # 只检查正文：参考文献表里的 [1] [2] 前缀本就是普通字号，不应计入
    texts = [p.text.strip() for p in doc.paragraphs]
    body_end = len(doc.paragraphs)
    for i, t in enumerate(texts):
        if t in ("参考文献", "References", "REFERENCES"):
            body_end = i; break
    print("正文段落范围: 0 – %d（之后为参考文献表，不检查）" % body_end)
    for i, p in enumerate(doc.paragraphs[:body_end]):
        for r in p._p.iter(q("r")):
            if not is_sup(r) and re.fullmatch(r"\[\d+(?:,\d+)*\]", rtext(r).strip()):
                print("  p%-3d 非上标整块 %s" % (i, rtext(r))); bad += 1
        for h in p._p.iter(q("hyperlink")):
            anc, txt = h.get(q("anchor")), rtext(h)
            if not txt.strip():
                print("  p%-3d 空超链接 %s" % (i, anc)); bad += 1
            elif not any(is_sup(x) for x in h.iter(q("r"))):
                print("  p%-3d 链接文字非上标 %s" % (i, txt)); bad += 1
            elif txt.isdigit() and anc != "ref_" + txt:
                print("  p%-3d 锚点错位：显示 %s 但指向 %s" % (i, txt, anc)); bad += 1
        if "HYPERLINK" in p.text:
            print("  p%-3d 残留 HYPERLINK 文本" % i); bad += 1
    print("\n问题总数:", bad)
    return bad

def rebuild(doc, out):
    tpl = find_template(doc)
    if tpl is None:
        print("找不到上标模板（文档内没有任何上标 [ ），无法重建"); return 1
    # 参考文献区起点（正文只处理其之前）
    texts = [p.text.strip() for p in doc.paragraphs]
    body_end = len(doc.paragraphs)
    for i, t in enumerate(texts):
        if t in ("参考文献", "References", "REFERENCES"):
            body_end = i; break
    fixed = 0
    for i in range(body_end):
        pe = doc.paragraphs[i]._p
        kids = list(pe)
        spans = []
        k = 0
        while k < len(kids):
            if is_sup(kids[k]) and rtext(kids[k]) == "[":
                e = None
                for j in range(k + 1, len(kids)):
                    if is_sup(kids[j]) and rtext(kids[j]) == "]":
                        e = j
                        break
                if e is not None:
                    nums = []
                    for m in range(k + 1, e):
                        for dg in re.findall(r"\d+", rtext(kids[m])):
                            v = int(dg)
                            if v not in nums:
                                nums.append(v)
                    spans.append((k, e, nums))
                    k = e + 1
                    continue
            k += 1
        for (s, e, nums) in reversed(spans):
            if not nums:
                for m in range(e, s - 1, -1):
                    kids[m].getparent().remove(kids[m])
                continue
            # 记下 "]" 之后的兄弟节点（删块后要插回这个位置）
            anchor = kids[e].getnext()
            parent = kids[e].getparent()
            for m in range(e, s - 1, -1):
                kids[m].getparent().remove(kids[m])
            new = [make_run(tpl, "[")]
            for idx, v in enumerate(nums):
                if idx:
                    new.append(make_run(tpl, ","))
                new.append(make_link(tpl, v))
            new.append(make_run(tpl, "]"))
            if anchor is not None:
                for el in new:
                    anchor.addprevious(el)
            else:
                for el in new:
                    parent.append(el)
            fixed += 1
    # 清理空超链接与残留 HYPERLINK 文本 run
    for p in doc.paragraphs:
        for h in list(p._p.iter(q("hyperlink"))):
            if not rtext(h).strip(): h.getparent().remove(h)
        for r in list(p._p.iter(q("r"))):
            if re.match(r"^\s*HYPERLINK\b", rtext(r)):
                r.getparent().remove(r)
    doc.save(out)
    print("重建 %d 处引用，已保存：%s" % (fixed, out))
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--report", action="store_true", help="只检查不修改")
    ap.add_argument("--out", help="输出文件（修改时必填）")
    a = ap.parse_args()
    d = Document(a.docx)
    if a.report or not a.out:
        sys.exit(1 if report(d) else 0)
    sys.exit(rebuild(d, a.out))
