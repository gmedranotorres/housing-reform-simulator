"""Streamlit interface for the state housing reform simulator.

Run:  streamlit run app/streamlit_app.py      (see scripts/run.sh)

The app only *displays* results; all calculations live in src/housing_sim/.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from housing_sim import model  # noqa: E402
from housing_sim import uncertainty as unc  # noqa: E402
from housing_sim.config import load_assumptions  # noqa: E402
from housing_sim.data import available_states, load_tables, summarize_state  # noqa: E402

DATA_DIR = Path(os.environ.get("HOUSING_SIM_DATA_DIR", ROOT / "data" / "sample"))
DEFAULT_STATE = "Wisconsin"
DOCS_URL = "../docs/MODEL_AND_ASSUMPTIONS.md"

# Validated categorical slots (light) — see docs; text never uses series colors.
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#8a8a8a"
SCENARIO_ORDER = ["adu", "parking", "fees", "combined"]
SHORT = {"adu": "ADUs", "parking": "Parking", "fees": "Fees", "combined": "All three"}

st.set_page_config(page_title="Housing Reform Simulator", page_icon="🏠", layout="wide")


# ------------------------------------------------------------------ helpers --
def fmt(n: float) -> str:
    """Round to a sensible precision so results don't look falsely exact."""
    n = float(n)
    if abs(n) >= 100_000:
        return f"{round(n, -3):,.0f}"
    if abs(n) >= 1_000:
        return f"{round(n, -2):,.0f}"
    return f"{round(n, -1):,.0f}"


def money(n: float) -> str:
    return f"${n:,.0f}"


@st.cache_data
def get_tables():
    return load_tables(DATA_DIR)


@st.cache_data
def get_local_data() -> dict:
    with open(ROOT / "config" / "local_data.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@st.cache_data(show_spinner="Running 2,000 simulations…")
def get_ranges(state: str, overrides: tuple) -> pd.DataFrame:
    assumptions = load_assumptions()
    inputs = summarize_state(*get_tables(), state)
    params = unc.with_overrides(unc.all_parameters(assumptions, inputs), dict(overrides))
    return unc.summarize_draws(unc.monte_carlo(inputs, assumptions, params))


def style(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=30, b=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="white"), font=dict(size=14),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.2)", zeroline=False)
    return fig


# ------------------------------------------------------------------- data --
try:
    permits, profile = get_tables()
except FileNotFoundError:
    st.error(
        "No data found. Run `bash scripts/fetch_data.sh` first (needs a free Census "
        "API key — see README)."
    )
    st.stop()

assumptions = load_assumptions()
states = available_states(permits, profile)

# ---------------------------------------------------------------- sidebar --
with st.sidebar:
    st.header("1. Choose a state")
    state = st.selectbox(
        "State", states,
        index=states.index(DEFAULT_STATE) if DEFAULT_STATE in states else 0,
        help="Every state works: the model only needs national Census data.",
    )
    inputs = summarize_state(permits, profile, state)
    base_params = unc.all_parameters(assumptions, inputs)

    st.header("2. Adjust assumptions (optional)")
    st.caption(
        "Each slider starts at our best estimate. Moving it changes the headline "
        "number; the ranges still reflect uncertainty in everything else. "
        "Hover the ⓘ for the evidence behind each value."
    )
    if st.button("Reset all to our best estimates"):
        for key in list(st.session_state):
            if key.startswith("p_"):
                del st.session_state[key]

    groups = {
        "Baseline": [unc.BASELINE_PARAM],
        "ADUs": [n for n, p in assumptions.parameters.items() if p.applies_to == ("adu",)],
        "Parking": [n for n, p in assumptions.parameters.items() if p.applies_to == ("parking",)],
        "Fees": [n for n, p in assumptions.parameters.items() if p.applies_to == ("fees",)],
        "Shared (parking & fees)": [
            n for n, p in assumptions.parameters.items() if set(p.applies_to) == {"parking", "fees"}
        ],
    }
    overrides: dict[str, float] = {}
    for group, names in groups.items():
        with st.expander(group):
            for name in names:
                p = base_params[name]
                step = (p.high - p.low) / 20 if p.high > p.low else 1.0
                value = st.slider(
                    p.label, min_value=float(p.low), max_value=float(p.high),
                    value=float(p.central), step=float(step), key=f"p_{name}_{state}",
                    help=f"{p.plain}\n\nEvidence: {p.source}",
                )
                if abs(value - p.central) > 1e-12:
                    overrides[name] = value

params = unc.with_overrides(base_params, overrides)
central = unc.run_central(inputs, assumptions, params)
ranges = get_ranges(state, tuple(sorted(overrides.items()))).set_index("scenario")
base5 = central["baseline"].total_baseline
years = [assumptions.start_year + i for i in range(assumptions.horizon_years)]

# ------------------------------------------------------------------ header --
st.title(f"{state}: how many more homes would these reforms add?")
st.markdown(
    f"Estimated **new homes permitted over {assumptions.horizon_years} years "
    f"({years[0]}–{years[-1]})**, compared with what {state} would build with no policy "
    "change. Every result is shown as a **best estimate with a range**, because the "
    "future is uncertain. Built only from national Census data, so it works for any state."
)
if overrides:
    st.info(f"You changed {len(overrides)} assumption(s). Use the sidebar button to reset.")

tab_results, tab_why, tab_sens, tab_how, tab_data = st.tabs(
    ["📊 Results", "🔍 Why these numbers", "🎚️ What matters most", "⚙️ How it works", "🗂️ Data & limits"]
)

# ------------------------------------------------------------------ results --
with tab_results:
    cols = st.columns(5)
    cols[0].metric("Baseline: homes in 5 years", fmt(base5),
                   help=f"Average of {inputs.central_years[0]}–{inputs.central_years[-1]} "
                        "permits, held flat for 5 years.")
    for col, name in zip(cols[1:], SCENARIO_ORDER):
        r = central[name]
        rng = ranges.loc[name]
        col.metric(
            f"{SHORT[name]}: extra homes",
            f"+{fmt(r.total_added)}",
            f"+{r.pct_change:.1f}% vs. baseline",
            help=f"Likely range (10th–90th percentile of 2,000 simulations): "
                 f"+{fmt(rng.p10)} to +{fmt(rng.p90)} homes.",
        )

    st.subheader("Extra homes over 5 years, with likely range")
    labels = [model.SCENARIO_LABELS[n] for n in SCENARIO_ORDER]
    mid = [central[n].total_added for n in SCENARIO_ORDER]
    lo = [ranges.loc[n, "p10"] for n in SCENARIO_ORDER]
    hi = [ranges.loc[n, "p90"] for n in SCENARIO_ORDER]
    fig = go.Figure(go.Bar(
        y=labels, x=mid, orientation="h", marker_color=BLUE, width=0.5,
        error_x=dict(type="data", symmetric=False,
                     array=[h - m for h, m in zip(hi, mid)],
                     arrayminus=[m - lo_ for m, lo_ in zip(mid, lo)],
                     color="#555", thickness=1.5, width=6),
        customdata=list(zip(lo, hi)),
        hovertemplate="<b>%{y}</b><br>Best estimate: +%{x:,.0f} homes"
                      "<br>Likely range: +%{customdata[0]:,.0f} to +%{customdata[1]:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Extra homes permitted, 5-year total")
    st.plotly_chart(style(fig, 300), width="stretch")
    st.caption(
        "Bar = best estimate (all assumptions at central values). Line = likely range: "
        "8 in 10 of 2,000 simulations, each drawing every assumption from its plausible range, "
        "fall inside it. Scenarios are modeled separately; 'All three together' is not simply "
        "the sum because cost savings stack before builders respond."
    )

    st.subheader("Year by year")
    pick = st.radio("Scenario", SCENARIO_ORDER, format_func=lambda n: model.SCENARIO_LABELS[n],
                    horizontal=True, index=3)
    r = central[pick]
    fig2 = go.Figure()
    fig2.add_scatter(x=years, y=r.baseline_by_year, name="Baseline", mode="lines+markers",
                     line=dict(color=GRAY, width=2, dash="dash"), marker=dict(size=8),
                     hovertemplate="%{x}: %{y:,.0f} homes<extra>Baseline</extra>")
    fig2.add_scatter(x=years, y=r.baseline_by_year + r.added_by_year, name="With reform",
                     mode="lines+markers", line=dict(color=BLUE, width=2), marker=dict(size=8),
                     hovertemplate="%{x}: %{y:,.0f} homes<extra>With reform</extra>")
    fig2.update_layout(hovermode="x unified", legend=dict(orientation="h", y=1.12))
    fig2.update_yaxes(title="Homes permitted per year", rangemode="tozero")
    fig2.update_xaxes(dtick=1)
    st.plotly_chart(style(fig2), width="stretch")

    table = pd.DataFrame({
        "Scenario": [model.SCENARIO_LABELS[n] for n in SCENARIO_ORDER],
        "Best estimate (extra homes, 5 yrs)": [fmt(central[n].total_added) for n in SCENARIO_ORDER],
        "Likely range": [f"{fmt(ranges.loc[n, 'p10'])} – {fmt(ranges.loc[n, 'p90'])}" for n in SCENARIO_ORDER],
        "% above baseline": [f"{central[n].pct_change:.1f}%" for n in SCENARIO_ORDER],
    })
    with st.expander("Show results as a table"):
        st.dataframe(table, hide_index=True, width="stretch")
        st.download_button("Download table (CSV)", table.to_csv(index=False),
                           file_name=f"{state.lower().replace(' ', '_')}_results.csv")

# ----------------------------------------------------------------- drivers --
v = unc.central_values(params)
cost_sf, cost_mf = model.development_costs(inputs, v)
park_saving = model.parking_saving_per_unit(v)
fee_saving = model.fee_saving_per_unit(assumptions.fee_per_unit, assumptions.fee_cut_share, v)
with tab_why:
    st.markdown(f"""
#### Baseline
{state} permitted on average **{fmt(inputs.baseline_central)} homes a year** in
{inputs.central_years[0]}–{inputs.central_years[-1]}
(lowest recent year {fmt(inputs.baseline_low)}, highest {fmt(inputs.baseline_high)}).
We assume that pace continues: **{fmt(base5)} homes over 5 years**.
{inputs.single_family_share:.0%} of them are single-family houses.

#### 1. ADUs: new homes on existing lots
{state} has **{fmt(inputs.sf_detached)} single-family detached homes**. Today about
{v['adu_rate_current']:.3f}% of them add an ADU each year; after reform we expect
{v['adu_rate_reform']:.2f}%. Of these, {v['adu_net_new_share']:.0%} are truly new homes,
and it takes {v['adu_ramp_years']:.0f} year(s) to reach full pace.
→ **+{fmt(central['adu'].total_added)} homes** in 5 years.
*Main driver: the size of the single-family stock and how many owners choose to build.
It does not depend on the permit baseline.*

#### 2. Parking minimums: cheaper apartments
Builders of 2+ unit buildings now must provide about {v['parking_min_per_unit']:.1f} spaces
per home. Without the rule they still build {v['parking_retained_share']:.0%} of them, so they
skip {v['parking_min_per_unit'] * (1 - v['parking_retained_share']):.2f} spaces per home × {money(v['parking_cost_per_space'])}
= **{money(park_saving)} saved per home**, which is **{park_saving / cost_mf:.1%}** of the
{money(cost_mf)} it costs to build one.
With a builder response of {v['supply_elasticity']:.1f}, that becomes
**+{fmt(central['parking'].total_added)} homes** ({central['parking'].pct_change:.1f}%).
*Main drivers: how much parking costs and how much builders would skip.
Single-family homes are assumed unaffected.*

#### 3. Development fees cut in half
Fees of {money(assumptions.fee_per_unit)} per home are cut by
{assumptions.fee_cut_share:.0%} = {money(assumptions.fee_per_unit * assumptions.fee_cut_share)}.
We assume {v['fee_savings_passthrough']:.0%} of that improves project profits (the rest is
absorbed by higher land prices) = **{money(fee_saving)} per home**: {fee_saving / cost_sf:.1%} of the
cost of a new house ({money(cost_sf)}) and {fee_saving / cost_mf:.1%} of an apartment ({money(cost_mf)}).
→ **+{fmt(central['fees'].total_added)} homes** ({central['fees'].pct_change:.1f}%).
*Main drivers: builder response and how much of the saving landowners capture.
Applies to every type of home, so it reaches more projects than the parking reform does.*
""")

# -------------------------------------------------------------- sensitivity --
with tab_sens:
    st.markdown(
        "Each bar shows how much the 5-year result moves when **one** assumption goes from "
        "its low to its high value, with everything else at the best estimate. "
        "**Longest bars = the assumptions that matter most**, and the ones worth debating."
    )
    which = st.selectbox("Scenario", SCENARIO_ORDER, format_func=lambda n: model.SCENARIO_LABELS[n])
    tor = unc.tornado(inputs, assumptions, params, which).head(8)
    if tor.empty:
        st.write("No uncertain inputs affect this scenario.")
    else:
        centre = tor["central_result"].iloc[0]
        fig3 = go.Figure()
        fig3.add_bar(y=tor["label"], x=tor["result_at_low"] - centre, base=centre, orientation="h",
                     name="Assumption at its LOW value", marker_color=BLUE,
                     customdata=tor["low_value"],
                     hovertemplate="Input = %{customdata:,.3g}<br>Result: %{x:+,.0f} vs. best estimate<extra></extra>")
        fig3.add_bar(y=tor["label"], x=tor["result_at_high"] - centre, base=centre, orientation="h",
                     name="Assumption at its HIGH value", marker_color=ORANGE,
                     customdata=tor["high_value"],
                     hovertemplate="Input = %{customdata:,.3g}<br>Result: %{x:+,.0f} vs. best estimate<extra></extra>")
        fig3.add_vline(x=centre, line_color="#555", line_width=1)
        fig3.update_layout(barmode="overlay", legend=dict(orientation="h", y=1.15), bargap=0.35)
        fig3.update_yaxes(autorange="reversed")
        fig3.update_xaxes(title=f"Extra homes over 5 years (best estimate = {fmt(centre)})")
        st.plotly_chart(style(fig3, 120 + 45 * len(tor)), width="stretch")
        st.dataframe(
            tor[["label", "low_value", "high_value", "result_at_low", "result_at_high"]]
            .rename(columns={"label": "Assumption", "low_value": "Low input", "high_value": "High input",
                             "result_at_low": "Result (low)", "result_at_high": "Result (high)"})
            .assign(**{"Result (low)": lambda d: d["Result (low)"].map(fmt),
                       "Result (high)": lambda d: d["Result (high)"].map(fmt)}),
            hide_index=True, width="stretch",
        )

# ---------------------------------------------------------------- method --
with tab_how:
    st.markdown("""
**What we measure.** New homes authorized by building permits each year, statewide
(U.S. Census Building Permits Survey), plus new ADUs. Permits are counted when
building is approved, the earliest and most complete official count; most permitted
homes start construction within months.

**Baseline.** Recent average permits, held flat for 5 years. No policy change.

**ADUs** (new homes on existing single-family lots):
`extra homes/year = single-family homes × (ADU rate after − ADU rate today) × share truly new × ramp-up`

**Parking and fees** (reforms that make building cheaper):
1. `saving share = dollars saved per home ÷ total cost to build one home`
2. `extra homes = baseline homes × [ (1 − saving share)^(−builder response) − 1 ]`

Cutting costs by 5% helps a project's bottom line like a 5% higher sale price.
The *builder response* (supply elasticity) says how many more homes get built per 1%
gain; for small changes, extra homes ≈ builder response × saving share × baseline.
Parking applies only to buildings with 2+ homes; fees apply to all homes.
Year 1 gets a partial effect because projects already in the pipeline do not change.

**Uncertainty.** We run the model 2,000 times, each time drawing every assumption
from its plausible range (triangular distribution: low, best estimate, high), and report
the middle 80% of outcomes as the *likely range*.

**Code & full documentation:** see the project README and `docs/MODEL_AND_ASSUMPTIONS.md`.
All assumptions live in one file, `config/assumptions.yaml`.
""")
    rows = [{"Assumption": p.label, "Low": p.low, "Best estimate": p.central, "High": p.high,
             "Unit": p.unit, "Evidence": p.source} for p in base_params.values()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ------------------------------------------------------------------- data --
with tab_data:
    st.subheader(f"Data used for {state}")
    st.dataframe(pd.DataFrame([
        {"Input": "Homes permitted per year (recent average)", "Value": fmt(inputs.baseline_central),
         "Source": f"Census Building Permits Survey, {inputs.central_years[0]}–{inputs.central_years[-1]}"},
        {"Input": "Range of annual permits", "Value": f"{fmt(inputs.baseline_low)} – {fmt(inputs.baseline_high)}",
         "Source": f"Census BPS, {inputs.permit_years_used[0]}–{inputs.permit_years_used[-1]}"},
        {"Input": "Share single-family", "Value": f"{inputs.single_family_share:.0%}", "Source": "Census BPS"},
        {"Input": "Single-family detached homes", "Value": f"{inputs.sf_detached:,.0f}",
         "Source": f"ACS 5-year {inputs.acs_year}, table B25024"},
        {"Input": "Median home value", "Value": money(inputs.median_home_value),
         "Source": f"ACS 5-year {inputs.acs_year}, table B25077"},
        {"Input": "Population", "Value": f"{inputs.population:,.0f}",
         "Source": f"ACS 5-year {inputs.acs_year}, table B01003"},
    ]), hide_index=True, width="stretch")
    history = permits[permits["state_name"] == state][["year", "units_1", "units_2", "units_3_4", "units_5_plus", "units_total"]]
    with st.expander("Permit history"):
        st.dataframe(history.rename(columns={
            "year": "Year", "units_1": "1 unit", "units_2": "2 units", "units_3_4": "3–4 units",
            "units_5_plus": "5+ units", "units_total": "Total"}), hide_index=True, width="stretch")

    st.subheader("Works without local data")
    local = get_local_data().get(state)
    if local:
        st.markdown(
            f"Local GIS data for {state} on the Challenge data list: parcels **{local['parcels']}**, "
            f"zoning **{local['zoning']}**, land use **{local['land_use']}** ({local['portal']}). "
            "**This tool does not need any of it**: it gives the same kind of estimate for a state "
            "with no parcel or zoning data as for one with complete data."
        )
    else:
        st.markdown(f"{state} is not on the Challenge data list. The tool still works: it uses only national Census data.")

    st.subheader("What this tool cannot tell you")
    st.markdown("""
- **Where** new homes would go within the state, or effects on any single city or parcel.
- Effects on **prices, rents or who can afford** the new homes.
- How the reforms interact with **local rules that stay in place** (lot sizes, setbacks,
  design review), which can block projects even after the reform.
- What happens if **interest rates or construction costs** change sharply: the baseline
  assumes recent conditions continue.
- **Compliance**: we assume cities follow the state law. Experience in California shows some
  cities resist ADU laws at first.
- Exact numbers: results are **order-of-magnitude estimates** for comparing reforms, not forecasts.
""")
