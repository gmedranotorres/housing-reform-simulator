"""Assumptions file and data loading."""

import json

import pytest

from housing_sim.acquire import parse_acs_response, parse_bps_state_file
from housing_sim.config import Parameter
from housing_sim.data import available_states
from tests.conftest import FIXTURES

VALID_SCENARIOS = {"adu", "parking", "fees"}


def test_challenge_rules_are_respected(assumptions):
    assert assumptions.horizon_years == 5
    assert assumptions.fee_per_unit == 50_000
    assert assumptions.fee_cut_share == 0.5


def test_every_parameter_is_documented_and_ordered(assumptions):
    assert assumptions.parameters, "no parameters loaded"
    for p in assumptions.parameters.values():
        assert p.low <= p.central <= p.high
        assert p.plain and p.source and p.label
        assert set(p.applies_to) <= VALID_SCENARIOS


def test_parameter_rejects_bad_range():
    with pytest.raises(ValueError):
        Parameter("x", "x", "x", low=2, central=1, high=3, unit="", applies_to=(), source="")


def test_parse_bps_keeps_states_and_imputed_units():
    df = parse_bps_state_file((FIXTURES / "bps_sample.txt").read_text(), 2024)
    assert set(df["state_fips"]) == {"01", "55"}  # FIPS 99 is not a state
    wi = df[df["state_name"] == "Wisconsin"].iloc[0]
    # Imputed (first) block, not the reported (second) block
    assert (wi["units_1"], wi["units_2"], wi["units_3_4"], wi["units_5_plus"]) == (200, 40, 14, 900)
    assert wi["units_total"] == 1154


def test_parse_bps_rejects_empty_file():
    with pytest.raises(ValueError):
        parse_bps_state_file("header only\n", 2024)


def test_parse_acs_response():
    payload = [
        ["NAME", "B01003_001E", "B25001_001E", "B25024_002E", "B25024_003E", "B25077_001E", "state"],
        ["Wisconsin", "5900000", "2700000", "1800000", "120000", "250000", "55"],
        ["Puerto Rico", "3200000", "1500000", "900000", "50000", "120000", "72"],
    ]
    df = parse_acs_response(json.loads(json.dumps(payload)), 2024)
    assert list(df["state_name"]) == ["Wisconsin"]  # Puerto Rico filtered out
    assert df.iloc[0]["sf_detached"] == 1_800_000


def test_parse_acs_rejects_missing_flags():
    payload = [
        ["NAME", "B01003_001E", "B25001_001E", "B25024_002E", "B25024_003E", "B25077_001E", "state"],
        ["Wisconsin", "5900000", "2700000", "1800000", "120000", "-666666666", "55"],
    ]
    with pytest.raises(ValueError):
        parse_acs_response(payload, 2024)


def test_summarize_state_baseline_rule(alpha):
    # Last 5 years (2020-24): 11000, 12000, 9000, 10000, 11000
    assert alpha.baseline_low == 9000
    assert alpha.baseline_high == 12000
    # Last 3 years (2022-24) average
    assert alpha.baseline_central == pytest.approx(10000)
    assert alpha.single_family_share == pytest.approx(18800 / 30000)
    assert alpha.central_years == (2022, 2023, 2024)


def test_state_with_short_history_still_works(tables):
    from housing_sim.data import summarize_state
    permits, profile = tables
    beta = summarize_state(permits, profile, "Betastate")
    assert beta.baseline_low == 1000 and beta.baseline_high == 1200


def test_unknown_state_raises(tables):
    from housing_sim.data import summarize_state
    with pytest.raises(KeyError):
        summarize_state(*tables, "Atlantis")


def test_available_states(tables):
    assert available_states(*tables) == ["Alphastate", "Betastate"]


def test_parse_bps_real_census_layout():
    """Header and a Wisconsin row copied from the real 2024 Census file
    (no blank column after the state name)."""
    df = parse_bps_state_file((FIXTURES / "bps_real_format.txt").read_text(), 2024)
    assert list(df["state_name"]) == ["Alabama", "Wisconsin"]
    wi = df.set_index("state_name").loc["Wisconsin"]
    assert (wi["units_1"], wi["units_2"], wi["units_3_4"], wi["units_5_plus"]) == (12879, 1554, 67, 9326)
