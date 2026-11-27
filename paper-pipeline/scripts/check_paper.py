# -*- coding: utf-8 -*-
"""check_paper.py — 论文交付前自检（引用完整性/上标跳转/图表注句号/摘要字数/残留代码）

用法：
  python check_paper.py <paper.docx> [--min-refs 30] [--max-refs 50] [--abs-min 300] [--abs-max 500]

退出码：0 全通过；1 存在问题（逐个打印）
"""
import sys, re, argparse, zipfile
sys.stdout.reconfigure(encoding="utf-8")
from docx import Document
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def is_sup(r):
    rPr = r.find(W + "rPr")
    return rPr is not None and rPr.find(W + "vertAlign") is not None
def rtext(el):
    return "".join(t.text or "" for t in el.iter(W + "t"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--min-refs", type=int, default=30)
    ap.add_argument("--max-refs", type=int, default=50)
    ap.add_argument("--abs-min", type=int, default=300)
    ap.add_argument("--abs-max", type=int, default=500)
    ap.add_argument("--refs-heading", default=None, help="参考文献标题文字，默认自动识别“参考文献”/References")
    a = ap.parse_args()

    d = Document(a.docx)
    problems = []
    info = []

    paras = d.paragraphs
    texts = [p.text.strip() for p in paras]

    # 1) 定位参考文献区
    ref_head = a.refs_heading
    if ref_head is None:
        cand = [i for i, t in enumerate(texts) if t in ("参考文献", "REFERENCES", "References")]
        ref_head = texts[cand[0]] if cand else None
    start = texts.index(ref_head) + 1 if ref_head in texts else None

    # 2) 文末条目
    refs = {}
    if start is not None:
        for t in texts[start:]:
            m = re.match(r"^\[(\d+)\]", t)
            if m:
                refs[int(m.group(1))] = t
            elif t.startswith("附录") or t.startswith("Research Progress"):
                break
    nums = sorted(refs)
    if not nums:
        problems.append("未识别到参考文献条目（检查参考文献标题或编号格式 [1]）")
    else:
        if nums != list(range(1, len(nums) + 1)):
            missing = [n for n in range(1, max(nums) + 1) if n not in refs]
            dup = sorted({n for n in nums if nums.count(n) > 1})
            problems.append("参考文献编号不连续：缺 %s，重复 %s" % (missing or "无", dup or "无"))
        if not (a.min_refs <= len(nums) <= a.max_refs):
            problems.append("参考文献 %d 条，超出要求区间 [%d, %d]" % (len(nums), a.min_refs, a.max_refs))
        info.append("参考文献 %d 条，编号连续" % len(nums))

    # 3) 正文引用
    body_end = start if start else len(paras)
    cited = []
    for i in range(body_end):
        for m in re.finditer(r"\[(\d+(?:\s*[,，\-–—]\s*\d+)*)\]", texts[i]):
            for n in re.findall(r"\d+", m.group(1)):
                v = int(n)
                if v not in cited:
                    cited.append(v)
    if nums:
        unc = sorted(set(nums) - set(cited))
        dang = sorted(set(cited) - set(nums))
        if unc: problems.append("文末列出但正文未引用：%s" % unc)
        if dang: problems.append("正文引用但文末缺失：%s" % dang)
        if not unc and not dang:
            info.append("正文引用 %d 个编号，与文末一一对应" % len(cited))

    # 4) 引用上标与跳转
    bookmarks = {b.get(W + "name") for b in d.element.body.iter(W + "bookmarkStart")}
    bad_sup, bad_link = [], []
    for i in range(body_end):
        p = paras[i]
        # 非上标的整块 [n]
        for r in p._p.iter(W + "r"):
            if is_sup(r): continue
            if re.fullmatch(r"\[\d+(?:,\d+)*\]", rtext(r).strip()):
                bad_sup.append((i, rtext(r)))
        # 超链接锚点
        for h in p._p.iter(W + "hyperlink"):
            anc = h.get(W + "anchor")
            if not anc: continue
            txt = rtext(h)
            if not any(is_sup(x) for x in h.iter(W + "r")):
                bad_link.append((i, txt, "非上标"))
            if bookmarks and anc not in bookmarks:
                bad_link.append((i, txt, "锚点无效 " + anc))
            elif txt.isdigit() and anc != "ref_" + txt:
                bad_link.append((i, txt, "锚点错位 " + anc))
    if bad_sup:
        problems.append("引用未加上标：%d 处，例如 %s" % (len(bad_sup), bad_sup[:3]))
    if bad_link:
        problems.append("超链接跳转异常：%d 处，例如 %s" % (len(bad_link), bad_link[:3]))
    if not bad_sup and not bad_link:
        info.append("引用均为上标+可跳转")

    # 5) 残留域代码 / 错误串
    raw = "\n".join(texts)
    for pat in ("HYPERLINK", "ref_", "\\\\l", "TODO", "XXX"):
        if pat in raw:
            problems.append("正文残留代码串：%s（出现 %d 次）" % (pat, raw.count(pat)))

    # 6) 图注/表注句号
    def caption_ok(t):
        return t.rstrip().endswith(("。", ".", "）) "))
    cap_bad = []
    for t in texts:
        if re.match(r"^(图|表)\s*\d", t) or re.match(r"^(Fig\.|Table)\s*\d", t) or t.startswith(("注：", "Note", "Note:")):
            body = t.split("：", 1)[-1].strip() if t.startswith(("注：", "Note")) else t
            if body and not body.rstrip().endswith(("。", ".")):
                cap_bad.append(t[:36])
    if cap_bad:
        problems.append("图注/表注缺句末句号：%s" % cap_bad)
    else:
        info.append("图注表注句末标点齐全")

    # 7) 中文摘要字数
    for t in texts:
        if t.startswith("摘要") or t.startswith("摘  要") or t.startswith("摘 要"):
            n = len(t) - len(re.match(r"^摘\s*要\s*[：:]", t).group(0))
            if not (a.abs_min <= n <= a.abs_max):
                problems.append("中文摘要 %d 字，超出 [%d, %d]" % (n, a.abs_min, a.abs_max))
            else:
                info.append("中文摘要 %d 字" % n)
            break

    # 8) 摘要误加粗（常见事故）
    for p in paras[:8]:
        if p.text.strip().startswith("摘"):
            bold = [rtext(r) for r in p._p.iter(W + "r")
                    if r.find(W + "rPr") is not None and r.find(W + "rPr").find(W + "b") is not None]
            if len(bold) > 1 and any(len(x) > 4 for x in bold):
                problems.append("摘要正文被误加粗：%s" % [x[:12] for x in bold])
            break

    # 9) 结构
    info.append("段落 %d | 图 %d | 表 %d" % (len(paras), len(d.inline_shapes), len(d.tables)))

    print("== 自检：%s" % a.docx.split("\\")[-1])
    for x in info: print("  ok  " + x)
    if problems:
        print("\n== 待修 %d 项" % len(problems))
        for x in problems: print("  !!  " + x)
        return 1
    print("\n全部通过")
    return 0

if __name__ == "__main__":
    sys.exit(main())
