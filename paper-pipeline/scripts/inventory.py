# -*- coding: utf-8 -*-
"""inventory.py — 项目文件总览：每个目录的文件数、体积、关键文件清单，输出 Markdown

用法：
  python inventory.py <项目根目录> [--out 文件清单.md] [--exclude _browser_profile,__pycache__]
"""
import sys, os, argparse, time
sys.stdout.reconfigure(encoding="utf-8")

def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024: return "%.1f %s" % (n, u)
        n /= 1024

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", default=None)
    ap.add_argument("--exclude", default="_browser_profile,__pycache__,.git")
    ap.add_argument("--top", type=int, default=6, help="每目录列出多少个关键文件")
    a = ap.parse_args()
    ex = {x.strip() for x in a.exclude.split(",") if x.strip()}

    L = ["# 项目文件清单\n", "> 生成于 %s\n" % time.strftime("%Y-%m-%d %H:%M")]
    grand_files = grand_bytes = 0
    rows = []
    for name in sorted(os.listdir(a.root)):
        p = os.path.join(a.root, name)
        if not os.path.isdir(p) or name in ex: continue
        files, total = [], 0
        for r, ds, fs in os.walk(p):
            ds[:] = [d for d in ds if d not in ex]
            for f in fs:
                fp = os.path.join(r, f)
                try: total += os.path.getsize(fp)
                except OSError: pass
                files.append(os.path.relpath(fp, p))
        rows.append((name, len(files), total, sorted(files)))
        grand_files += len(files); grand_bytes += total

    L.append("| 目录 | 文件数 | 体积 |")
    L.append("|---|---|---|")
    for name, n, s, _ in rows:
        L.append("| %s | %d | %s |" % (name, n, human(s)))
    L.append("| **合计** | **%d** | **%s** |" % (grand_files, human(grand_bytes)))
    L.append("")
    for name, n, s, files in rows:
        L.append("## %s（%d 个文件，%s）\n" % (name, n, human(s)))
        for f in files[:a.top]:
            L.append("- %s" % f)
        if n > a.top:
            L.append("- …… 另有 %d 个" % (n - a.top))
        L.append("")

    out = "\n".join(L)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out)
        print("已生成 %s（%d 个目录，%d 个文件，%s）" % (a.out, len(rows), grand_files, human(grand_bytes)))
    else:
        print(out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
