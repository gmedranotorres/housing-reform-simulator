"""The model equations, checked against hand calculations.

These tests show the code implements the methodology described in
docs/MODEL_AND_ASSUMPTIONS.md.
"""

import numpy as np
import pytest

from housing_sim import model


def run(state, values, assumptions):
    return model.run_scenarios(state, values, 5, assumptions.fee_per_unit, assumptions.fee_cut_share)


# ---------------------------------------------------------- building blocks --
def test_baseline_is_flat_at_recent_level():
    assert model.baseline_path(10_000, 5).tolist() == [10_000] * 5


def test_baseline_rejects_negative():
    with pytest.raises(ValueError):
        model.baseline_path(-1, 5)


@pytest.mark.parametrize("ramp, expected", [
    (1, [1, 1, 1, 1, 1]),
    (2, [0.5, 1, 1, 1, 1]),
    (4, [0.25, 0.5, 0.75, 1, 1]),
])
def test_linear_ramp(ramp, expected):
    assert model.linear_ramp(5, ramp).tolist() == pytest.approx(expected)


def test_first_year_ramp():
    assert model.first_year_ramp(5, 0.5).tolist() == [0.5, 1, 1, 1, 1]


def test_production_response_basics():
    assert model.production_response(0.0, 2.0) == 0.0
    assert model.production_response(0.1, 0.0) == 0.0
    # Small changes: response ≈ elasticity × saving share
    assert model.production_response(0.01, 1.5) == pytest.approx(0.015, rel=0.02)
    # Exact constant-elasticity value
    assert model.production_response(0.1, 1.0) == pytest.approx(1 / 0.9 - 1)


def test_production_response_is_monotonic():
    savings = [0.0, 0.02, 0.05, 0.1, 0.2]
    out = [model.production_response(s, 1.5) for s in savings]
    assert out == sorted(out)
    assert model.production_response(0.05, 3.0) > model.production_response(0.05, 1.0)


def test_production_response_is_capped():
    assert np.isfinite(model.production_response(5.0, 3.0))


def test_parking_saving_per_unit():
    v = {"parking_min_per_unit": 1.5, "parking_retained_share": 0.7, "parking_cost_per_space": 20_000}
    # 1.5 spaces × 30% not built × $20,000
    assert model.parking_saving_per_unit(v) == pytest.approx(9_000)


def test_fee_saving_per_unit():
    # $50,000 × 50% cut × 60% passthrough
    assert model.fee_saving_per_unit(50_000, 0.5, {"fee_savings_passthrough": 0.6}) == pytest.approx(15_000)


# ---------------------------------------------------------------- scenarios --
def test_adu_hand_calculation(simple_state, central):
    v = central | {"adu_rate_reform": 0.10, "adu_rate_current": 0.02,
                   "adu_net_new_share": 0.85, "adu_ramp_years": 2}
    added = model.adu_added(simple_state, v, 5)
    full = 1_000_000 * 0.0008 * 0.85  # = 680 homes per year
    assert added.tolist() == pytest.approx([full / 2, full, full, full, full])


def test_adu_no_effect_if_reform_rate_not_higher(simple_state, central):
    v = central | {"adu_rate_reform": 0.02, "adu_rate_current": 0.03}
    assert model.adu_added(simple_state, v, 5).sum() == 0


def test_fee_hand_calculation(simple_state, central, assumptions):
    v = central | {"supply_elasticity": 1.0, "fee_savings_passthrough": 1.0,
                   "tdc_multiplier_single_family": 1.25, "tdc_multiplier_multifamily": 1.0,
                   "effect_first_year_share": 1.0}
    res = run(simple_state, v, assumptions)["fees"]
    # Saving $25,000. SF cost $250,000 -> s=0.10; MF cost $200,000 -> s=0.125
    sf = 6_000 * (1 / 0.9 - 1)
    mf = 4_000 * (1 / 0.875 - 1)
    assert res.added_by_year[0] == pytest.approx(sf + mf)
    assert res.total_added == pytest.approx(5 * (sf + mf))


def test_parking_only_affects_buildings_with_two_plus_homes(simple_state, central, assumptions):
    from dataclasses import replace
    all_sf = replace(simple_state, single_family_share=1.0)
    assert run(all_sf, central, assumptions)["parking"].total_added == 0


def test_zero_elasticity_means_no_cost_effect(simple_state, central, assumptions):
    res = run(simple_state, central | {"supply_elasticity": 0.0}, assumptions)
    assert res["parking"].total_added == 0
    assert res["fees"].total_added == 0
    assert res["adu"].total_added > 0  # ADUs do not depend on the elasticity


def test_first_year_is_partial(simple_state, central, assumptions):
    res = run(simple_state, central | {"effect_first_year_share": 0.5}, assumptions)["fees"]
    assert res.added_by_year[0] == pytest.approx(0.5 * res.added_by_year[1])


def test_combined_at_least_sum_of_parts(simple_state, central, assumptions):
    res = run(simple_state, central, assumptions)
    parts = res["adu"].total_added + res["parking"].total_added + res["fees"].total_added
    # Cost savings add before the (convex) supply response, so combined >= sum
    assert res["combined"].total_added >= parts - 1e-6
    assert res["combined"].total_added <= parts * 1.2  # but not wildly more


def test_all_scenarios_increase_supply(simple_state, central, assumptions):
    res = run(simple_state, central, assumptions)
    for name in ("adu", "parking", "fees", "combined"):
        assert res[name].total_added > 0
        assert res[name].pct_change > 0
    assert res["baseline"].total_added == 0
    assert res["baseline"].total_baseline == pytest.approx(50_000)


def test_results_scale_with_state_size(simple_state, central, assumptions):
    from dataclasses import replace
    double = replace(simple_state, sf_detached=2_000_000)
    v2 = central | {"baseline_annual": 20_000}
    a = run(simple_state, central, assumptions)
    b = run(double, v2, assumptions)
    for name in ("adu", "parking", "fees"):
        assert b[name].total_added == pytest.approx(2 * a[name].total_added)
