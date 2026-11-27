# Literature acquisition — what fails, and how to get around it

Read this before attempting bulk downloads. Most wasted effort in this workflow goes into
retrying sources that will never hand a PDF to an automated fetch.

## Classify the source first

| Source type | Automated fetch | Realistic approach |
|---|---|---|
| Open access (Frontiers, MDPI, PLOS, PMC, bioRxiv, Hindawi) | Usually works | Fetch the PDF endpoint directly; verify page count |
| Publisher behind anti-bot (Elsevier, Springer, Wiley) | Often 403 or Cloudflare | Do not fight it. Hand the DOI to the user |
| Chinese databases (CNKI, 万方, 维普) | Needs campus network, login, captcha | User downloads manually |
| Chinese journal's own site | Frequently 503 or TLS reset to scripts | Try once, then hand off |
| Preprint servers, institutional repositories | Usually works | Fall back here when the published version is blocked |

## Hard rules

1. **Never substitute a similar paper** for one you could not obtain. A citation whose
   full text you never saw, but whose title resembles another paper, is a fabricated
   reference. If it cannot be fetched, mark it 全文待获取 and tell the user.
2. **Verify page count, not file size.** A truncated download yields a large file that
   opens with zero pages. If the file's final bytes are compressed stream data rather than
   `%%EOF`, it is truncated:

   ```
   python scripts/make_ref_index.py <dir> --out idx.md
   ```

   Anything marked 损坏 needs re-downloading.
3. **Confirm identity, not just the title.** For open access the first page may be a
   licence page; match author names and journal, and print the opening ~300 characters to
   eyeball it.
4. **Number files as `NN_slug.pdf` immediately.** Renaming later, after citations exist,
   is where numbering drifts away from the reference list.

## When handing off to the user

State precisely: the citation number and full entry, the DOI or landing-page URL, the
directory to drop the file into, that the filename does not matter, and that you will
verify it on arrival.

On arrival: verify page count, verify the first page matches the entry, rename, and re-run
the reference index. Do not silently accept a file whose title differs from the citation.

## Metadata side channel

Crossref is usable for DOIs but has poor coverage of Chinese journals. A title search
returning unrelated results is not evidence that a reference is fake. Better evidence: the
journal's own site, the CNKI catalogue page, or a Chinese search engine. Never use a failed
search as grounds to alter or drop a reference the user supplied.

## After acquisition

Generate the index, then add a column of your own judgement — topic, key result, which
section cites it — so the user can decide what to read instead of opening 45 PDFs.
