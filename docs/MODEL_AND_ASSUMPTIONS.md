# Model & Assumptions Overview

**Project:** State Housing Reform Simulator · **Team CAPPies Girls:** Carly Bouts (Team Leader), Gabriela Medrano Torres, Marcy Castro Livano
**Showcase state:** Wisconsin. The tool runs for all 50 states and DC.
**Code:** `src/housing_sim/` · **All assumptions:** `config/assumptions.yaml` · **App:** `app/streamlit_app.py`

> **In one paragraph.** The tool estimates how many *extra* homes a state would permit over
> five years if it (1) legalized one ADU on every single-family lot, (2) eliminated minimum
> parking requirements, or (3) cut development fees in half, compared with a baseline in which
> nothing changes. It uses only national public data from the U.S. Census Bureau, so it works
> the same way for a state with rich local GIS data and for a state with none. Every assumption
> is written down with a low, central and high value and the evidence behind it. Every result
> is shown as a best estimate *plus a range*, and the tool shows which assumptions drive each
> result.

---

## 1. Purpose and Scope

**Question answered.** *Roughly how many additional homes would each reform add statewide over
five years, how confident can we be, and what drives the difference between reforms?*

**Audience.** State legislators, legislative staff, and housing agencies comparing reform
options before they are enacted, plus the advocates and analysts who brief them.

**Geography.** One state at a time, statewide totals. The model does not allocate homes to
cities, counties or parcels (see §5).

**Time horizon.** Five years, 2026–2030 (year 1 = the first year the reform is in force).

**Outcome.** *New housing units authorized by building permits per year*, as counted by the
Census Bureau's Building Permits Survey (BPS), **plus new ADUs**, which the BPS does not
reliably count.

*Why permits?* Permits are the only production measure that is (a) published annually for
every state by the same agency with the same method, (b) available back to the 1980s, and
(c) the first point at which a policy change shows up. Starts and completions follow permits
closely: most permitted homes begin construction within a few months. Completions are not
published by state. Permits are therefore the most comparable outcome across states and the
most responsive to policy.

**Scenarios in scope** (the Challenge's benchmark scenarios 1, 4 and 5):

| # | Scenario | Definition used |
|---|----------|-----------------|
| 0 | Baseline | Current rules and economic conditions continue; permits stay at their recent level. |
| 1 | ADUs | One detached or semi-detached ADU of at least 600 sq ft allowed by right on every parcel with an existing single-family home; no added parking. |
| 4 | Parking | Minimum off-street parking requirements for new residential development are eliminated. Builders still provide the parking the market demands (see §2). |
| 5 | Fees | Total development fees (planning, environmental review, building, impact) cut by 50%, from an assumed $50,000 to $25,000 per home. |
| — | All three | The three reforms together (cost savings combined; see §4.5). |

**Out of scope.** Missing-middle upzoning and transit-oriented density (scenarios 2 and 3).
Both depend on parcel-level zoning and transit-stop geography that is missing or incomplete in
most states (see the Challenge's Official Data List). We chose to do three scenarios well, for
every state, rather than five scenarios for only the few states with complete parcel data.

---

## 2. Core Assumptions and Their Rationale

All values live in `config/assumptions.yaml`. The app's sliders change the central value; the
low and high values define the uncertainty range (§6).

| Assumption | Low / **Central** / High | Why this value | Source |
|---|---|---|---|
| **Baseline**: homes permitted per year with no policy change | lowest year / **3-year average** / highest year (last 5 years) | Recent conditions are the best simple guide to the next five years without reform; the 5-year min–max captures normal ups and downs (interest rates, cycles). | Census BPS |
| **Builder response** (supply elasticity of new construction to profitability) | 0.5 / **1.5** / 3.0 | A 1% cost saving improves margins like a 1% price increase. Estimates of how much construction responds range from ~0.5 at the neighborhood level to 3.0 for national long-run housing investment. | Baum-Snow & Han (2024); Topel & Rosen (1988) |
| Cost to build a new single-family home | 1.0 / **1.25** / 1.5 × state median home value | New homes sell for more than the typical existing home; development cost is a large share of the new-home price. | ACS; NAHB Cost of Constructing a Home |
| Cost to build one home in a 2+ unit building | 0.8 / **1.0** / 1.2 × state median home value | Apartments are smaller; per-unit costs in mid-cost markets are roughly comparable to the median home value. | Team assumption (uncertain) |
| Share of the cost-saving effect felt in year 1 | 0.25 / **0.5** / 0.75 | Projects already in the pipeline don't change; most response happens within a year. | Topel & Rosen (1988) |
| ADU rate after reform | 0.05% / **0.10%** / 0.20% of single-family homes per year | Permissive U.S. cities outside California issued 26 ADU permits per 100,000 residents in 2025 ≈ 0.11% of single-family homes; including California, 81 ≈ 0.33%. A statewide law also reaches low-demand rural areas, so we cap below California. | Pew Charitable Trusts (Oct 2026) |
| ADU rate today | 0.005% / **0.015%** / 0.03% | Cities with restrictive or no ADU rules issue a fraction of the permissive rate. | Pew (Oct 2026) |
| Years for ADUs to reach full pace | 1 / **2** / 4 | Permits typically jump within a year of reform, then keep growing as lenders and builders adapt (Boise's ADU permits rose ~5× over six years). | Pew (Oct 2026) |
| Share of ADUs that are truly new homes | 0.7 / **0.85** / 1.0 | Some ADU permits legalize existing units or replace other construction. | Team assumption |
| Current parking minimum (2+ unit buildings) | 1.0 / **1.5** / 2.0 spaces per home | Typical suburban and small-city requirements. | Gabbe, Pierce & Clowers (2020) |
| Share of spaces builders still provide without a mandate | 0.6 / **0.7** / 0.8 | After reform, Seattle developers built ~40% fewer spaces than the old minimums required; Buffalo ~20% fewer. | Gabbe et al. (2020); Sightline Institute (2023) |
| Cost per parking space | $8,000 / **$20,000** / $35,000 | Mix of surface lots (under $10k with land in lower-cost markets) and structured garages (national median $33,300 in 2026). | WGI Parking Structure Cost Outlook 2026 |
| Development fees per home | **$50,000** (fixed) | Challenge rule, for comparability across teams. | Challenge Handbook |
| Fee cut | **50%** (fixed) | Challenge rule. | Challenge Handbook |
| Share of fee savings that improve project profits | 0.25 / **0.6** / 1.0 | Fees are partly capitalized into land prices, so a fee cut is partly captured by landowners rather than builders. | Ihlanfeldt & Shaughnessy (2004) |

**Behavioral assumptions stated plainly**

1. *Builders build when projects pencil out.* A reform that lowers cost per home makes some
   marginal projects profitable; the builder-response parameter governs how many.
2. *ADUs are a homeowner decision, not a developer one.* So we model them directly from the
   observed rate at which owners add ADUs where it is legal, not through the cost channel.
3. *Parking minimums mainly bind on buildings with 2+ homes.* Single-family builders typically
   provide garages and driveways voluntarily, so we assume no single-family effect.
4. *Cities comply with state law.* We do not model local resistance or delays in adopting
   implementing ordinances (§5).
5. *Demand is not the constraint in the 5-year window.* Extra homes are assumed to find
   buyers or renters at roughly current prices; we do not model price feedback.

---

## 3. Data Sources and Cleaning Steps

Full details, licenses and access dates are in [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

| Data | What we use | Cleaning |
|---|---|---|
| Census **Building Permits Survey**, annual state files 2016–2025 | Units permitted by building size (1, 2, 3–4, 5+) | Keep the Census *imputed* estimates (which include non-reporting places), not the "reported only" columns; keep 50 states + DC; sum to totals. |
| Census **American Community Survey** 5-year estimates (latest vintage) | Population (B01003), housing units (B25001), single-family detached homes (B25024_002), median home value (B25077) | Keep 50 states + DC; reject Census "not available" codes; no imputation needed at state level. |

`scripts/fetch_data.sh` downloads both from the Census Bureau and writes two small files
(about 10 KB) to `data/sample/`. These are committed so the app runs without an API key; anyone
can regenerate them. Raw downloads are cached in `data/raw/` and never committed.

**Why only national data?** A lack of local data is the main barrier for many states. The
Official Data List shows that most listed states have partial, county-by-county, or
request-only parcel and zoning data (Tennessee requires a request form; Rhode Island has no
statewide parcel or zoning layer). Because our method needs only two national Census products,
it produces comparable estimates for **every** state on the same day. States with richer data
can refine the inputs (for example, replacing the national ADU rate with local permit history).

---

## 4. Methodological Approach

### 4.1 Logic flow

```
Census BPS ──► recent permits ──► BASELINE (homes/yr, held flat 5 yrs)
                                       │
Census ACS ──► single-family homes ──► ADU scenario: owners add ADUs at a new rate
           └─► median home value ──► cost to build one home
                                       │
assumptions.yaml ──► $ saved per home (parking, fees)
                                       │
           saving share = $ saved ÷ cost to build ──► builder response ──► extra homes
                                       │
Monte Carlo (2,000 runs) ──► likely range · Tornado ──► what matters most
```

### 4.2 Baseline

`B_t = B̄` for each year t = 1…5, where B̄ is the average annual permits in the most recent
three years. Range: the lowest and highest single year in the most recent five. Permits are
split into single-family (1-unit) and 2+ unit buildings using the recent three-year mix `σ`.

*Why flat, not a trend?* Permits are cyclical. Extrapolating a recent upswing or downturn
would build a forecast of the business cycle into every scenario. The min–max range is how we
represent that cycle.

### 4.3 ADU scenario

```
extra ADUs in year t = H_sf × (r_reform − r_today) × n × ramp_t
ramp_t = min(1, t / R)
```

`H_sf` = existing single-family detached homes (ACS); `r` = annual ADU rates; `n` = share
truly new; `R` = ramp-up years. Example with central values and 1,000,000 single-family homes:
1,000,000 × (0.10% − 0.015%) × 0.85 ≈ 720 ADUs per year at full pace.

### 4.4 Cost-saving scenarios (parking and fees)

**Step 1: dollars saved per home.**
- Parking (2+ unit buildings only): `S_park = m × (1 − k) × c`, where m = spaces required,
  k = share builders keep, c = cost per space. Central: 1.5 × 0.3 × $20,000 = **$9,000**.
- Fees (all homes): `S_fee = $50,000 × 50% × p`, where p = share that improves profits.
  Central: $25,000 × 0.6 = **$15,000**.

**Step 2: saving as a share of cost.** `s = S ÷ TDC`, with TDC = total development cost per
home (multiplier × state median home value), separately for single-family and 2+ unit homes.

**Step 3: builder response (constant elasticity).**
```
extra homes_t = B_t × [ (1 − s)^(−ε) − 1 ] × a_t
a_1 = first-year share, a_2…a_5 = 1
```
Lowering cost by s raises the margin on each project like a price increase of s; with supply
elasticity ε, production rises by `(1 − s)^(−ε) − 1`, which is ≈ ε × s for small savings.
The constant-elasticity form keeps the response well-behaved for larger savings.
Parking applies to the (1 − σ) share of permits in 2+ unit buildings; fees apply to both
single-family (σ) and 2+ unit permits, each with its own TDC.

### 4.5 All three together

Parking and fee savings are **added before** the builder response is applied (one project
saves both), and ADUs are added on top because they come from a separate channel (existing
lots). Because the response is slightly convex, the combined result is slightly larger than the
sum of the separate cost-saving results; the tests check it stays within 20% of the sum.

### 4.6 Uncertainty and sensitivity

- **Likely range.** 2,000 Monte Carlo runs. In each run every uncertain input, including the
  baseline level, is drawn from a triangular distribution (low, central, high). We report the
  10th–90th percentile of five-year extra homes. This shows the spread of outcomes our stated
  assumptions allow. It is not a statistical confidence interval.
- **What matters most.** A tornado chart moves one input at a time from low to high, holding
  the others at central, and ranks inputs by the swing in the result.

### 4.7 Implementation and verification

| Module | Role |
|---|---|
| `acquire.py` | Downloads and parses Census files (format checks, rejects missing codes) |
| `data.py` | Builds the per-state inputs (baseline rule, single-family share) |
| `model.py` | All equations above, as pure functions |
| `uncertainty.py` | Monte Carlo and tornado |
| `app/streamlit_app.py` | Interface only, no modeling logic |

The test suite (`bash scripts/test.sh`, 40 tests, run in CI on every push) checks each
equation against hand calculations (e.g. the $9,000 parking and $15,000 fee savings, the ADU
ramp), checks economic logic (zero elasticity → no cost effect; more responsive builders → more
homes; parking does not affect single-family-only states; results scale with state size), and
runs the app end to end.

---

## 5. Limitations and Known Edge Cases

- **No geography below the state.** The model cannot say *where* homes would be built. ADU
  demand is concentrated in high-cost metros; a statewide average rate may overstate rural uptake
  and understate metro uptake. Statewide totals are more reliable than any implied local split.
- **Compliance is assumed.** California's experience shows some cities resisted early ADU laws
  with restrictive local rules. Slow compliance would push effects later than modeled.
- **Other local rules may still bind.** Lot size minimums, setbacks, design review and utility
  connection fees can block ADUs or apartments even after these reforms. The parking and fee
  scenarios assume these other constraints do not change.
- **Fee level is stylized.** The Challenge fixes fees at $50,000 per home. Actual Wisconsin
  fees are often lower, and state law already limits impact fees, so the fee scenario likely
  **overstates** Wisconsin's real-world effect. The fixed number makes results comparable
  across teams, not an estimate of current Wisconsin fees.
- **Parking.** Where minimums do not currently bind (builders already exceed them), removing
  them changes nothing; our "share kept" parameter averages over binding and non-binding cases.
  The single-family parking effect is assumed to be zero.
- **Macroeconomic conditions.** A large change in interest rates or construction costs
  would move the baseline outside our range. The model compares reforms *under the same
  conditions*; it is not a forecast of the housing cycle.
- **ADU counting.** The BPS does not reliably record ADUs, so the ADU scenario's homes are added
  to the permit count rather than measured within it.
- **No price feedback or displacement.** We do not model how extra supply changes prices, nor
  who occupies the new homes.
- **Edge cases handled in code.** States with fewer than five years of data use what is
  available. A saving can never exceed 90% of cost. If the ADU rate after reform is set below
  today's rate, the ADU effect is zero (never negative). Negative Census codes are rejected.

---

## 6. Sensitivity Notes

Wisconsin, central values (the app's *What matters most* tab shows this for every state).
Five-year extra homes when one input moves from low to high:

| Scenario (best estimate) | Input | Low → High input | Result |
|---|---|---|---|
| ADUs (+6,000) | ADU rate after reform | 0.05% → 0.20% | +2,500 → +13,000 |
| | Share truly new | 0.7 → 1.0 | +4,900 → +7,000 |
| | Ramp-up years | 1 → 4 | +6,600 → +4,700 |
| Parking (+2,600) | Builder response | 0.5 → 3.0 | +900 → +5,400 |
| | Cost per space | $8k → $35k | +1,000 → +4,800 |
| | Spaces required / share kept | 1.0 → 2.0 / 0.8 → 0.6 | +1,700 → +3,600 |
| Fees (+8,600) | Builder response | 0.5 → 3.0 | +2,800 → +17,800 |
| | Share of saving reaching builders | 0.25 → 1.0 | +3,400 → +14,900 |
| | Development cost multipliers | high → low | +7,800 → +9,800 |
| All | Baseline permit level | 21,072 → 25,569 /yr | moves parking and fees by about ±10%; ADUs not at all |

- **ADUs:** the post-reform ADU rate dominates; builder response and the permit baseline do
  **not** affect ADUs at all.
- **Parking:** builder response and cost per space dominate. A cheap surface-parking state sees
  less than half the central effect; a garage-heavy one about 1.8×.
- **Fees:** builder response and landowner capture each move the result by a factor of 4–6.
  These two are the most important uncertainties in the whole model.
- **Ranking robustness (2,000 joint simulations):** fees > parking in 100% of runs; ADUs >
  parking in 92%; fees > ADUs in 73%. The top two can swap places under plausible assumptions.
- **Across states:** ADUs rank first in 15 of 51 states, typically slower-building states with
  many existing houses (e.g. Rhode Island, Illinois, Michigan); fees rank first in fast-building
  states (e.g. Florida, North Carolina, Utah).

## 7. Intended Users and Appropriate Use Cases

**Good uses**
- Comparing the *relative* size of reforms before choosing which to pursue.
- Showing the order of magnitude (hundreds vs. thousands vs. tens of thousands of homes).
- Surfacing which disputed assumption drives a disagreement, so debate can focus on evidence.
- Quick first estimates for states without parcel or zoning data.

**Not appropriate for**
- Budget, infrastructure or school-capacity planning for specific places.
- Precise forecasts of permits in a given year.
- Estimating effects on prices, rents, affordability or displacement.
- Evaluating a reform's design details (owner-occupancy rules, size caps, phase-ins) beyond
  what the sliders represent.

---

## References

- Baum-Snow, N. & Han, L. (2024). The Microgeography of Housing Supply. *Journal of Political Economy*.
- Gabbe, C.J., Pierce, G. & Clowers, G. (2020). Parking policy: The effects of residential minimum parking requirements in Seattle. *Land Use Policy* 91.
- Ihlanfeldt, K. & Shaughnessy, T. (2004). An empirical investigation of the effects of impact fees on housing and land markets. *Regional Science and Urban Economics* 34(6).
- Pew Charitable Trusts (Oct 21, 2026). *Accessory Dwelling Units Can Meaningfully Boost Housing Supply*.
- Sightline Institute (2023). Parking reform legalized most of the new homes in Buffalo and Seattle.
- Topel, R. & Rosen, S. (1988). Housing Investment in the United States. *Journal of Political Economy* 96(4).
- U.S. Census Bureau. Building Permits Survey; American Community Survey 5-year estimates.
- WGI (2026). Parking Structure Cost Outlook.
