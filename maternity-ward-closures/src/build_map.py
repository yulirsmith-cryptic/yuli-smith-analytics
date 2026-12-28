"""Build index.html (the interactive map) and the static figures. Run: python src/build_map.py"""
import base64, html, json, math, pathlib
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd
from closures import ROOT, load

df = load()
closed = df[df.status == "closed"]
recent = closed[closed.year_closed >= 2020]
counties = gpd.read_file(ROOT / "data/ca_counties.geojson").set_crs(4326).to_crs(3310)  # California Albers
assert set(df.county) <= set(counties.name)

# ---- tables
by_year = closed.year_closed.value_counts().sort_index().reindex(range(2012, 2027), fill_value=0)
by_year.rename("closures").to_csv(ROOT / "output/closures_by_year.csv", index_label="year")
by_county = closed.county.value_counts()
by_county.rename("closures").to_csv(ROOT / "output/closures_by_county.csv", index_label="county")
df.drop(columns=["latitude", "longitude"]).sort_values(["year_closed", "name"]).to_csv(ROOT / "output/all_closures.csv", index=False)

# ---- map geometry in screen units
minx, miny, maxx, maxy = counties.total_bounds
W = 700; k = W / (maxx - minx); H = (maxy - miny) * k
sx = lambda x: round((x - minx) * k, 1)
sy = lambda y: round((maxy - y) * k, 1)
def path(geom):
    d = ""
    for poly in getattr(geom, "geoms", [geom]):
        if poly.geom_type != "Polygon":
            continue
        for ring in [poly.exterior, *poly.interiors]:
            d += "M" + "L".join(f"{sx(x)},{sy(y)}" for x, y in ring.coords[:-1]) + "Z"
    return d
shapes = counties
county_svg = "".join(f'<path d="{path(g)}"><title>{html.escape(n)} County: {by_county.get(n, 0)} closed since 2012</title></path>'
                     for n, g in zip(shapes.name, shapes.geometry))
pts = gpd.GeoSeries(gpd.points_from_xy(df.longitude, df.latitude), crs=4326).to_crs(3310)
df["x"], df["y"] = [sx(p.x) for p in pts], [sy(p.y) for p in pts]
# hospitals in the same city share a point, so spread them in a small ring
for _, g in df.groupby("city"):
    if len(g) > 1:
        for i, ix in enumerate(g.index):
            a = 2 * math.pi * i / len(g)
            df.loc[ix, ["x", "y"]] = [df.x[ix] + 2.2 * math.cos(a), df.y[ix] + 2.2 * math.sin(a)]
rows = [dict(n=r["name"], y=int(r.year_closed), s=r.status, w=bool(r.entire_hospital_closed), c=r.city, k=r.county,
             x=round(r.x, 1), v=round(r.y, 1), t="" if pd.isna(r.note) else r.note, u=r.source)
        for _, r in df.sort_values(["year_closed", "name"]).iterrows()]
FONTS = ROOT.parent / "fonts"
page = (ROOT / "src/template.html").read_text()
subs = dict(FONT=base64.b64encode((FONTS / "figtree-latin.woff2").read_bytes()).decode(), W=W, H=round(H), COUNTIES=county_svg, DATA=json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"),
            N=len(closed), RECENT=len(recent), SHARE=round(100 * len(recent) / len(closed)),
            WHOLE=int(closed.entire_hospital_closed.sum()), LA=int(by_county["Los Angeles"]), SD=int(by_county["San Diego"]),
            NCOUNTIES=closed.county.nunique(), ANN=int((df.status == "announced").sum()))
for key, v in subs.items():
    page = page.replace("{{" + key + "}}", str(v))
assert "{{" not in page
(ROOT / "index.html").write_text(page)

# ---- static figures
INK, MUTED, OLD, NEW, LAND = "#191919", "#666666", "#6b3fa0", "#c4540e", "#efece6"
for f in ("Regular", "Bold"): font_manager.fontManager.addfont(FONTS / f"Figtree-{f}.ttf")
plt.rcParams.update({"font.family": "Figtree", "text.color": INK})
fig, ax = plt.subplots(figsize=(8.6, 4))
ax.bar(by_year.index, by_year, width=0.72, color=[NEW if y >= 2020 else OLD for y in by_year.index])
for y, n in by_year.items():
    ax.text(y, n + 0.2, n, ha="center", fontsize=10)
ax.set_xticks(by_year.index); ax.tick_params(length=0, labelsize=9, colors=MUTED); ax.yaxis.set_visible(False)
for s in ax.spines.values(): s.set_visible(False)
fig.suptitle("California hospitals that stopped delivering babies, by year", x=0.02, ha="left", fontsize=13, fontweight="bold")
fig.text(0.02, 0.01, "Years are approximate. 2026 covers closures found through December 28, 2026. Sources: CalMatters list plus news reports.", fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.98)); fig.savefig(ROOT / "figures/closures_by_year.png", dpi=180)

fig, ax = plt.subplots(figsize=(7, 8))
counties.plot(ax=ax, color=LAND, edgecolor="white", linewidth=0.8)
g = gpd.GeoDataFrame(df, geometry=pts.values)
for p, c in (("2012 to 2019", OLD), ("2020 or later", NEW)):
    q = g[g.period == p]; q.plot(ax=ax, color=c, markersize=46, edgecolor="white", linewidth=1, label=f"{p} ({len(q)})", zorder=3)
q = g[g.period == "Announced"]; q.plot(ax=ax, facecolor="white", edgecolor=NEW, markersize=46, linewidth=2, label=f"Announced ({len(q)})", zorder=3)
ax.legend(frameon=False, loc="upper right", fontsize=10); ax.set_axis_off()
fig.suptitle("Where California hospitals stopped delivering babies", x=0.05, ha="left", fontsize=13, fontweight="bold")
fig.tight_layout(); fig.savefig(ROOT / "figures/closures_map.png", dpi=160)
print({k: v for k, v in subs.items() if isinstance(v, int)}); print(by_county.head(6).to_dict(), by_year.to_dict())
