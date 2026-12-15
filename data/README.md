# Data

Raw and large data are never committed. The model needs only two small, cleaned
tables, which live in `data/sample/` and **are committed** (about 10 KB) so the
app runs from a clean checkout without an API key:

| File | Contents | Source |
|---|---|---|
| `sample/permits_by_state_year.csv` | New housing units permitted by state, year and building size | Census Building Permits Survey, annual state files |
| `sample/state_housing_profile.csv` | Population, housing units, single-family homes, median home value by state | Census ACS 5-year estimates |

## Re-creating the data

```bash
cp .env.example .env        # add your free Census API key
bash scripts/fetch_data.sh  # downloads from census.gov and rewrites data/sample/
```

The script (`src/housing_sim/acquire.py`) downloads directly from the Census
Bureau, caches raw files in `data/raw/` (git-ignored), checks the file formats,
and writes the two tables. Options: `--bps-start`, `--bps-end`, `--acs-year`.

## Using other data

Any file with the same columns works: point the app at it with
`HOUSING_SIM_DATA_DIR=/path/to/folder bash scripts/run.sh`. This is how a state
could plug in its own permit records (for example, permits including ADUs).

Full provenance, licenses and limitations: [docs/DATA_PROVENANCE.md](../docs/DATA_PROVENANCE.md).
`DATA_SOURCES.md` is the Challenge's curated list of other public datasets.
