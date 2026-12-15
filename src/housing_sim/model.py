"""The model: a baseline plus three policy scenarios.

All functions here are pure (no file or network access) so they are easy to
test. Parameter values arrive as a plain dict {name: value}; see
config/assumptions.yaml for what each name means and where its value comes
from.

Outcome measured
----------------
New housing units authorized by building permits per year, statewide,
for 5 years, as counted by the Census Building Permits Survey, plus
new ADUs (which the survey does not reliably count).

Core logic
----------
Baseline:  annual permits stay at their recent level (no policy change).

ADU:       added homes per year =
               existing single-family detached homes
             × (ADU rate after reform − ADU rate today)
             × share of ADUs that are truly new homes
             × ramp-up share for that year

Parking and fees (cost-saving reforms):
           saving share  s = saving per home ÷ total development cost per home
           added homes   = baseline homes × [(1 − s)^(−elasticity) − 1]
                           × response share for that year
           i.e. a constant-elasticity supply response: cutting costs by s
           raises the profit margin like a price increase of the same size,
           and builders respond with `elasticity` % more homes per 1%.
           Parking applies to buildings with 2+ homes only; fees apply to all.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from housing_sim.data import StateInputs

SCENARIOS = ("adu", "parking", "fees")
SCENARIO_LABELS = {
    "baseline": "Baseline (no policy change)",
    "adu": "1. Allow ADUs on single-family lots",
    "parking": "2. Remove parking minimums",
    "fees": "3. Cut development fees 50%",
    "combined": "All three together",
}
MAX_SAVING_SHARE = 0.9  # guard: a saving can never exceed 90% of total cost


@dataclass(frozen=True)
class ScenarioResult:
    """Yearly baseline and added homes for one scenario."""

    scenario: str
    baseline_by_year: np.ndarray   # homes per year with no policy change
    added_by_year: np.ndarray      # extra homes per year caused by the policy

    @property
    def total_baseline(self) -> float:
        return float(self.baseline_by_year.sum())

    @property
    def total_added(self) -> float:
        return float(self.added_by_year.sum())

    @property
    def pct_change(self) -> float:
        return 100.0 * self.total_added / self.total_baseline if self.total_baseline else 0.0


# ------------------------------------------------------------ building blocks --
def baseline_path(annual_permits: float, horizon: int) -> np.ndarray:
    """No-policy-change projection: recent annual level held flat."""
    if annual_permits < 0:
        raise ValueError("annual_permits must be non-negative")
    return np.full(horizon, float(annual_permits))


def linear_ramp(horizon: int, ramp_years: float) -> np.ndarray:
    """Share of full effect in each year when uptake grows linearly.

    ramp_years = 2 -> [0.5, 1, 1, 1, 1]; ramp_years = 4 -> [0.25, 0.5, 0.75, 1, 1].
    """
    if ramp_years < 1:
        raise ValueError("ramp_years must be at least 1")
    years = np.arange(1, horizon + 1)
    return np.minimum(1.0, years / ramp_years)


def first_year_ramp(horizon: int, first_year_share: float) -> np.ndarray:
    """Share of full effect each year: partial in year 1, full afterwards."""
    if not 0 <= first_year_share <= 1:
        raise ValueError("first_year_share must be between 0 and 1")
    ramp = np.ones(horizon)
    ramp[0] = first_year_share
    return ramp


def production_response(saving_share: float, elasticity: float) -> float:
    """Proportional increase in homes built when cost falls by `saving_share`.

    Constant-elasticity form: (1 − s)^(−e) − 1. For small s this is ≈ e × s.
    """
    if saving_share < 0:
        raise ValueError("saving_share must be non-negative")
    if elasticity < 0:
        raise ValueError("elasticity must be non-negative")
    s = min(saving_share, MAX_SAVING_SHARE)
    return float((1.0 - s) ** (-elasticity) - 1.0)


def development_costs(inputs: StateInputs, v: dict[str, float]) -> tuple[float, float]:
    """Total development cost per new home: (single-family, 2+ unit buildings)."""
    sf = inputs.median_home_value * v["tdc_multiplier_single_family"]
    mf = inputs.median_home_value * v["tdc_multiplier_multifamily"]
    return sf, mf


def parking_saving_per_unit(v: dict[str, float]) -> float:
    """Dollars saved per new home in 2+ unit buildings when minimums go away."""
    spaces_not_built = v["parking_min_per_unit"] * (1.0 - v["parking_retained_share"])
    return spaces_not_built * v["parking_cost_per_space"]


def fee_saving_per_unit(fee_per_unit: float, fee_cut_share: float, v: dict[str, float]) -> float:
    """Dollars of fee savings per home that actually improve project margins."""
    return fee_per_unit * fee_cut_share * v["fee_savings_passthrough"]


# ------------------------------------------------------------------ scenarios --
def adu_added(inputs: StateInputs, v: dict[str, float], horizon: int) -> np.ndarray:
    """Extra homes per year from legalizing one ADU per single-family lot."""
    extra_rate = max(0.0, v["adu_rate_reform"] - v["adu_rate_current"]) / 100.0
    full_pace = inputs.sf_detached * extra_rate * v["adu_net_new_share"]
    return full_pace * linear_ramp(horizon, v["adu_ramp_years"])


def cost_saving_added(
    baseline_by_year: np.ndarray,
    single_family_share: float,
    saving_sf: float,
    saving_mf: float,
    cost_sf: float,
    cost_mf: float,
    v: dict[str, float],
) -> np.ndarray:
    """Extra homes per year from a reform that lowers development costs."""
    e = v["supply_elasticity"]
    ramp = first_year_ramp(len(baseline_by_year), v["effect_first_year_share"])
    sf_base = baseline_by_year * single_family_share
    mf_base = baseline_by_year * (1.0 - single_family_share)
    sf_extra = sf_base * production_response(saving_sf / cost_sf, e)
    mf_extra = mf_base * production_response(saving_mf / cost_mf, e)
    return (sf_extra + mf_extra) * ramp


def run_scenarios(
    inputs: StateInputs,
    v: dict[str, float],
    horizon: int,
    fee_per_unit: float,
    fee_cut_share: float,
) -> dict[str, ScenarioResult]:
    """Run baseline + all scenarios for one set of parameter values.

    `v` must contain every parameter in assumptions.yaml plus
    `baseline_annual` (annual permits under no policy change).
    """
    base = baseline_path(v["baseline_annual"], horizon)
    cost_sf, cost_mf = development_costs(inputs, v)
    park = parking_saving_per_unit(v)
    fee = fee_saving_per_unit(fee_per_unit, fee_cut_share, v)
    sf_share = inputs.single_family_share

    added = {
        "adu": adu_added(inputs, v, horizon),
        # Parking minimums bind on 2+ unit buildings; single-family builders
        # typically provide garages anyway, so we assume no SF effect.
        "parking": cost_saving_added(base, sf_share, 0.0, park, cost_sf, cost_mf, v),
        "fees": cost_saving_added(base, sf_share, fee, fee, cost_sf, cost_mf, v),
    }
    # Combined: cost savings add up before the supply response (not after),
    # plus ADUs, which are a separate channel (existing lots).
    added["combined"] = added["adu"] + cost_saving_added(
        base, sf_share, fee, park + fee, cost_sf, cost_mf, v
    )

    results = {"baseline": ScenarioResult("baseline", base, np.zeros(horizon))}
    for name, extra in added.items():
        results[name] = ScenarioResult(name, base, extra)
    return results
