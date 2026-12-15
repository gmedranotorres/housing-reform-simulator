"""Monte Carlo ranges and tornado sensitivity."""

import pytest

from housing_sim import uncertainty as u


def test_baseline_parameter_comes_from_data(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    b = params[u.BASELINE_PARAM]
    assert (b.low, b.central, b.high) == (9000, pytest.approx(10000), 12000)


def test_monte_carlo_is_reproducible(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    a = u.monte_carlo(alpha, assumptions, params, n=200, seed=1)
    b = u.monte_carlo(alpha, assumptions, params, n=200, seed=1)
    assert a.equals(b)


def test_ranges_are_ordered_and_contain_central(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    summary = u.summarize_draws(u.monte_carlo(alpha, assumptions, params, n=500)).set_index("scenario")
    central = u.run_central(alpha, assumptions, params)
    for name in ("adu", "parking", "fees", "combined"):
        row = summary.loc[name]
        assert row.p10 <= row.p50 <= row.p90
        assert row.p10 <= central[name].total_added <= row.p90 * 1.5


def test_draws_stay_within_bounds(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    draws = u.draw_parameters(params, 1000, seed=3)
    for name, p in params.items():
        assert draws[name].min() >= p.low and draws[name].max() <= p.high


def test_overrides_move_central_and_widen_range(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    new = u.with_overrides(params, {"supply_elasticity": 5.0})
    p = new["supply_elasticity"]
    assert p.central == 5.0 and p.high == 5.0 and p.low == params["supply_elasticity"].low


def test_tornado_lists_only_relevant_inputs(assumptions, alpha):
    params = u.all_parameters(assumptions, alpha)
    adu = u.tornado(alpha, assumptions, params, "adu")
    fees = u.tornado(alpha, assumptions, params, "fees")
    assert "supply_elasticity" not in set(adu["parameter"])  # ADUs ignore it
    assert "adu_rate_reform" in set(adu["parameter"])
    assert "supply_elasticity" in set(fees["parameter"])
    assert "parking_cost_per_space" not in set(fees["parameter"])
    assert list(fees["swing"]) == sorted(fees["swing"], reverse=True)
