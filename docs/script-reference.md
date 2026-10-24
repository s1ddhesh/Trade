# Python Script Reference

**Review basis:** source text in `trade_scripts_for_review.zip`, reviewed 2026-10-24.
**Important:** this is a source-code review, not proof that each script runs successfully on the current local dataset.

## Quick risk map

| Script | Purpose | Writes / side effects | Risk |
|---|---|---|---|
| `verify_nse_universe.py` | Downloads/caches configured Yahoo Finance histories and creates a verification summary. | Writes new CSVs under `data/raw/verification/`; may back up/replace the summary CSV. | Medium: network data, proxy/fallback interpretation, cache behavior. |
| `build_smallcap_splice.py` | Builds ETF-first/synthetic-fallback small-cap returns on the Nifty calendar. | Writes a new splice CSV; refuses to overwrite an existing name. | Medium: market-data semantics and provenance labels need correction. |
| `build_master_dataset.py` | Joins verified sources and splice into a date-aligned master. | Writes a new uniquely named master under `data/processed/master/`. | Medium: verify source mapping, date alignment, and resulting schema. |
| `audit_master_dataset.py` | Broad audit of original built master against source files and splice. | Writes timestamped TXT audit under `data/processed/master/`. | Low; confirm it points at the intended master. |
| `audit_missing_source_dates.py` | Investigates a list of target dates against source files, master, and splice. | Writes timestamped TXT report. | Low; hard-coded paths and dates. |
| `audit_source_anomalies.py` | Checks selected source anomalies and a configured Tata Communications date. | Writes timestamped TXT report. | Low; hard-coded dates/path. |
| `create_data_quality_report.py` | Reports data quality and coverage for the corrected master. | Writes timestamped TXT report under `data/processed/corrections/`. | Low; fixed filename and hard-coded expected corrections. |
| `research_midcap_remaining_values.py` | Researches target Midcap values using Yahoo history; checks Close tolerance and generates candidate evidence. | Writes candidate CSV, ledger CSV, audit TXT. | Medium: external source is not guaranteed to be the exact index series; candidate only. |
| `build_midcap_volume_review_candidate.py` | Creates a review-only candidate for six Midcap volume gaps from an NSE history file. | Writes candidate CSV, ledger CSV, audit TXT. | Medium-high: volume conversion is explicitly inferred, not an official rule. |
| `build_minimal_midcap_update.py` | Copies reviewed values only into missing baseline cells for target Midcap Adj Close/Volume dates. | Writes candidate CSV, ledger CSV, audit TXT; baseline not changed. | Medium: reviewed candidate is a hard-coded input and has documented estimation/inference caveats. |
| `apply_internet_data_corrections.py` | Creates corrected copies of the original master and selected source files from a verification summary. | Writes corrected master/source CSV copies and an audit report. | Medium: internet-reported values need source-series confirmation; source date can be added with other fields missing. |
| `update_master_from_splice.py` | Fills missing ETF close/return/source fields in the corrected master from a splice and checks return precedence. | Backs up then atomically replaces the correction master; writes audit report. | **High: do not run until source-label contract is fixed.** |
| `update_master_in_place.py` | Fills configured ETF close gaps, computes missing ETF returns from adjacent closes, and updates Smallcap_Return where ETF return is recovered. | Creates backup/temp file, then replaces correction master; writes audit report. | **High: hard-coded values and sets source label to `ETF`, conflicting with required `ETF_ACTUAL`.** |
| `update_remaining_missing_values.py` | Fills six hard-coded Midcap/VIX close values if missing, rejects conflicting populated values, then replaces correction master. | Creates backup/temp file, then replaces correction master; writes audit report. | **High: hard-coded market values and source notes need independent confirmation before use.** |
| `validate_updated_master.py` | Read-only validation of a specifically named reviewed master candidate. | Console output only; no file writes. | Low, but it validates `master_dataset_UPDATED_20261024_091435.csv`, not the active master. |

## Per-script notes

### 1. `verify_nse_universe.py`

- Downloads daily history from Yahoo Finance from `2022-01-01`.
- Configures 20 stock tickers and macro tickers for Nifty 50, Midcap, Smallcap, and India VIX.
- Handles yfinance MultiIndex columns and validates Date/Close fields.
- Reuses a matching existing CSV and writes a new uniquely named file if no matching file exists.
- Records whether a proxy was used in the summary.
- **Review note:** `Smallcap_Idx` primary and fallback are both `HDFCSML250.NS`; `India_VIX` primary and fallback are both `^INDIAVIX`. Those are not distinct fallbacks. Also, ETF proxy history should not be interpreted as the official index itself.

### 2. `build_smallcap_splice.py`

- Uses `^NSEI` dates as the trading calendar.
- Downloads close prices for eight Phase-1 stocks and `HDFCSML250.NS`.
- Calculates returns using `pct_change(fill_method=None)` so missing prices are not forward-filled.
- Requires all eight constituent returns for a synthetic return.
- Chooses ETF returns first and synthetic returns only where ETF returns are missing.
- Writes a new `smallcap_return_splice_2020-01-01.csv`, adding a numeric suffix if the file already exists.
- **Critical contract mismatch:** output labels are `ETF`, `SYNTHETIC`, and `MISSING`, not the required `ETF_ACTUAL` and `SYNTHETIC_PROXY`.

### 3. `build_master_dataset.py`

- Reads the latest verification summary and the small-cap splice.
- Uses Nifty 50 trading dates as the master calendar and aligns source series by date.
- Rejects invalid/duplicate source dates and uses one-to-one merges.
- Writes a new output rather than overwriting an existing master.
- Review the emitted schema and all merge diagnostics before using the output.

### 4. `audit_master_dataset.py`

- Audits `data/processed/master/master_dataset_2022-01-01.csv`.
- Checks date/column integrity, missing values, OHLC/numeric consistency, source correspondence, splice fields, and return validity.
- Writes a timestamped report under `data/processed/master/`.
- It does **not** audit the correction master unless the configured path is changed deliberately.

### 5. `audit_missing_source_dates.py`

- Examines seven hard-coded dates in source summary datasets, the built master, and splice.
- Produces a timestamped report under `data/processed/master/`.
- Read-only; missing/invalid files cause a clear failure.

### 6. `audit_source_anomalies.py`

- Checks configured target dates and Tata Communications on `2026-10-23`.
- Reads verification summary and original built master, then writes a timestamped report.
- Read-only; it is a targeted anomaly investigation, not a complete dataset certification.

### 7. `create_data_quality_report.py`

- Audits the correction master at `data/processed/corrections/master_dataset_corrected_20261024_101411.csv`.
- Reports structural integrity, null counts, and ETF coverage around the configured inception date.
- Includes known-correction assertions/notes, including an India VIX value whose exact source-series convention is explicitly not independently matched.
- Writes a timestamped report; it does not modify the master.

### 8. `research_midcap_remaining_values.py`

- Reads the correction master and checks target Midcap close values against Yahoo history for `^NSEMDCP50`.
- Writes a candidate, ledger, and audit; does not write the master.
- Uses a `0.02` close tolerance as a validation threshold, not as a fill rule.
- Treat the data as research evidence until exact instrument/series and date conventions are confirmed.

### 9. `build_midcap_volume_review_candidate.py`

- Takes optional `--master` and `--nse-source` arguments.
- Targets six dates and `Midcap_Index__Volume`.
- Creates a candidate, ledger, and audit; the docstring explicitly says the volume conversion is inferred and not an official NSE rule.
- Do not interpret inferred volume as official exchange volume without independent confirmation.

### 10. `build_minimal_midcap_update.py`

- Reads a baseline correction master and a reviewed candidate.
- Requires the same column order and identical date index.
- Only fills gaps in `Midcap_Index__Adj Close` and `Midcap_Index__Volume` for six target dates.
- Does not overwrite populated baseline values and verifies non-target columns remain unchanged.
- Writes a candidate, ledger, and audit.
- The reviewed source filename is hard-coded; this script should fail if that candidate is absent.

### 11. `apply_internet_data_corrections.py`

- Reads `data/processed/master/master_dataset_2022-01-01.csv` and a verification summary.
- Resolves source files by category/ticker/name, then applies specific corrections to in-memory copies.
- Creates corrected master and source copies under `data/processed/corrections/`.
- Allows a missing date for the India VIX source copy only; all other fields on that new row remain missing.
- Preserves original source/master files.
- Source notes state that the VIX series convention has not been independently confirmed.

### 12. `update_master_from_splice.py` — HIGH RISK

- Reads the correction master and splice.
- Backs up the master, fills missing ETF close/return/provenance fields, validates the ETF-first formula, writes a temporary CSV, then replaces the master.
- **Do not run as-is:** it accepts only `ETF` and `SYNTHETIC` as `Smallcap_Return_Source` labels. The project's required contract is `ETF_ACTUAL` and `SYNTHETIC_PROXY`, so the validation and/or output can conflict with the intended schema.
- It creates the backup before some downstream validation checks; an aborted run may leave an extra backup, but should not replace the master until its final atomic replace.

### 13. `update_master_in_place.py` — HIGH RISK

- Fills configured missing ETF closes, calculates missing ETF returns from the current and immediately previous row, and updates the selected Smallcap_Return only when an ETF return is newly recovered.
- Creates a timestamped backup and temp file, checks row count/schema/date order, then atomically replaces the master.
- **Do not run as-is:** `SOURCE_LABEL = "ETF"` is assigned to `Smallcap_Return_Source`. The required actual-source label is `ETF_ACTUAL`. It also uses hard-coded historical closes, which should be checked against the intended instrument and source convention.
- It sorts rows by Date; verify this is acceptable for any downstream process relying on row order.

### 14. `update_remaining_missing_values.py` — HIGH RISK

- Contains six hard-coded Midcap/VIX close corrections.
- Fills only null cells, accepts an existing value only within `0.011`, and aborts on a conflicting non-null value.
- Writes a temporary CSV, copies the original master to a backup, then replaces the master.
- Does not recalculate `Smallcap_Return` or `Smallcap_Return_Source`.
- **Before any future run:** independently validate every date/value against the exact series. The code's source notes are descriptions, not embedded source URLs or machine-verifiable evidence.

### 15. `validate_updated_master.py`

- Reads `master_dataset_UPDATED_20261024_091435.csv`.
- Prints rows, columns, duplicate columns/rows, total nulls, and target Midcap values.
- It is read-only.
- **Path caution:** it validates that specifically named historical candidate, not the active correction master. Do not treat its output as validation of the active master unless the target path is changed intentionally and reviewed.
