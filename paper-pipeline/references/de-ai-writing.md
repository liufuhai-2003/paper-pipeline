# Reducing AI-detection scores — what moves the number, what does not

Read this when the user has a numeric target on an AI-detection tool. Be candid about
limits; never promise a number you have not verified with a fresh report.

## What the detector actually scores

1. **Character-weighted totals and segment averages diverge sharply.** A reference list
   often scores near 0.00 and can be 40 percent of the characters; a high-scoring abstract
   may be 2 percent of characters yet dominate a segment average. Ask which number the
   user is judged on before optimizing.
2. **The signal is discourse structure, not vocabulary.** Synonym substitution does not
   move the score and often raises it. The model recognizes the shape of the genre:
   background, then "本文从四个方面", then "结果表明", then "制约因素包括", then "据此提出".

## What actually works

Rewrite at paragraph level, changing the order of argument:

- Start from the specific problem, not the field: "灭活苗打不出细胞免疫" rather than
  "为明确 mRNA 疫苗的研究现状与应用前景".
- Replace the enumerative skeleton with connected prose; "其一、其二、其三" becomes a
  sequence where each point follows from the previous one.
- Insert a judgement a template would not make: which evidence is strong, which is thin,
  where the comparison breaks down.
- Break uniform sentence length; detectors key on long, evenly built sentences.
- Change the sentence subject — from the topic to the object or the consequence.

## What does not work, and costs you

- Synonym swapping, sentence shuffling, filler adverbs.
- Rewriting the reference list: it already scores near zero, and editing it risks errors.
- Deleting content to lower an average: deleting text that carries citations breaks
  numbering.
- Rewriting table cells: the content is largely factual labels.

## Mandatory post-rewrite verification

Rewriting is the most common cause of collateral damage. After every round:

```
python scripts/check_paper.py paper.docx
python scripts/rebuild_citations.py paper.docx --report
```

Re-check specifically: citations still superscript and pointing at the right bookmark;
abstract not bolded and font not switched to 黑体; every numeric value and citation number
preserved; no duplicated or dropped phrases at paragraph boundaries.

## Convergence and honesty

Expect the score to fall for one or two rounds, then plateau. When a segment stays above
0.5 across two genuine rewrites, the remaining signal is structural — that paragraph still
reads as a textbook review paragraph. Offer two options: restructure the section, or accept
the score and address the genre constraint in the AI-use declaration.

## Tooling note

Detection sites often require login, captcha, or manual upload. Do not automate submission
of the user's manuscript to a third-party site without explicit permission for that upload.
Opening the page and letting the user upload is usually the right division of labour.
