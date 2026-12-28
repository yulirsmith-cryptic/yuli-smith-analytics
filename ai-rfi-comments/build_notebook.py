"""Writes analysis.ipynb. Run it with: jupyter nbconvert --to notebook --execute --inplace analysis.ipynb"""
import nbformat as nbf
nb = nbf.v4.new_notebook(); C=[]
md=lambda s:C.append(nbf.v4.new_markdown_cell(s.strip())); co=lambda s:C.append(nbf.v4.new_code_cell(s.strip()))
md("""
# Who speaks for birth when HHS asks about AI?

In December 2025 the U.S. Department of Health and Human Services (HHS) asked the public how it should speed up the use of AI in clinical care. This notebook reads the comments it got back and asks how many of them mention pregnancy, birth, newborns, or the people who care for them.
""")
co("""
import sys, re, math, collections
sys.path.insert(0, "src")
import pandas as pd, matplotlib.pyplot as plt
from matplotlib import font_manager
import corpus, terms
df = pd.DataFrame(corpus.load())
df["group"] = df.organization.ne("").map({True: "Organization", False: "No organization listed"})
df.groupby("group").words.agg(comments="count", median_words="median", total_words="sum")
""")
md("""
## Which health workers get named

Family caregivers are left out on purpose. HHS used the word "caregivers" in one of its own questions, and many commenters pasted the questions into their letters, so a count of that word mostly measures HHS.
""")
co("""
def share(patterns):
    out = {k: df.text.str.contains(p, flags=re.I, regex=True) for k, p in patterns.items()}
    t = pd.DataFrame({"comments": {k: int(v.sum()) for k, v in out.items()}})
    t["percent"] = (100 * t.comments / len(df)).round(1)
    return t, pd.DataFrame(out)
workers, W = share(terms.WORKERS)
workers.to_csv("output/health_workers_named.csv", index_label="group")
workers
""")
co("""
INK, MUTED, GRID, BASE, HI = "#191919", "#666666", "#e6e6e6", "#a9b4c2", "#6a4ce2"
for f in ("Regular", "Bold"): font_manager.fontManager.addfont(f"../fonts/Figtree-{f}.ttf")
plt.rcParams.update({"font.family": "Figtree", "font.size": 11, "axes.edgecolor": GRID, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK, "figure.facecolor": "white"})
def bars(t, highlight, title, note, path):
    t = t.sort_values("comments")
    fig, ax = plt.subplots(figsize=(8.6, 0.46 * len(t) + 1.7))
    ax.barh(t.index, t.comments, height=0.62, color=[HI if i in highlight else BASE for i in t.index])
    for y, (n, p) in enumerate(zip(t.comments, t.percent)):
        ax.text(n + 3, y, f"{n}  ({p:g}%)", va="center", fontsize=10, color=INK)
    ax.set_xlim(0, t.comments.max() * 1.17); ax.xaxis.set_visible(False); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.01, note, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(path, dpi=180); plt.show()
NOTE = f"Number of comments that use the term at least once, out of {len(df)}. Source: docket HHS-ONC-2026-0001, regulations.gov."
bars(workers, {"Midwives", "Doulas", "Community health workers"}, "Health workers named in comments on AI in clinical care", NOTE, "figures/health_workers_named.png")
""")
md("## How pregnancy and birth compare with other areas of care")
co("""
areas, A = share(terms.CLINICAL_AREAS)
areas.to_csv("output/clinical_areas.csv", index_label="area")
topics, T = share(terms.POLICY_TOPICS)
topics.to_csv("output/policy_topics.csv", index_label="topic")
bars(areas, {"Pregnancy, birth and newborns"}, "Areas of care mentioned in comments on AI in clinical care", NOTE, "figures/clinical_areas.png")
display(areas, topics)
""")
md("""
Longer comments mention more things, so a rate can be driven by a few long documents. The next table repeats the count for comments of 500 words or more.
""")
co("""
long = df.words >= 500
pd.DataFrame({"all_%": (100 * A.mean()).round(1), "500_words_or_more_%": (100 * A[long].mean()).round(1)}).assign(n_long=int(long.sum()))
""")
md("""
## Reading every comment that mentions birth

A word match says nothing about what the comment argues. So each matching comment was read around every match and sorted into one of three levels: birth is the main topic, birth is part of a point about AI, or birth is mentioned in passing (a citation, a job title, a list).
""")
co("""
hits = df[A["Pregnancy, birth and newborns"]].copy()
hits["mentions"] = hits.text.str.count(terms.BIRTH, flags=re.I)
coded = pd.read_csv("data/birth_passages_coded.csv")
assert set(coded.id) == set(hits.id), set(coded.id) ^ set(hits.id)
hits = hits.merge(coded, on="id")
hits["organization"] = hits.organization.replace("", "(no organization listed)")
hits["link"] = "https://www.regulations.gov/comment/" + hits.id
cols = ["id", "organization", "words", "mentions", "level", "what_the_passage_says", "link"]
hits[cols].to_csv("output/comments_mentioning_birth.csv", index=False)
levels = hits.level.value_counts().reindex(["main topic", "point", "passing"])
print(levels.to_string()); print(f"{len(hits)} of {len(df)} comments = {100*len(hits)/len(df):.1f}%")
pd.set_option("display.max_colwidth", 110); hits[cols[1:6]]
""")
md("## What sets organizations apart from everyone else")
md("""
This compares word use between comments filed by an organization and comments with no organization listed. It uses the log-odds ratio with an informative Dirichlet prior (Monroe, Colaresi and Quinn, 2008), which keeps rare words from dominating. Each word is counted once per comment, so one long document can't swing it.
""")
co("""
STOP = set("the of and to in a for is that on as with are be this by or an from at it not we can which our their have will its may these has should also such more they i my you your was were if but than there been who what how when all any do does would could into about other those so us them he she his her me am".split())
def vocab(t): return {w for w in re.findall(r"[a-z][a-z'-]{2,}", t.lower()) if w not in STOP and len(w) < 20}
cnt = {g: collections.Counter() for g in df.group.unique()}
for g, t in zip(df.group, df.text): cnt[g].update(vocab(t))
a, b = cnt["Organization"], cnt["No organization listed"]; prior = a + b
words = [w for w, n in prior.items() if n >= 25]
A0 = 500; tot = sum(prior[w] for w in words); na = sum(a[w] for w in words); nb_ = sum(b[w] for w in words)
rows = []
for w in words:
    p = A0 * prior[w] / tot
    d = math.log((a[w] + p) / (na + A0 - a[w] - p)) - math.log((b[w] + p) / (nb_ + A0 - b[w] - p))
    rows.append((w, a[w], b[w], d / math.sqrt(1 / (a[w] + p) + 1 / (b[w] + p))))
lo = pd.DataFrame(rows, columns=["word", "org_comments", "other_comments", "z"]).sort_values("z")
lo.round(2).to_csv("output/distinctive_words.csv", index=False)
print("Used more by commenters with no organization listed"); display(lo.head(20).reset_index(drop=True).round(2))
print("Used more by organizations"); display(lo.tail(20)[::-1].reset_index(drop=True).round(2))
""")
nb.cells=C; nb.metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}}
nbf.write(nb,"analysis.ipynb")
