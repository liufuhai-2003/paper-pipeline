# Format specification — what to extract, and where it usually breaks

Read this when the user has not supplied a journal spec, or to sanity-check a spec that is
incomplete. These are the items that actually cause rejections or lost marks.

## Items to extract from any spec

| Item | Typical Chinese-journal value | Why it matters |
|---|---|---|
| Page size / margins | A4, 上下 2.6 cm，左右 3.0 cm | Changes line breaks and page count |
| Title | 黑体二号 / 三号，居中 | School-specific |
| Author line | 宋体小四，居中，姓名间空一格 | `吴 晴` not `吴晴` |
| Affiliation | 宋体小五，含邮编 | Must match the official English name |
| Chinese abstract | 宋体小五，300–500 字 | Hard limit; count without the 摘要: label |
| Keywords | 3–8 个，分号分隔 | Count matters |
| 中图分类号 / 文献标志码 | S852.5 / A | Leave 文章编号 blank |
| Heading levels | 一级黑体小四，二三级黑体五号 | Numbering: 1 / 1.1 / 1.1.1 |
| Body | 宋体五号（9 pt），行距 1.35–1.5，首行缩进 2 字符 | Most common deviation |
| English abstract | Times New Roman 五号，与中文严格对应 | Must not introduce new claims |
| Figure caption | 宋体小五，中英双语，**句末加句号** | Frequently missed |
| Table caption | 三线表，中英双语，**句末加句号** | Frequently missed |
| Table note | 注：开头，句号结尾，全角半角统一 | Check mixed punctuation |
| References | GB/T 7714；中文条目附英文对照 | See below |
| First-page footnote | 收稿日期 / 基金项目 / 作者简介（含 E-mail） | A blank footnote is a common defect |

## Reference formatting (GB/T 7714)

Chinese entries carry a second line with the English equivalent:

```
[9] 李雯馨, 展光建, 王阳, 等. mRNA疫苗及其在动物疫病防控中的应用研究进展[J]. 中国动物检疫, 2025, 42(11): 56-63.
    LI W X, ZHAN G J, WANG Y, et al. Research progress of mRNA vaccines and their application in animal disease prevention and control[J]. China Animal Quarantine, 2025, 42(11): 56-63.
```

Checks that catch real errors:

- The English line must belong to **that** entry. Copying the previous entry's English
  line is a classic and invisible defect — compare author initials and journal name.
- English journal entries: `Author. Title. Journal. Year;Vol(Issue):Pages.` Do not append
  DOIs unless the spec demands them.
- Watch for duplicated punctuation left by automated conversion (`Systems?. Vaccines`).
- Numbering follows order of first citation. If an entry is dropped mid-revision,
  renumber the list and every citation, then re-run the checker.

## Layout traps

- Table longer than one page: set `cantSplit` on rows and let it continue, but keep the
  header row repeating (`tblHeader`).
- Figure caption pushed to the next page: set `keep_with_next` on the figure paragraph
  and the Chinese caption.
- English abstract on its own page while the appendix follows: put the page break before
  the English title, not before the appendix.
- Empty spacer paragraphs used to control pagination drift when text length changes;
  prefer paragraph spacing (`space_before`) over blank paragraphs.

## Word-level accidents to check after any automated rewrite

1. Whole paragraph bolded because the run template came from a bold label.
2. Font switched to 黑体 because the template came from a heading run.
3. Superscript citations flattened to normal text, or lost entirely.
4. Hyperlink anchors still pointing at the previous numbering.

All four are detectable with `scripts/check_paper.py` plus one visual pass on page 1.
