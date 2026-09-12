"""
collect_mps_data.py
-------------------
Download and aggregate MPS Recorded Crime: Geographic Breakdown (borough level).

Why this replaces the data.police.uk collection
-----------------------------------------------
collect_data.py calls the data.police.uk crimes-street/all-crime endpoint with a
single lat/lng per borough. That endpoint returns crimes within a ONE-MILE RADIUS
OF A POINT, not within borough boundaries, so each borough was sampled at roughly
5 to 100 percent of its true area while its counts were divided by its FULL
resident population. Borough comparisons built on that sample are not valid.

This script uses the Metropolitan Police Service borough-level release instead:
complete monthly counts per borough per crime type, on real boundaries, with no
sampling and no API rate limits.

Source
------
MPS Recorded Crime: Geographic Breakdown
https://data.london.gov.uk/dataset/mps-recorded-crime-geographic-breakdown-exy3m
Open Government Licence v2.

Scope notes
-----------
City of London is policed by the City of London Police, a separate force, and does
not appear in MPS data. It is out of scope rather than scored on partial data.

Anti-social behaviour is not a notifiable offence and is not present in MPS
recorded crime. Its weight is renormalised across the remaining categories in
scoring.compute_safety_score.
"""

from __future__ import annotations

import io
import urllib.request
from pathlib import Path

import pandas as pd

try:
    from src.config import DATA_RAW, DATA_PROCESSED
except ImportError:
    from config import DATA_RAW, DATA_PROCESSED


MPS_BOROUGH_URL = (
    "https://data.london.gov.uk/download/exy3m/pf6/"
    "MPS%20Borough%20Level%20Crime%20(most%20recent%2024%20months).csv"
)

# MPS Group / SubGroup -> project crime category.
# A (group, None) entry matches the whole group.
CATEGORY_MAP = {
    ("VIOLENCE AGAINST THE PERSON", None): "violence",
    ("SEXUAL OFFENCES", None): "violence",
    ("ROBBERY", None): "robbery",
    ("BURGLARY", None): "burglary",
    ("ARSON AND CRIMINAL DAMAGE", None): "criminal_damage",
    ("DRUG OFFENCES", None): "drugs",
    ("VEHICLE OFFENCES", None): "vehicle",
    ("THEFT", "THEFT FROM THE PERSON"): "theft_person",
    ("THEFT", "SHOPLIFTING"): "shoplifting",
}

# Entries in the BOCU column that are not London boroughs
NON_BOROUGH = {"Aviation Policing", "Unknown"}


def _map_category(group: str, subgroup: str) -> str | None:
    if (group, subgroup) in CATEGORY_MAP:
        return CATEGORY_MAP[(group, subgroup)]
    return CATEGORY_MAP.get((group, None))


def download_mps_borough_crime(url: str = MPS_BOROUGH_URL) -> pd.DataFrame:
    """Download the MPS borough-level crime CSV into a DataFrame."""
    with urllib.request.urlopen(url) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    return pd.read_csv(io.StringIO(raw))


def aggregate_by_borough(df: pd.DataFrame, year: int = 2025) -> pd.DataFrame:
    """
    Aggregate the monthly columns for one calendar year into per-borough,
    per-category offence totals.

    Returns a DataFrame indexed by borough with one column per crime category.
    """
    month_cols = [c for c in df.columns if str(c).startswith(str(year)) and len(str(c)) == 6]
    if not month_cols:
        raise ValueError(f"No month columns for {year}. Found: {list(df.columns)[:8]}")

    df = df[~df["BOCU"].isin(NON_BOROUGH)].copy()
    df["category"] = [_map_category(g, s) for g, s in zip(df["Group"], df["SubGroup"])]
    df = df[df["category"].notna()]
    df["total"] = df[month_cols].sum(axis=1)

    out = (
        df.pivot_table(index="BOCU", columns="category", values="total", aggfunc="sum")
        .fillna(0)
        .astype(int)
    )
    out.index.name = "borough"
    return out


def main(year: int = 2025) -> None:
    Path(DATA_RAW).mkdir(parents=True, exist_ok=True)
    Path(DATA_PROCESSED).mkdir(parents=True, exist_ok=True)

    print("Downloading MPS borough-level crime data ...")
    df = download_mps_borough_crime()
    raw_path = Path(DATA_RAW) / "mps_borough_level_crime.csv"
    df.to_csv(raw_path, index=False)
    print(f"  saved {raw_path} ({len(df):,} rows)")

    counts = aggregate_by_borough(df, year=year)
    out_path = Path(DATA_PROCESSED) / f"mps_borough_counts_{year}.csv"
    counts.to_csv(out_path)
    print(f"  {len(counts)} boroughs, {counts.values.sum():,} weighted offences in {year}")
    print(f"  saved {out_path}")


if __name__ == "__main__":
    main()
