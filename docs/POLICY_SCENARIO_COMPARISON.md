# Policy Scenario Comparison: Wisconsin

*Team CAPPies Girls (Carly Bouts, Gabriela Medrano Torres, Marcy Castro Livano) · State Housing Reform Simulator · results for 2026–2030*

## The bottom line

If nothing changes, Wisconsin will permit roughly **118,000 new homes over the next five
years** (about 23,600 a year, its 2023–2025 average). Each of the three reforms we modeled adds
homes, but by different amounts and through different channels:

- **Cutting development fees in half** has the largest expected effect (**+8,600 homes, +7%**),
  but it is also the most uncertain.
- **Legalizing ADUs** comes close (**+6,000 homes, +5%**) and is the most predictable, because
  it depends on homeowner choices that have been measured in many cities.
- **Eliminating parking minimums** adds the fewest homes (**+2,600, +2%**) because it only lowers
  costs for buildings with two or more homes.
- **All three together** add about **+17,600 homes (+15%)**, the equivalent of nine extra months
  of homebuilding at today's pace.

## Scenarios Addressed

| | Scenario | What changes |
|---|---|---|
| 0 | **Baseline** | Nothing. Permits continue at the 2023–2025 average; the range covers the lowest and highest year since 2021. |
| 1 | **ADUs** (Challenge scenario 1) | Every lot with a single-family home may add one detached or semi-detached ADU (≥600 sq ft), with no added parking. |
| 4 | **Parking** (Challenge scenario 4) | Minimum parking requirements are eliminated. Builders still provide about 70% of the old requirement because buyers and renters want parking. |
| 5 | **Fees** (Challenge scenario 5) | Development fees fall from $50,000 to $25,000 per home. |

We did not model missing-middle or transit-oriented density because both need parcel-level
zoning and transit data that most states lack. Our goal was a method that works for every state.

## Ranking of Results

| Rank | Scenario | Extra homes, 5 years (best estimate) | Likely range* | vs. baseline | Confidence |
|---|---|---|---|---|---|
| 1 | Cut development fees 50% | **+8,600** | +4,900 to +16,100 | +7.2% | Low–medium |
| 2 | Allow ADUs | **+6,000** | +4,000 to +10,000 | +5.1% | Medium |
| 3 | Remove parking minimums | **+2,600** | +1,500 to +5,200 | +2.2% | Low–medium |
| — | All three together | **+17,600** | +13,200 to +28,600 | +14.9% | Low–medium |

\*Middle 80% of 2,000 simulations in which every assumption varies across its plausible range.

**How firm is the ranking?** Across the 2,000 simulations, fees beat parking in 100% of runs and
ADUs beat parking in 92%. Fees beat ADUs in only **73%** of runs, so the top two are close: a
reasonable person could rank ADUs first.

## What Drives the Differences

**Fees reach every new home.** A $25,000 fee cut, of which we assume 60% ($15,000) improves
project profits (the rest is absorbed by higher land prices), equals 4.5% of the cost of a new
Wisconsin house (~$333,000) and 5.6% of the cost of a new apartment (~$267,000). Builders
respond to the better margins by starting projects that previously did not pencil out. Because
the saving applies to all ~23,600 homes permitted a year, the total is large.

**Parking only matters for apartments and other 2+ unit buildings.** Removing the mandate saves
about $9,000 per home (0.45 fewer spaces × $20,000), 3.4% of an apartment's cost. That is a
similar percentage to the fee cut, but it applies only to the 47% of Wisconsin permits in 2+
unit buildings, and builders keep providing most of the parking anyway.

**ADUs come from a different source: existing lots.** They do not depend on how many homes are
being built today. They depend on how many single-family homes exist (1.84 million in Wisconsin)
and how many owners decide to add a unit. At full pace (after about two years) we expect about
1,300 extra ADUs a year, which is fewer than 1 in 1,000 single-family homes each year. That is
in line with cities outside California that already allow ADUs.

**Why "all three" is more than the sum.** A project that saves on both parking and fees gets a
bigger total cost reduction, and builders respond to the combined saving. ADUs add on top
because they use land the other reforms don't touch.

### A finding that changes by state

Because ADUs depend on the *existing* stock of houses while fees and parking depend on *current*
construction, **the best reform depends on how fast a state is already building**:

- In **slower-building states** with many existing houses (Rhode Island, Illinois, Michigan,
  Alaska), **ADUs are the largest reform**. In Rhode Island, ADUs add +11% against +5% for fees,
  and beat fees in 95% of simulations.
- In **fast-building states** (Florida, North Carolina, Utah, Idaho), **fee cuts win clearly**
  because they multiply a large flow of new construction.
- **Wisconsin is in between**, which is why its top two are close.

Rhode Island is also the state on the Challenge data list with *no* statewide parcel or zoning
data, and the tool still produces this estimate from national Census data.

## Which Assumptions Matter Most

These are the inputs that move the Wisconsin results most (from the app's *What matters most*
tab). Each range below holds every other assumption at its best estimate:

| Scenario | Assumption that matters most | Result if low → if high | Evidence |
|---|---|---|---|
| Fees | How strongly builders respond to better margins (elasticity 0.5 → 3.0) | +2,800 → +17,800 | Neighborhood-level studies find ~0.5; national long-run housing investment ~3.0 |
| Fees | Share of the fee cut that landowners capture (25% → 100% reaches builders) | +3,400 → +14,900 | Impact fees are partly reflected in lower land prices |
| ADUs | ADU uptake after reform (0.05% → 0.20% of homes per year) | +2,500 → +13,000 | 26 ADU permits per 100,000 residents in permissive cities outside California (2025) |
| Parking | Builder response (0.5 → 3.0) | +900 → +5,400 | As for fees |
| Parking | Cost per space ($8,000 surface → $35,000 garage) | +1,000 → +4,800 | National median garage space $33,300 (2026) |

**The ranking can flip.** If builders respond weakly (elasticity near 0.5) or landowners capture
most of a fee cut, ADUs move to first place. If Wisconsin ADU uptake reaches California-like
levels, ADUs win outright. Policymakers who doubt that developers will pass savings into new
building should weigh ADUs more heavily. Those who believe Wisconsin's builders are held back
mainly by costs should weigh fee relief more heavily. Both views can be tested in the app with
two sliders.

**An important caution on fees.** The Challenge fixes fees at $50,000 per home for comparability.
Wisconsin already limits impact fees by state law, and actual fees are often lower. A 50% cut of
a smaller fee saves less, so **the real-world fee result for Wisconsin is probably smaller than
shown**, while the ADU and parking results do not depend on this number.

## What the Tool Cannot Say

- **Where** the homes would be built. ADUs are likely to cluster in the Madison and Milwaukee
  areas, where demand is strongest; the tool reports statewide totals only.
- **Prices, rents or affordability.** We estimate how many homes, not who can afford them.
  ADUs and smaller apartments tend to be cheaper per unit, but the tool does not quantify this.
- **Local compliance.** We assume cities implement the state law in good faith. California's
  early ADU laws were slowed by restrictive local rules; real effects could arrive later.
- **Other barriers that remain.** Lot-size minimums, setbacks, design review, sewer and utility
  costs can still stop projects these reforms make cheaper.
- **The housing cycle.** A recession or a rate spike would move everything; the tool compares
  reforms *under the same conditions* and does not forecast the economy.
- **Precise numbers.** Treat results as orders of magnitude ("thousands, not hundreds or tens of
  thousands") and as a way to compare reforms, not as a forecast for a particular year.

**Appropriate use:** deciding which reforms deserve legislative attention, setting realistic
expectations, and focusing debate on the assumptions that actually drive the answer.
