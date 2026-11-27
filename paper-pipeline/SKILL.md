---
name: paper-pipeline
description: Run a graduate-level paper from literature search to a submission-ready DOCX/PDF with verified citations, checked formatting, and reduced AI-detection scores. Use when the user asks to write, finish, restyle, de-AI, or package a course paper or journal manuscript that must satisfy a school's formatting rules, reference counts, and plagiarism/AI-detection limits.
metadata:
  short-description: Literature-to-submission paper pipeline
---

# Paper Pipeline

Turn a topic into a submission-ready paper, with the reference library, figures, and
formatting all verified against the target journal's rules. The value of this skill is
**verification discipline**: most papers fail not on content but on citation numbering,
figure captions, reference counts, and formatting details.

## Phase 0 — Collect the five things only the user can supply

Do not start writing before these are settled. Ask once, compactly, and record the
answers in the project's `README.md` so later sessions do not re-ask.

1. **Paper requirements** — type (review / case analysis / original research), required
   section structure, length range, reference count range, whether an appendix or
   AI-use declaration is required, and how the length is measured (characters with or
   without punctuation, whether tables and figures count).
2. **Format specification** — the journal's or school's formatting document. If the user
   has a `.docx`/`.pdf` spec, extract it; otherwise read
   [references/format-spec.md](references/format-spec.md) for common Chinese-journal
   defaults and confirm each item with the user.
3. **Reference access** — which databases are reachable (CNKI and 万方 need a campus
   network), which sources block automated fetching, and which papers the user will
   download manually. See [references/literature-acquisition.md](references/literature-acquisition.md).
4. **AI-detection and plagiarism limits** — the numeric target, the tool used, and
   whether the reported number is character-weighted or a segment average.
5. **Token and cost budget** — how much iteration is acceptable. Prefer scripts over
   repeated manual inspection; see Token discipline below.

Also confirm author name, affiliation, email, student ID if required, supervisor,
whether a funding line exists, and the delivery format (PDF, DOCX, printed copy, appendix).

## Phase 1 — Skeleton and literature plan

1. Build the outline first and agree on section-level content before drafting. A review
   must compare and evaluate, not accumulate facts.
2. Plan the reference list as a **fixed numbered list** before writing a single citation.
   Keep it as a plain text file, one reference per block, so the whole list can be
   regenerated.
3. Decide the figure set early. Figures are expensive to redo; reserve them for things
   that genuinely need visual comparison (structure diagram, delivery routes,
   performance comparison chart).

## Phase 2 — Acquire and archive references

1. Download into a flat directory, one file per reference, named `NN_slug.pdf` where
   `NN` is the citation number. Numbering files first prevents the most common failure:
   a citation that points at the wrong paper.
2. Verify every file by **page count, not file size**. A truncated download produces a
   large file that opens with zero pages:

   ```
   python scripts/make_ref_index.py <refs-dir> --out refs-index.md --refs-docx paper.docx
   ```

   Anything flagged 损坏 must be re-downloaded. If a source blocks automation, ask the
   user to fetch that one file rather than substituting a similar paper.
3. Produce a reading index so the user can triage: number, topic, antigen or subject,
   platform or method, model, key result, which section cites it, page count.
4. Build the manuscript in two layers — a body-text file and a reference file — plus a
   build script that assembles the DOCX. Never hand-edit citations in Word.

## Phase 3 — Write

- Follow the journal's section structure and heading numbering exactly.
- Every claim that is not the author's own carries a citation at the point of claim.
- Prefer hedged claims over flat assertion when the evidence is preclinical.
- Keep abstract and conclusion consistent; the conclusion introduces no new numbers.
- Build figures with a script and keep the script in the project. Hand-placed text is
  what causes overlap defects at print size.
- Check figure text against its box bounds programmatically. Overflow is invisible at
  draft zoom and obvious in print.

## Phase 4 — Verify before delivery

Run the self-check on the actual deliverable file, not on the source text:

```
python scripts/check_paper.py paper.docx --min-refs 30 --max-refs 50 --abs-min 300 --abs-max 500
```

It checks reference numbering continuity, count within limits, every citation cited and
resolvable, superscript rendering with working bookmarks, residual `HYPERLINK`
fragments, caption punctuation, abstract length, and the common accident of a whole
abstract being bolded.

Then check page-level layout: export PDF, confirm page count, confirm each figure lands
on the intended page, and confirm no table splits leaving its caption orphaned.

## Phase 5 — Reduce the AI-detection score

Only when the user has a numeric target. Read
[references/de-ai-writing.md](references/de-ai-writing.md) first.

Working rules:

- Do not substitute synonyms. Detectors score discourse structure, not vocabulary.
- Rewrite at paragraph level: change what the paragraph argues first, not the order of
  its words.
- Preserve every number, citation, and technical term. Losing a citation while
  paraphrasing is worse than a high score.
- After every rewrite round, re-run `scripts/check_paper.py` and
  `scripts/rebuild_citations.py --report`. Rewriting is the most common cause of broken
  citations and of accidentally bolded or restyled runs.

Repair what the checks find, in this order:

```
python scripts/rebuild_citations.py paper.docx --out fixed.docx
python scripts/fix_runs.py fixed.docx --out fixed2.docx --abstract-unbold --strip-hyperlink-text
python scripts/check_paper.py fixed2.docx
```

`rebuild_citations.py` regenerates every citation block from the numbers it reads, so it
repairs anchors, flattened superscripts and empty hyperlinks in one pass. `fix_runs.py`
handles the run-level damage — a bolded abstract, stray `HYPERLINK` text, empty links.
Always work on a copy and confirm with the checker before replacing the deliverable.
- Restore formatting explicitly. A rewrite that harvests a run template from a bold label
  will bold the entire paragraph.

Be honest when the target is below what text editing can reach. Detectors identify genre
conventions; a review abstract that follows the genre scores high however it is worded.
Offer the structural alternative instead of promising a number.

## Phase 6 — Package and summarize

Deliver a numbered directory layout the user can hand in as one folder:

```
01_submission/        the DOCX and PDF actually submitted
02_references/        numbered full texts plus the reading index
03_format-spec/       the journal rules used
04_figures/           final images plus generation scripts
05_working/           history, scripts, check outputs, detection reports
06_final-locked/      read-only copy plus checksum
```

Packaging rules:

- Keep a **read-only final copy** with an MD5 recorded so later edits cannot silently
  change the submitted file.
- Snapshot before any bulk reorganization, excluding regenerable caches.
- Delete one-off debugging scripts and intermediate renders; keep scripts that rebuild
  the paper or the figures.
- Delete top-level duplicates only after verifying sizes match.

Finish with a written inventory so the user can see what exists:

```
python scripts/inventory.py <project-root> --out 文件清单.md
```

The final summary states: what is in the submission folder, what each subfolder holds,
what was verified and with which numbers, which references still lack full text, and
which file is the authoritative version.

## Token discipline

- Prefer scripts to repeated visual inspection. A layout check written once and run
  costs a fraction of loading ten screenshots.
- Never paste a whole manuscript into context to inspect a few fields; query the DOCX
  with a script and print only the fields in question.
- When a check fails, fix and re-run the same script instead of re-reading the document.
- Batch independent inspection into one command that prints a compact table.
- Reserve full-file reads for the first pass, not every iteration.

## Failure modes seen in practice

| Symptom | Cause | Fix |
|---|---|---|
| Citation shows [36] but jumps to the wrong paper | Number rewritten without updating the bookmark anchor | `scripts/rebuild_citations.py` |
| Whole abstract is bold | Rewrite reused a bold label run as the render template | Strip `w:b` from all runs after the label |
| File is tens of MB but 0 pages | Truncated download | Re-download; verify page count |
| Reference count off by one | A citation was deleted while trimming text | Re-run `check_paper.py`, reconcile body and list |
| Figure text overlaps a box edge | Text width exceeded the rectangle | Recompute bounds in the plotting script |
| A later edit overwrote the submitted file | Build script writes to the submission path | Keep `06_final-locked/` read-only |
