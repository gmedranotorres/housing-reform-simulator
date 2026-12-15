"""Smoke test: the Streamlit app runs end to end without errors."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"
FIXTURES = Path(__file__).parent / "fixtures"


def test_app_runs_and_shows_results(monkeypatch):
    monkeypatch.setenv("HOUSING_SIM_DATA_DIR", str(FIXTURES))
    at = AppTest.from_file(str(APP), default_timeout=120).run()
    assert not at.exception, at.exception
    assert "Alphastate" in at.title[0].value
    assert len(at.metric) == 5


def test_app_reacts_to_slider(monkeypatch):
    monkeypatch.setenv("HOUSING_SIM_DATA_DIR", str(FIXTURES))
    at = AppTest.from_file(str(APP), default_timeout=120).run()
    before = at.metric[3].value  # fees
    slider = next(s for s in at.slider if s.key.startswith("p_supply_elasticity"))
    slider.set_value(slider.max).run()
    assert not at.exception
    assert at.metric[3].value != before
