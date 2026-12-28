"""Loads the CDC WONDER tables and works out payer shares."""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
KNOWN = ["Medicaid", "Private Insurance", "Self Pay", "Other"]
SMALL = "Unidentified Counties"


def _shares(df, keys):
    """Each payer's percent of births with a known payer. Hidden cells (CDC hides counts of 1 to 9) are left out."""
    df = df[df.payer.isin(KNOWN)].copy()
    df["n"] = pd.to_numeric(df.births, errors="coerce")
    wide = df.pivot_table(index=keys, columns="payer", values="n", aggfunc="sum")[KNOWN]
    total = wide.sum(axis=1)
    out = (100 * wide.div(total, axis=0)).round(1)
    out["births_with_known_payer"] = total.astype(int)
    return out


def state():
    return _shares(pd.read_csv(DATA / "state_payer_by_year.csv"), ["year"])


def county_raw():
    return pd.read_csv(DATA / "county_payer_2016_2025.csv", dtype={"fips": str})


def county():
    return _shares(county_raw(), ["county", "fips", "year"]).reset_index()
