"""Uncertainty ranges (Monte Carlo) and sensitivity (tornado chart).

Monte Carlo: each uncertain input is drawn from a triangular distribution
(low, central, high). We run the model thousands of times and report the
10th, 50th and 90th percentiles. Read the 10–90 range as "under the
assumptions we consider plausible, 8 in 10 outcomes fall in here" — it is
not a statistical confidence interval.

Tornado: move one input from its low to its high value while holding the
others at their central values, and record the change in the result. The
widest bars are the assumptions that matter most.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from housing_sim.config import Assumptions, Parameter
from housing_sim.data import StateInputs
from housing_sim.model import SCENARIO_LABELS, run_scenarios

BASELINE_PARAM = "baseline_annual"


def all_parameters(assumptions: Assumptions, inputs: StateInputs) -> dict[str, Parameter]:
    """Assumption parameters plus the data-derived baseline level."""
    params = dict(assumptions.parameters)
    params[BASELINE_PARAM] = Parameter(
        name=BASELINE_PARAM,
        label="Baseline: homes permitted per year with no policy change",
        plain=(
            "Recent average of annual permits; the range is the lowest and "
            "highest year in the last five."
        ),
        low=inputs.baseline_low,
        central=inputs.baseline_central,
        high=inputs.baseline_high,
        unit="homes per year",
        applies_to=("baseline", "adu", "parking", "fees"),
        source=(
            "U.S. Census Bureau Building Permits Survey, years "
            f"{inputs.permit_years_used[0]}–{inputs.permit_years_used[-1]}"
        ),
    )
    return params


def with_overrides(params: dict[str, Parameter], overrides: dict[str, float] | None) -> dict[str, Parameter]:
    """Apply user-chosen central values, widening the range if needed."""
    if not overrides:
        return params
    out = dict(params)
    for name, value in overrides.items():
        p = out[name]
        out[name] = replace(p, central=value, low=min(p.low, value), high=max(p.high, value))
    return out


def central_values(params: dict[str, Parameter]) -> dict[str, float]:
    return {name: p.central for name, p in params.items()}


def run_central(inputs: StateInputs, assumptions: Assumptions, params: dict[str, Parameter]):
    return run_scenarios(
        inputs, central_values(params), assumptions.horizon_years,
        assumptions.fee_per_unit, assumptions.fee_cut_share,
    )


def draw_parameters(params: dict[str, Parameter], n: int, seed: int) -> pd.DataFrame:
    """n draws of every parameter from triangular(low, central, high)."""
    rng = np.random.default_rng(seed)
    draws = {}
    for name, p in params.items():
        if p.high == p.low:
            draws[name] = np.full(n, p.central)
        else:
            draws[name] = rng.triangular(p.low, p.central, p.high, size=n)
    return pd.DataFrame(draws)


def monte_carlo(
    inputs: StateInputs,
    assumptions: Assumptions,
    params: dict[str, Parameter],
    n: int | None = None,
    seed: int | None = None,
) -> pd.DataFrame:
    """Return one row per draw with 5-year added homes for each scenario."""
    n = n or assumptions.monte_carlo_draws
    seed = assumptions.random_seed if seed is None else seed
    draws = draw_parameters(params, n, seed)
    records = []
    for row in draws.to_dict(orient="records"):
        res = run_scenarios(
            inputs, row, assumptions.horizon_years,
            assumptions.fee_per_unit, assumptions.fee_cut_share,
        )
        records.append({name: r.total_added for name, r in res.items() if name != "baseline"}
                       | {"baseline": res["baseline"].total_baseline})
    return pd.DataFrame(records)


def summarize_draws(draws: pd.DataFrame) -> pd.DataFrame:
    """10th / 50th / 90th percentile of 5-year added homes per scenario."""
    rows = []
    for name in draws.columns:
        q = draws[name].quantile([0.1, 0.5, 0.9])
        rows.append({"scenario": name, "p10": q[0.1], "p50": q[0.5], "p90": q[0.9]})
    return pd.DataFrame(rows)


def tornado(
    inputs: StateInputs,
    assumptions: Assumptions,
    params: dict[str, Parameter],
    scenario: str,
) -> pd.DataFrame:
    """One-at-a-time sensitivity of a scenario's 5-year added homes."""
    base_values = central_values(params)

    def total(values: dict[str, float]) -> float:
        res = run_scenarios(
            inputs, values, assumptions.horizon_years,
            assumptions.fee_per_unit, assumptions.fee_cut_share,
        )
        return res[scenario].total_added

    central_total = total(base_values)
    rows = []
    for name, p in params.items():
        lo = total(base_values | {name: p.low})
        hi = total(base_values | {name: p.high})
        if abs(hi - lo) < 1e-9:
            continue  # parameter does not affect this scenario
        rows.append({
            "parameter": name,
            "label": p.label,
            "low_value": p.low,
            "high_value": p.high,
            "result_at_low": lo,
            "result_at_high": hi,
            "swing": abs(hi - lo),
            "central_result": central_total,
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    return out.sort_values("swing", ascending=False).reset_index(drop=True)


__all__ = [
    "all_parameters", "with_overrides", "central_values", "run_central",
    "draw_parameters", "monte_carlo", "summarize_draws", "tornado",
    "SCENARIO_LABELS",
]
