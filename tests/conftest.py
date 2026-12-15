"""Shared test fixtures. All tests use small synthetic data in tests/fixtures/
so they run offline, without a Census API key."""

from pathlib import Path

import pytest

from housing_sim.config import load_assumptions
from housing_sim.data import StateInputs, load_tables, summarize_state

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def assumptions():
    return load_assumptions()


@pytest.fixture
def tables():
    return load_tables(FIXTURES)


@pytest.fixture
def alpha(tables) -> StateInputs:
    permits, profile = tables
    return summarize_state(permits, profile, "Alphastate")


@pytest.fixture
def simple_state() -> StateInputs:
    """Round numbers so expected results can be computed by hand."""
    return StateInputs(
        state_name="Simple", state_fips="01",
        baseline_low=8000, baseline_central=10000, baseline_high=12000,
        single_family_share=0.6,
        population=4_000_000, sf_detached=1_000_000, median_home_value=200_000,
        permit_years_used=(2020, 2021, 2022, 2023, 2024),
        central_years=(2022, 2023, 2024), acs_year=2024,
    )


@pytest.fixture
def central(assumptions, simple_state):
    return assumptions.central_values() | {"baseline_annual": simple_state.baseline_central}
