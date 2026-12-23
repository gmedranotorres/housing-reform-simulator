# Dependencies and External Services

## External APIs and Hosted Services

| Service | Used for | Free? | Notes |
|---|---|---|---|
| U.S. Census Bureau Data API | Downloading ACS estimates (`scripts/fetch_data.sh` only) | Yes, free key | Not needed to *run* the app: cleaned data is committed. |
| Census file server (www2.census.gov) | Downloading Building Permits Survey files | Yes, no key | Same as above. |
| Streamlit Community Cloud | Optional public hosting of the app | Yes (free tier) | The app runs identically on any computer with `bash scripts/run.sh`; hosting is a convenience, not a dependency. |

## Dependency Licenses

All runtime and development dependencies are permissively licensed and compatible with
closed-source downstream use. The GitHub-generated SBOM (Insights → Dependency graph → Export
SBOM) is the full source of truth, including transitive dependencies.

| Dependency | License | Runtime or dev-only | Notes |
| ---------- | ------- | ------------------- | ----- |
| streamlit 1.68.0 | Apache-2.0 | runtime | ok |
| pandas 3.1.2 | BSD-3-Clause | runtime | ok |
| numpy 2.5.5 | BSD-3-Clause | runtime | ok |
| plotly 7.2.0 | MIT | runtime | ok |
| PyYAML 6.0.5 | MIT | runtime | ok |
| requests 2.34.2 | Apache-2.0 | runtime | ok |
| python-dotenv 1.2.4 | BSD-3-Clause | runtime | ok |
| pytest 9.2.0 | MIT | dev | ok |

No copyleft, source-available, noncommercial or unknown-license dependencies are used.

## Templates

Configuration and documentation templates come from the Challenge's starter template (Apache-2.0), which we adapted. No code was copied from external projects.
