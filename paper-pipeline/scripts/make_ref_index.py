# -*- coding: utf-8 -*-
"""make_ref_index.py — 扫描文献 PDF 目录，生成“编号｜病种/抗原/平台/模型/页数”索引表

用法：
  python make_ref_index.py <文献目录> --out 索引.md [--refs-docx paper.docx]

无 --refs-docx 时只列文件名与页数；给了 docx 则把文末题录一并列出，
便于人工先把“编号 ↔ 文件”对齐（这是最易出错的一步）。
"""
import sys, os, re, argparse
sys.stdout.reconfigure(encoding="utf-8")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--out", default="文献索引.md")
    ap.add_argument("--refs-docx")
    a = ap.parse_args()

    try:
        import pymupdf
    except ImportError:
        print("需要 pymupdf：pip install pymupdf"); return 1

    files = {}
    for f in sorted(os.listdir(a.dir)):
        if f.lower().endswith(".pdf") and re.match(r"^\d{2}_", f):
            files[int(f[:2])] = f
    if not files:
        print("未找到以 NN_ 开头的 PDF"); return 1

    refs = {}
    if a.refs_docx:
        from docx import Document
        d = Document(a.refs_docx)
        on = False
        for p in d.paragraphs:
            t = p.text.strip()
            if t in ("参考文献", "References"):
                on = True; continue
            if on:
                m = re.match(r"^\[(\d+)\]\s*(.+)$", t)
                if m: refs[int(m.group(1))] = m.group(2)

    L = ["# 文献索引\n"]
    L.append("| 编号 | 题录 | 文件 | 页数 | 状态 |")
    L.append("|---|---|---|---|---|")
    bad = 0
    for n in sorted(files):
        path = os.path.join(a.dir, files[n])
        try:
            doc = pymupdf.open(path)
            pg = doc.page_count
            ok = pg > 0
        except Exception:
            pg, ok = 0, False
        if not ok: bad += 1
        L.append("| [%d] | %s | %s | %d | %s |" % (
            n, (refs.get(n, "")[:60] or "—"), files[n][3:60], pg, "OK" if ok else "**损坏**"))
    L.append("")
    L.append("> 共 %d 篇；损坏或缺失 %d 篇。" % (len(files), bad))
    L.append("> 损坏常见原因：下载被截断（文件很大但页数为 0），需重新获取。")
    open(a.out, "w", encoding="utf-8").write("\n".join(L))
    print("已生成 %s（%d 篇，损坏 %d）" % (a.out, len(files), bad))
    return 0 if bad == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
