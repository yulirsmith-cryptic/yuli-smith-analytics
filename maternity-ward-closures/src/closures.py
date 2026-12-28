"""Load and combine the closure lists. Shared by the map builder and the notebook."""
import pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load():
    base = pd.read_csv(ROOT / "data/calmatters_closures_2025-08-25.csv", dtype={"state_id": str})
    base["status"], base["source"] = "closed", "https://github.com/CalMatters/maternity-closures-data"
    added = pd.read_csv(ROOT / "data/added_closures.csv")
    df = pd.concat([base, added], ignore_index=True)
    for c in ("name", "city", "county"):
        df[c] = df[c].str.strip()
    df["entire_hospital_closed"] = df.entire_hospital_closed.astype(str).str.upper().eq("TRUE")
    df["period"] = "2012 to 2019"
    df.loc[df.year_closed >= 2020, "period"] = "2020 or later"
    df.loc[df.status == "announced", "period"] = "Announced"
    df = df.merge(pd.read_csv(ROOT / "data/city_points.csv").drop(columns="source"), on="city", how="left")
    df = df.merge(pd.read_csv(ROOT / "data/notes.csv").rename(columns={"source": "note_source"}), on="name", how="left")
    assert not df.name.duplicated().any() and df.latitude.notna().all()
    return df
