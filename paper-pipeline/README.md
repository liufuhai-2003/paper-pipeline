# paper-pipeline

Codex skill: a graduate-paper pipeline from literature search to a submission-ready
DOCX/PDF, with verified citations, formatting checks, and AI-detection reduction.

## Install

Copy this folder into your skills directory:

- Windows: `%USERPROFILE%\.codex\skills\paper-pipeline`
- macOS/Linux: `~/.codex/skills/paper-pipeline`

Restart Codex, then invoke with `$paper-pipeline`.

Or clone and copy:

```bash
git clone <your-repo-url>
cp -r <your-repo>/paper-pipeline ~/.codex/skills/
```

## Contents

| Path | Purpose |
|---|---|
| SKILL.md | Six-phase workflow |
| references/format-spec.md | Chinese-journal formatting checklist |
| references/literature-acquisition.md | Which sources allow automated download |
| references/de-ai-writing.md | What lowers AI-detection scores |
| scripts/check_paper.py | Pre-delivery self-check |
| scripts/rebuild_citations.py | Rebuild superscript citations with hyperlinks |
| scripts/fix_runs.py | Repair bolded abstracts, stray HYPERLINK text |
| scripts/make_ref_index.py | Reference index with page counts |
| scripts/inventory.py | Project file inventory |

## Requirements

```bash
pip install python-docx pymupdf
```

## Usage

```bash
python scripts/check_paper.py paper.docx --min-refs 30 --max-refs 50
python scripts/rebuild_citations.py paper.docx --report
python scripts/rebuild_citations.py paper.docx --out fixed.docx
python scripts/fix_runs.py fixed.docx --out fixed2.docx --abstract-unbold
python scripts/make_ref_index.py <refs-dir> --out refs-index.md --refs-docx paper.docx
python scripts/inventory.py <project-root> --out file-list.md
```
