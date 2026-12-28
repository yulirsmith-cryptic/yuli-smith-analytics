"""Writes analysis.ipynb. Run it with: jupyter nbconvert --to notebook --execute --inplace analysis.ipynb"""
import nbformat as nbf
nb = nbf.v4.new_notebook(); C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip())); co = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))
md("""
# How many California births does Medi-Cal pay for?

People in maternal health say "about 40%" all the time. This notebook checks that figure against birth certificate counts from CDC WONDER, then looks at how far each county sits from it.

CDC's label for the payer is Medicaid. In California that is Medi-Cal.
""")
co("""
import sys
sys.path.insert(0, "src")
import pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
from matplotlib.patches import Patch
import births

state = births.state()
state.to_csv("output/state_payer_share_by_year.csv")
state
""")
md("""
The shares leave out births with no payer recorded. That group is small, but it has grown, so here is the Medi-Cal share both ways.
""")
co("""
raw = pd.read_csv("data/state_payer_by_year.csv").pivot(index="year", columns="payer", values="births")
all_births = raw.sum(axis=1)
pd.DataFrame({
    "births": all_births,
    "payer unknown (%)": (100 * raw["Unknown or Not Stated"] / all_births).round(2),
    "Medi-Cal, known payers only (%)": state["Medicaid"],
    "Medi-Cal, all births (%)": (100 * raw["Medicaid"] / all_births).round(1),
})
""")
co("""
INK, MUTED, GRID, PURPLE, ORANGE, BASE = "#191919", "#666666", "#e6e6e6", "#6b3fa0", "#c4540e", "#a9b4c2"
for f in ("Regular", "Bold"): font_manager.fontManager.addfont(f"../fonts/Figtree-{f}.ttf")
plt.rcParams.update({"font.family": "Figtree", "font.size": 11, "axes.edgecolor": GRID, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "figure.facecolor": "white"})
SRC = "Source: CDC WONDER, Natality 2016-2025, by mother's county of residence. Shares of births with a known payer."

fig, ax = plt.subplots(figsize=(8.6, 4.6))
for col, name, color in [("Private Insurance", "Private insurance", ORANGE), ("Medicaid", "Medi-Cal", PURPLE)]:
    s = state[col]
    ax.plot(s.index, s, color=color, lw=2, marker="o", ms=5)
    ax.annotate(f"{name}\\n{s.iloc[-1]:g}%", (s.index[-1], s.iloc[-1]), xytext=(10, 0), textcoords="offset points", va="center")
    ax.annotate(f"{s.iloc[0]:g}%", (s.index[0], s.iloc[0]), xytext=(0, 9 if col != "Medicaid" else -18), textcoords="offset points", ha="center")
ax.set_ylim(0, 62); ax.set_xlim(2015.6, 2026.9); ax.set_xticks(range(2016, 2026)); ax.yaxis.set_major_formatter("{x:.0f}%")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
fig.suptitle("Medi-Cal has paid for about 4 in 10 California births since 2019", x=0.01, ha="left", fontsize=13, fontweight="bold")
fig.text(0.01, 0.01, SRC.replace("mother's county", "mother's state"), fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig("figures/state_trend.png", dpi=180); plt.show()
""")
md("""
## County by county

CDC names 35 California counties, the ones with 100,000 people or more. The other 23 are added together as "Unidentified Counties," so they get one shared number here.
""")
co("""
c = births.county()
t = c.pivot(index=["county", "fips"], columns="year", values="Medicaid").rename(columns={2016: "medi_cal_2016", 2025: "medi_cal_2025"})
t["change_points"] = (t.medi_cal_2025 - t.medi_cal_2016).round(1)
t["other_payer_2025"] = c[c.year == 2025].set_index(["county", "fips"])["Other"].where(lambda x: x > 0)  # blank where CDC hides the count
t["births_with_known_payer_2025"] = c[c.year == 2025].set_index(["county", "fips"])["births_with_known_payer"]
t = t.sort_values("medi_cal_2025", ascending=False)
t.to_csv("output/county_medi_cal_share.csv")
t
""")
co("""
named = t.drop(index=births.SMALL, level="county")
print("Counties named by CDC:", len(named))
print("Half or more of births on Medi-Cal in 2025:", (named.medi_cal_2025 >= 50).sum())
print("Range in 2025:", named.medi_cal_2025.min(), "to", named.medi_cal_2025.max())
print("Moved 10 points or more either way:", ", ".join(named[named.change_points.abs() >= 10].index.get_level_values("county")))

# How far could the hidden cells move a county? CDC hides counts of 1 to 9; one more cell (17 births) is withheld here.
hidden = births.county_raw(); hidden = hidden[hidden.payer.isin(births.KNOWN) & ~hidden.births.str.isdigit()]
known = c.set_index(["county", "year"])
worst = max(known.loc[(r.county, r.year), "Medicaid"] * (1 - 1 / (1 + (17 if r.births == "Withheld" else 9) / known.loc[(r.county, r.year), "births_with_known_payer"]))
            for r in hidden.itertuples())
print(f"Largest possible effect of a hidden cell on a county's Medi-Cal share: {worst:.2f} points")
""")
co("""
g = gpd.read_file("data/ca_counties.geojson").merge(t.reset_index()[["fips", "medi_cal_2025"]], on="fips", how="left").to_crs(3310)
bounds = [20, 30, 40, 50, 60, 70]
cmap = LinearSegmentedColormap.from_list("p", ["#e9e0f5", "#c5afe2", "#9c79c9", "#6b3fa0", "#3f1f66"], N=5)
norm = BoundaryNorm(bounds, 5)
fig, ax = plt.subplots(figsize=(8.2, 8.8))
g[g.medi_cal_2025.isna()].plot(ax=ax, color="#f3f3f3", edgecolor="#c9c9c9", hatch="////", lw=0.5)
g[g.medi_cal_2025.notna()].plot(ax=ax, color=[cmap(norm(v)) for v in g.medi_cal_2025.dropna()], edgecolor="white", lw=0.8)
for name, dx, dy in [("Merced", 0, 0), ("Tulare", 0, 0), ("Kern", 0, 0), ("Fresno", 0, 0), ("Imperial", 0, 0), ("Riverside", 0, 0), ("San Bernardino", 0, 0),
                     ("San Diego", 0, 0), ("Los Angeles", 0, 0), ("Shasta", 0, 0), ("Monterey", 0, 0)]:
    r = g[g.name == name].iloc[0]; p = r.geometry.representative_point()
    star = "*" if name == "Monterey" else ""
    ax.text(p.x + dx, p.y + dy, f"{name}\\n{int(r.medi_cal_2025 + 0.5)}%{star}", ha="center", va="center", fontsize=7.5,
            color="white" if r.medi_cal_2025 >= 50 else INK)
ax.set_axis_off()
h = [Patch(color=cmap(i), label=f"{bounds[i]} to {bounds[i+1]}%") for i in range(5)]
small = t.loc[births.SMALL].medi_cal_2025.iloc[0]
h.append(Patch(facecolor="#f3f3f3", edgecolor="#c9c9c9", hatch="////", label=f"Not named by CDC\\n({small:.0f}% as a group)"))
ax.legend(handles=h, title="Births paid by Medi-Cal", loc="upper right", frameon=False, alignment="left", fontsize=10)
fig.suptitle("Medi-Cal's share of births runs from 21% to 67% by county, 2025", x=0.02, ha="left", fontsize=13, fontweight="bold")
fig.text(0.02, 0.012, "* Monterey records another 34% of births under \\"Other\\" payers, so its Medi-Cal share may be too low.\\n" + SRC, fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig("figures/county_map_2025.png", dpi=170); plt.show()
""")
co("""
o = t.reset_index().sort_values("medi_cal_2025").reset_index(drop=True)
label = o.county.replace({births.SMALL: "23 smaller counties together", "Monterey": "Monterey*"})
fig, ax = plt.subplots(figsize=(8.6, 10.6))
ax.hlines(o.index, o.medi_cal_2016, o.medi_cal_2025, color="#cfd5dd", lw=2)
ax.scatter(o.medi_cal_2016, o.index, s=46, color="white", edgecolor=MUTED, lw=1.5, zorder=3, label="2016")
ax.scatter(o.medi_cal_2025, o.index, s=52, color=PURPLE, zorder=4, label="2025")
sv = state.loc[2025, "Medicaid"]
ax.axvline(sv, color=ORANGE, lw=1.2, zorder=1); ax.text(sv + 0.5, len(o) - 0.3, f"State, 2025: {sv:g}%", fontsize=9.5)
ax.set_yticks(o.index, label); ax.tick_params(axis="y", colors=INK, length=0); ax.tick_params(axis="x", length=0)
ax.set_ylim(-0.8, len(o) + 0.5); ax.set_xlim(15, 78); ax.xaxis.set_major_formatter("{x:.0f}%"); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
ax.legend(loc="lower right", frameon=False)
fig.suptitle("Medi-Cal's share of births by county, 2016 and 2025", x=0.01, ha="left", fontsize=13, fontweight="bold")
fig.text(0.01, 0.008, "* Monterey records another 34% of 2025 births under \\"Other\\" payers.\\n" + SRC, fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.03, 1, 0.98)); fig.savefig("figures/county_change.png", dpi=170); plt.show()
""")
md("""
## What is inside "Other"

Monterey's Medi-Cal share drops from about half to 28%, and its "Other" share more than doubles. CDC split "Other" into finer groups for California through 2021, so that year gives a hint about what is in there.
""")
co("""
d = pd.read_csv("data/other_payer_detail_2021.csv").pivot(index="payer_detail", columns="county", values="births")
d.assign(**{f"{k} (%)": (100 * d[k] / d[k].sum()).round(1) for k in ["Monterey", "San Diego"]})
""")
nb.cells = C
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
for i, cell in enumerate(nb.cells): cell["id"] = f"cell-{i:02d}"
nbf.write(nb, "analysis.ipynb")
