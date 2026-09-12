"""
scoring.py
----------
Functions for computing the composite Safety Score (0-100) per borough.

Higher score = safer borough.

Note on scope
-------------
City of London is policed by the City of London Police, a separate force, and does
not appear in the MPS borough-level release this project now uses. It is therefore
out of scope rather than scored on partial data.

Anti-social behaviour is not a notifiable offence and is absent from MPS recorded
crime, so its weight is renormalised across the remaining categories.
"""

import pandas as pd
import numpy as np

try:
    from src.config import CRIME_WEIGHTS
except ImportError:
    from config import CRIME_WEIGHTS


# Not present in MPS borough data
OUT_OF_SCOPE = ["City of London"]

# ONS Inner London boroughs (excluding City of London)
INNER_LONDON = {
    "Camden", "Hackney", "Hammersmith and Fulham", "Haringey", "Islington",
    "Kensington and Chelsea", "Lambeth", "Lewisham", "Newham", "Southwark",
    "Tower Hamlets", "Wandsworth", "Westminster",
}

# Safety tier boundaries (lower bound, inclusive)
TIER_BOUNDS = [(85, "Excellent"), (75, "Good"), (65, "Moderate"), (50, "Elevated"), (0, "High Risk")]


def compute_crime_rates(counts: pd.DataFrame, population: dict) -> pd.DataFrame:
    """Convert per-borough offence counts to rates per 10,000 residents."""
    pop = pd.Series(population)
    missing = set(counts.index) - set(pop.index)
    if missing:
        raise KeyError(f"No population figure for: {sorted(missing)}")
    return counts.div(pop.loc[counts.index], axis=0) * 10_000


def compute_safety_score(
    crime_rates: pd.DataFrame,
    weights: dict | None = None,
    exclude: list | None = None,
) -> pd.Series:
    """
    Compute a weighted safety score (0-100) for each borough.

    Algorithm
    ---------
    1. Drop out-of-scope boroughs.
    2. For each weighted crime type present in the data, min-max scale the rate
       across the remaining boroughs: 0 = lowest rate (safest), 1 = highest.
    3. Renormalise the weights of the categories actually present so they sum to
       1.0, multiply, and sum. The result is a danger score bounded on [0, 1].
    4. safety = (1 - danger) * 100.

    Scaling happens per crime type across comparable boroughs, so a borough scores
    100 only if it has the lowest rate in every weighted category and 0 only if it
    has the highest in every one.

    The previous implementation divided the weighted danger score by its own
    maximum. One extreme outlier therefore compressed every other borough towards
    100 - with City of London included, 32 of 33 boroughs scored between 93.1 and
    100 and all were labelled "Excellent".
    """
    if weights is None:
        weights = CRIME_WEIGHTS
    if exclude is None:
        exclude = OUT_OF_SCOPE

    rates = crime_rates.drop(index=[b for b in exclude if b in crime_rates.index])

    active = {t: w for t, w in weights.items() if w > 0 and t in rates.columns}
    if not active:
        return pd.Series(50.0, index=rates.index, name="safety_score")

    total_weight = sum(active.values())
    danger = np.zeros(len(rates))

    for crime_type, weight in active.items():
        col = rates[crime_type].astype(float).values
        lo, hi = col.min(), col.max()
        scaled = np.zeros_like(col) if hi == lo else (col - lo) / (hi - lo)
        danger += scaled * (weight / total_weight)

    safety = (1 - danger) * 100
    return pd.Series(safety, index=rates.index, name="safety_score").round(1)


def assign_tier(score: float) -> str:
    """Map a 0-100 safety score to a descriptive tier."""
    for lower, label in TIER_BOUNDS:
        if score >= lower:
            return label
    return "High Risk"


def compute_family_score(safety: pd.Series, house_prices: dict) -> pd.Series:
    """
    Composite family-suitability score (0-100).

    safety score            50%
    housing affordability   30%   (min-max inverse of average price)
    outer London location   20%   (ONS Inner/Outer classification)

    Note: house prices are indicative figures, not a cited dataset. Treat the
    family score as illustrative rather than authoritative.
    """
    boroughs = list(safety.index)
    prices = np.array([house_prices[b] for b in boroughs], dtype=float)
    lo, hi = prices.min(), prices.max()
    afford = np.zeros_like(prices) if hi == lo else (1 - (prices - lo) / (hi - lo)) * 100
    outer = np.array([0.0 if b in INNER_LONDON else 100.0 for b in boroughs])

    family = safety.values * 0.50 + afford * 0.30 + outer * 0.20
    return pd.Series(family, index=boroughs, name="family_score").round(1)


def build_borough_summary(
    counts: pd.DataFrame,
    population: dict,
    house_prices: dict | None = None,
    weights: dict | None = None,
) -> pd.DataFrame:
    """
    Build the ranked borough summary table.

    Parameters
    ----------
    counts       : DataFrame  boroughs x crime-category offence counts
    population   : dict       {borough: resident population}
    house_prices : dict       {borough: average price in GBP thousands}
    """
    if counts.empty:
        return pd.DataFrame()

    rates = compute_crime_rates(counts, population)
    safety = compute_safety_score(rates, weights)

    summary = pd.DataFrame({"safety_score": safety})
    if house_prices:
        summary["family_score"] = compute_family_score(safety, house_prices)
    summary["tier"] = summary["safety_score"].apply(assign_tier)

    summary = summary.sort_values("safety_score", ascending=False).reset_index()
    summary = summary.rename(columns={"index": "borough", "BOCU": "borough"})
    summary.insert(0, "rank", range(1, len(summary) + 1))
    return summary


TIER_COLOURS = {
    "Excellent": "#2ecc71",
    "Good":      "#27ae60",
    "Moderate":  "#f39c12",
    "Elevated":  "#e67e22",
    "High Risk": "#e74c3c",
}
"""
scoring.py
----------
Functions for computing the composite Safety Score (0–100) per borough.

Higher score = safer borough.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler

try:
    from src.config import CRIME_WEIGHTS, LONDON_BOROUGHS
except ImportError:
    from config import CRIME_WEIGHTS, LONDON_BOROUGHS


# ── Borough-level crime rate table ────────────────────────────────────────────

def compute_crime_rates(df: pd.DataFrame, population: dict | None = None) -> pd.DataFrame:
    """
    Compute crime counts (and optionally rates per 10,000 residents) per borough.

    Parameters
    ----------
    df         : raw crime DataFrame
    population : dict  {borough: population}; if None, uses raw counts

    Returns
    -------
    DataFrame indexed by borough with columns for each crime_type count
    """
    pivot = (
        df.groupby(["borough", "crime_type"])
        .size()
        .reset_index(name="count")
        .pivot(index="borough", columns="crime_type", values="count")
        .fillna(0)
    )

    if population:
        for borough in pivot.index:
            pop = population.get(borough, 1)
            pivot.loc[borough] = pivot.loc[borough] / pop * 10_000

    return pivot


# ── Safety score calculation ──────────────────────────────────────────────────

def compute_safety_score(
    crime_rates: pd.DataFrame,
    weights: dict | None = None,
) -> pd.Series:
    """
    Compute a weighted safety score (0–100) for each borough.

    Algorithm
    ---------
    1. For each crime type that has a non-zero weight, normalise counts to 0–1
       (0 = most crime, 1 = least crime).
    2. Multiply by weight and sum → raw_danger_score (higher = more dangerous).
    3. Invert and scale to 0–100 → safety_score (100 = safest).

    Parameters
    ----------
    crime_rates : DataFrame  (boroughs × crime_type columns)
    weights     : dict       {crime_type: weight}; defaults to CRIME_WEIGHTS

    Returns
    -------
    pd.Series  indexed by borough, values 0–100
    """
    if weights is None:
        weights = CRIME_WEIGHTS

    scaler = MinMaxScaler()
    danger_components = []

    for crime_type, weight in weights.items():
        if weight == 0:
            continue
        if crime_type not in crime_rates.columns:
            continue

        col = crime_rates[crime_type].values.reshape(-1, 1)
        # Scale so that 0 = fewest crimes (safest), 1 = most crimes (most dangerous)
        scaled = scaler.fit_transform(col).flatten()
        danger_components.append(scaled * weight)

    if not danger_components:
        return pd.Series(50.0, index=crime_rates.index, name="safety_score")

    # Sum weighted danger components
    danger_score = np.sum(danger_components, axis=0)

    # Invert: safety = 1 - danger, then scale to 0–100
    max_d = danger_score.max()
    if max_d > 0:
        danger_norm = danger_score / max_d
    else:
        danger_norm = danger_score

    safety = (1 - danger_norm) * 100

    return pd.Series(safety, index=crime_rates.index, name="safety_score").round(1)


# ── Borough summary table ─────────────────────────────────────────────────────

def build_borough_summary(
    df: pd.DataFrame,
    population: dict | None = None,
    weights: dict | None = None,
) -> pd.DataFrame:
    """
    Build a full summary table: crime counts, rates, and safety scores.

    Returns
    -------
    DataFrame with columns:
        borough, total_crimes, violent_crimes, property_crimes,
        drug_crimes, asb_incidents, safety_score, safety_tier
    """
    if df.empty:
        return pd.DataFrame()

    # Totals per borough
    totals = df.groupby("borough").size().rename("total_crimes")

    # Key category aggregations
    violent = (
        df[df["crime_type"].isin(["violence-and-sexual-offences", "robbery"])]
        .groupby("borough")
        .size()
        .rename("violent_crimes")
    )

    property_c = (
        df[df["crime_type"].isin(["burglary", "theft-from-the-person",
                                   "vehicle-crime", "shoplifting", "bicycle-theft"])]
        .groupby("borough")
        .size()
        .rename("property_crimes")
    )

    drugs = (
        df[df["crime_type"] == "drugs"]
        .groupby("borough")
        .size()
        .rename("drug_crimes")
    )

    asb = (
        df[df["crime_type"] == "anti-social-behaviour"]
        .groupby("borough")
        .size()
        .rename("asb_incidents")
    )

    # Safety score
    crime_rates = compute_crime_rates(df, population)
    safety = compute_safety_score(crime_rates, weights)

    summary = (
        pd.concat([totals, violent, property_c, drugs, asb, safety], axis=1)
        .fillna(0)
        .reset_index()
        .rename(columns={"index": "borough"})
    )

    # Add safety tier label
    summary["safety_tier"] = pd.cut(
        summary["safety_score"],
        bins=[0, 40, 60, 75, 90, 100],
        labels=["High Risk", "Elevated", "Moderate", "Good", "Excellent"],
        include_lowest=True,
    )

    # Rank
    summary = summary.sort_values("safety_score", ascending=False).reset_index(drop=True)
    summary.insert(0, "rank", range(1, len(summary) + 1))

    return summary


# ── Tier colour palette for charts ───────────────────────────────────────────
TIER_COLOURS = {
    "Excellent": "#2ecc71",   # green
    "Good":      "#27ae60",   # dark green
    "Moderate":  "#f39c12",   # amber
    "Elevated":  "#e67e22",   # orange
    "High Risk": "#e74c3c",   # red
}
