# Who speaks for birth when HHS asks about AI?

In December 2025 the U.S. Department of Health and Human Services (HHS) asked the public how it should speed up the use of AI in clinical care. It got 447 comments. I'm a midwife, so I wanted to know how many of them were thinking about pregnancy and birth, and whether anyone mentioned the people who do this work.

Almost no one did. Of the 442 comments I could analyze, 31 (7%) mention pregnancy, birth or newborns at all. One is mainly about birth, and it comes from a company that sells fetal monitoring software.

![Areas of care mentioned](figures/clinical_areas.png)

## What I found

- **Midwives appear in 2 comments, both times in a footnote or citation.** Doulas appear in none. Community health workers appear in 7. Physicians or doctors appear in 208.
- **Of the 31 comments that mention birth, 13 do it in passing.** Another 17 make a point that involves it, like flagging a high-risk pregnancy or the race-adjusted calculator for vaginal birth after cesarean.
- **No comment lists a midwifery, doula or obstetric organization as its author.**

![Health workers named](figures/health_workers_named.png)

I read this as a gap in who gets asked and who has time to answer. A small practice or a doula collective doesn't have a policy team watching federal notices, and a software company does. HHS will still hear about AI in birth; it may just hear about it from vendors.

## How it works

1. `src/corpus.py` downloads the comments, joins the comment box with the text of the attachments, and drops 4 exact duplicates and 1 comment with no readable text.
2. `src/terms.py` holds the search patterns.
3. `analysis.ipynb` counts comments that use each term, compares organizations with everyone else, and builds the charts.
4. The 31 birth-related comments were sorted by level after reading the passages around each match. Claude, an AI assistant, did the first sort. The results are in [output/comments_mentioning_birth.csv](output/comments_mentioning_birth.csv), with a link to every comment.

To run it:

```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

## Limits

- This was a request for information, which comes before any rule. It isn't a vote on a proposed regulation.
- The counts show whether a term appears. They don't measure how much a comment cares about a topic, which is why the birth-related ones were also read one by one.
- Some attachments are scans or lost their formatting when converted to text, so a few mentions could be missed. Nine comments have at least one attachment with no text.
- "No organization listed" is not the same as "an individual." Some of those comments attach letters from groups or experts.
- The 31 comments were sorted once, and no second reader has checked the sort yet.

The data and its sources are described in [data/README.md](data/README.md). The code and the first draft of this page were written with Claude.

Yuli Smith, LM, CPM, IBCLC
