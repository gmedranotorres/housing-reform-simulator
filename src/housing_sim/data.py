"""Load the cleaned Census inputs and summarize them for one state."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from housing_sim.config import REPO_ROOT

SAMPLE_DIR = REPO_ROOT / "data" / "sample"
PERMITS_FILE = "permits_by_state_year.csv"
PROFILE_FILE = "state_housing_profile.csv"


@dataclass(frozen=True)
class StateInputs:
    """Everything the model needs to know about one state."""

    state_name: str
    state_fips: str
    # Baseline annual permits (all building sizes): low / central / high
    baseline_low: float
    baseline_central: float
    baseline_high: float
    # Share of recent permits in single-family (1-unit) buildings
    single_family_share: float
    # ACS
    population: float
    sf_detached: float          # existing single-family detached homes
    median_home_value: float
    # Bookkeeping for transparency
    permit_years_used: tuple[int, ...]
    central_years: tuple[int, ...]
    acs_year: int


def load_tables(data_dir: Path | str = SAMPLE_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the two cleaned CSVs produced by housing_sim.acquire."""
    data_dir = Path(data_dir)
    permits = pd.read_csv(data_dir / PERMITS_FILE, dtype={"state_fips": str})
    profile = pd.read_csv(data_dir / PROFILE_FILE, dtype={"state_fips": str})
    permits["state_fips"] = permits["state_fips"].str.zfill(2)
    profile["state_fips"] = profile["state_fips"].str.zfill(2)
    return permits, profile


def summarize_state(
    permits: pd.DataFrame,
    profile: pd.DataFrame,
    state_name: str,
    range_years: int = 5,
    central_years: int = 3,
) -> StateInputs:
    """Build the baseline inputs for one state.

    Baseline rule (simple on purpose, so it is easy to explain):
      * central = average annual permits over the most recent `central_years`
      * low / high = lowest / highest single year in the most recent
        `range_years` — the range of what "no policy change" has looked like.
    """
    p = permits[permits["state_name"] == state_name].sort_values("year")
    if p.empty:
        raise KeyError(f"No permit data for state '{state_name}'")
    a = profile[profile["state_name"] == state_name]
    if a.empty:
        raise KeyError(f"No ACS profile for state '{state_name}'")
    a = a.iloc[0]

    window = p.tail(range_years)
    recent = p.tail(central_years)
    sf_share = recent["units_1"].sum() / recent["units_total"].sum()

    return StateInputs(
        state_name=state_name,
        state_fips=str(a["state_fips"]),
        baseline_low=float(window["units_total"].min()),
        baseline_central=float(recent["units_total"].mean()),
        baseline_high=float(window["units_total"].max()),
        single_family_share=float(sf_share),
        population=float(a["population"]),
        sf_detached=float(a["sf_detached"]),
        median_home_value=float(a["median_home_value"]),
        permit_years_used=tuple(int(y) for y in window["year"]),
        central_years=tuple(int(y) for y in recent["year"]),
        acs_year=int(a["acs_year"]),
    )


def available_states(permits: pd.DataFrame, profile: pd.DataFrame) -> list[str]:
    """States present in both tables, alphabetically."""
    return sorted(set(permits["state_name"]) & set(profile["state_name"]))
