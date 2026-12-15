"""Download and clean the public data the model needs.

Run:  python -m housing_sim.acquire        (see scripts/fetch_data.sh)

Sources (both U.S. Census Bureau, public domain):

1. Building Permits Survey (BPS), annual state files
   https://www2.census.gov/econ/bps/State/st{YEAR}a.txt
   -> new housing units authorized by building permits, by state, year and
      building size (1 unit, 2 units, 3-4 units, 5+ units).

2. American Community Survey (ACS) 5-year estimates, via the Census API
   https://api.census.gov/data/{YEAR}/acs/acs5
   -> population, housing units, single-family detached homes, median home
      value, by state. Requires a free API key in the CENSUS_API_KEY
      environment variable (put it in a git-ignored .env file).

Outputs (small, committed so the app runs without a key):
   data/sample/permits_by_state_year.csv
   data/sample/state_housing_profile.csv
Raw downloads are cached in data/raw/ (git-ignored).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
from pathlib import Path

import pandas as pd
import requests

from housing_sim.config import REPO_ROOT

BPS_URL = "https://www2.census.gov/econ/bps/State/st{year}a.txt"
ACS_URL = "https://api.census.gov/data/{year}/acs/acs5"

# ACS variables we request. Codes are from the ACS 5-year detailed tables.
ACS_VARIABLES = {
    "B01003_001E": "population",
    "B25001_001E": "housing_units",
    "B25024_002E": "sf_detached",       # 1-unit, detached
    "B25024_003E": "sf_attached",       # 1-unit, attached (townhouses)
    "B25077_001E": "median_home_value", # owner-occupied units, dollars
}

# 50 states + DC. Census FIPS codes, used to validate parsed rows.
STATE_FIPS = {
    "01", "02", "04", "05", "06", "08", "09", "10", "11", "12", "13", "15",
    "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27",
    "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39",
    "40", "41", "42", "44", "45", "46", "47", "48", "49", "50", "51", "53",
    "54", "55", "56",
}

TIMEOUT_SECONDS = 60
SAMPLE_DIR = REPO_ROOT / "data" / "sample"
RAW_DIR = REPO_ROOT / "data" / "raw"


# --------------------------------------------------------------------- BPS --
def _to_number(text: str) -> float | None:
    text = text.strip().replace('"', "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_bps_state_file(text: str, year: int) -> pd.DataFrame:
    """Parse one BPS annual state file into tidy rows.

    The file is comma-separated with two header lines. Each data row is:
    survey date, state FIPS, region, division, state name, then for each of
    1-unit / 2-units / 3-4 units / 5+ units the triple (buildings, units,
    value) — first the *imputed* estimates, then the *reported* ones. We keep
    the imputed estimates, which are the Census Bureau's best estimate of all
    permits including non-responding places.

    The parser locates the state name and then reads the numeric fields after
    it, so it tolerates extra blank columns.
    """
    rows = []
    for record in csv.reader(io.StringIO(text)):
        if len(record) < 6:
            continue
        first = record[0].strip()
        if not (first[:4].isdigit()):
            continue  # header or blank line
        fips = record[1].strip().zfill(2)
        if fips not in STATE_FIPS:
            continue
        # State name = first non-numeric, non-empty field after FIPS/region/division
        name_idx = None
        for i in range(2, len(record)):
            value = record[i].strip()
            if value and _to_number(value) is None:
                name_idx = i
                break
        if name_idx is None:
            continue
        numbers = [n for n in (_to_number(v) for v in record[name_idx + 1:]) if n is not None]
        if len(numbers) < 12:
            raise ValueError(
                f"BPS {year}: expected at least 12 numeric fields for FIPS {fips}, "
                f"found {len(numbers)}"
            )
        # numbers[0:12] = (bldgs, units, value) x (1, 2, 3-4, 5+) — imputed
        rows.append(
            {
                "year": year,
                "state_fips": fips,
                "state_name": record[name_idx].strip(),
                "units_1": int(numbers[1]),
                "units_2": int(numbers[4]),
                "units_3_4": int(numbers[7]),
                "units_5_plus": int(numbers[10]),
            }
        )
    if not rows:
        raise ValueError(f"BPS {year}: no state rows parsed — file format may have changed")
    df = pd.DataFrame(rows)
    df["units_total"] = df[["units_1", "units_2", "units_3_4", "units_5_plus"]].sum(axis=1)
    return df


def fetch_bps(years: list[int], session: requests.Session) -> pd.DataFrame:
    frames = []
    for year in years:
        url = BPS_URL.format(year=year)
        resp = session.get(url, timeout=TIMEOUT_SECONDS)
        if resp.status_code == 404:
            print(f"  BPS {year}: not published yet, skipping")
            continue
        resp.raise_for_status()
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        (RAW_DIR / f"bps_st{year}a.txt").write_text(resp.text, encoding="utf-8")
        frames.append(parse_bps_state_file(resp.text, year))
        print(f"  BPS {year}: ok")
    if not frames:
        raise RuntimeError("No Building Permits Survey years could be downloaded.")
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------------------------------- ACS --
def parse_acs_response(payload: list[list[str]], year: int) -> pd.DataFrame:
    """Turn the Census API's JSON (list of rows, first row = header) into a table."""
    header, *body = payload
    df = pd.DataFrame(body, columns=header)
    df = df.rename(columns={"state": "state_fips", "NAME": "state_name", **ACS_VARIABLES})
    df["state_fips"] = df["state_fips"].str.zfill(2)
    df = df[df["state_fips"].isin(STATE_FIPS)].copy()
    for col in ACS_VARIABLES.values():
        df[col] = pd.to_numeric(df[col], errors="raise")
        # Census uses large negative numbers as "not available" flags.
        if (df[col] < 0).any():
            raise ValueError(f"ACS {year}: missing values in {col}")
    df["acs_year"] = year
    return df[["state_fips", "state_name", *ACS_VARIABLES.values(), "acs_year"]]


def fetch_acs(year: int, api_key: str, session: requests.Session) -> pd.DataFrame:
    params = {
        "get": "NAME," + ",".join(ACS_VARIABLES),
        "for": "state:*",
        "key": api_key,
    }
    resp = session.get(ACS_URL.format(year=year), params=params, timeout=TIMEOUT_SECONDS)
    if resp.status_code != 200 or not resp.text.lstrip().startswith("["):
        # Never echo the URL: it contains the API key.
        raise RuntimeError(
            f"ACS {year} request failed (HTTP {resp.status_code}). Check that "
            "CENSUS_API_KEY is set and valid, and that this ACS year is published."
        )
    payload = json.loads(resp.text)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / f"acs5_{year}_states.json").write_text(json.dumps(payload), encoding="utf-8")
    return parse_acs_response(payload, year)


# --------------------------------------------------------------------- CLI --
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download Census inputs for the simulator.")
    parser.add_argument("--bps-start", type=int, default=2016)
    parser.add_argument("--bps-end", type=int, default=2025)
    parser.add_argument("--acs-year", type=int, default=2024,
                        help="ACS 5-year vintage; falls back one year if not published")
    args = parser.parse_args(argv)

    try:
        from dotenv import load_dotenv
        load_dotenv(REPO_ROOT / ".env")
    except ImportError:  # python-dotenv is optional
        pass
    api_key = os.environ.get("CENSUS_API_KEY", "").strip()
    if not api_key:
        print("ERROR: CENSUS_API_KEY is not set. Get a free key at "
              "https://api.census.gov/data/key_signup.html and put it in .env "
              "(see .env.example).", file=sys.stderr)
        return 1

    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        session.headers["User-Agent"] = "housing-sim (Housing Data & Technology Innovation Challenge)"

        print("Downloading Building Permits Survey…")
        bps = fetch_bps(list(range(args.bps_start, args.bps_end + 1)), session)
        bps.to_csv(SAMPLE_DIR / "permits_by_state_year.csv", index=False)

        print("Downloading American Community Survey…")
        try:
            acs = fetch_acs(args.acs_year, api_key, session)
        except RuntimeError:
            print(f"  ACS {args.acs_year} unavailable, trying {args.acs_year - 1}")
            acs = fetch_acs(args.acs_year - 1, api_key, session)
        acs.to_csv(SAMPLE_DIR / "state_housing_profile.csv", index=False)

    print(f"Done. Wrote {len(bps)} permit rows and {len(acs)} state profiles to {SAMPLE_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
