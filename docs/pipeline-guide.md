# Trade NSE Data Pipeline Guide

**Review basis:** source code from `trade_scripts_for_review.zip` (15 Python scripts), reviewed 2026-10-24.
**Scope:** documentation and source review only. No scripts were executed and no dataset was changed.

## 1. Big picture

The codebase contains two related data paths with different file locations:

1. **Download and build path** — download/verify market data, construct a small-cap return splice, then build a date-aligned master under `data/processed/master/`.
2. **Correction/research path** — inspect or create corrected copies and candidates under `data/processed/corrections/`; some scripts in this path can replace the correction master in place.

Do not assume these paths are interchangeable. Several scripts hard-code a particular master filename, so running a script against the wrong file can validate or modify a different dataset than intended.

## 2. Pipeline stages

### Stage A — Download and verify sources

Run `verify_nse_universe.py` to fetch Yahoo Finance histories for configured stock tickers and macro series. It saves downloaded CSVs under `data/raw/verification/`, reuses matching cached files, and writes a verification summary. The script includes proxy/fallback behavior for selected macro series.

**Important:** a proxy ticker is not the same instrument as the target index. Check the summary's `Ticker` and `Proxy` fields before treating a series as actual index data. In the current code, some configured “fallbacks” are identical to their primary ticker, so they are not independent alternatives.

### Stage B — Build the small-cap return splice

Run `build_smallcap_splice.py` to:
- use Nifty 50 trading dates as the calendar;
- download close prices for eight Phase-1 stocks and the HDFC Smallcap 250 ETF;
- calculate daily returns without forward-filling missing prices;
- calculate an equal-weight synthetic basket return only when all eight constituent returns are present;
- prefer ETF returns and use the synthetic return where ETF returns are missing;
- save a new splice CSV without overwriting an existing file.

The central selection rule in the script is:

`ETF_SC_Return.combine_first(Synthetic_SC_Return)`

This means a non-null ETF return wins; the synthetic return only fills an ETF-return gap.

**Provenance warning:** the uploaded `build_smallcap_splice.py` writes `Smallcap_Return_Source` values `ETF`, `SYNTHETIC`, and `MISSING`. The project's required labels are `ETF_ACTUAL` and `SYNTHETIC_PROXY` (with a missing/undefined state as appropriate). Do not use the generated source labels as-is in a production master until this mismatch is resolved and validated.

### Stage C — Build a master dataset

Run `build_master_dataset.py` to combine verified stock/macro CSVs with the splice, align by dates, validate source dates, and write a new uniquely named master under `data/processed/master/`. Its module docstring says it does not overwrite source CSVs, the splice, or an existing master.

### Stage D — Audit the built master

- `audit_master_dataset.py` compares the master in `data/processed/master/master_dataset_2022-01-01.csv` against verification sources and the splice, checking schema, dates, missingness, OHLC consistency, and return validity. It writes a timestamped report.
- `audit_missing_source_dates.py` investigates selected dates against the verification summary, master, and splice.
- `audit_source_anomalies.py` reports selected source anomalies, including the configured Tata Communications date.
- `create_data_quality_report.py` audits the separate corrected master at `data/processed/corrections/master_dataset_corrected_20261024_101411.csv`.

These audit scripts do not all inspect the same master. Read each report's “dataset audited” path.

### Stage E — Research and create correction candidates

These scripts generally produce separate candidates and ledgers rather than changing the active master:
- `research_midcap_remaining_values.py` researches target Midcap close/adjusted-close/volume dates using Yahoo data and writes a candidate, ledger, and audit.
- `build_midcap_volume_review_candidate.py` creates a review-only candidate for six Midcap volume cells using an NSE historical file. Its own docstring explicitly says its volume conversion is empirically inferred, not an official NSE rule.
- `build_minimal_midcap_update.py` compares a baseline and a reviewed candidate, only fills baseline gaps in two target columns/dates, preserves non-target columns, and writes a candidate, ledger, and audit.
- `apply_internet_data_corrections.py` reads the original master and source paths from a verification summary, writes corrected copies under `data/processed/corrections/`, and records provenance/audit details. It does not overwrite its original master or raw source files.

Candidate files are not automatically approved data. Review the ledger, provenance, and audit, and compare against an independently trusted source before promotion.

### Stage F — In-place update scripts (high risk)

The following scripts can replace the correction master:
- `update_master_from_splice.py`
- `update_master_in_place.py`
- `update_remaining_missing_values.py`

They create timestamped backups and use a temporary file/atomic replacement pattern, but a backup does not make a correction scientifically valid. Do not run them until the provenance-label mismatch and the specific proposed values have been reviewed. See `docs/script-reference.md` and `docs/source-review-findings.md`.

## 3. Required small-cap mechanism

Preserve this exact precedence:

`Smallcap_Return = ETF_SC_Return.combine_first(Synthetic_SC_Return)`

Required provenance must identify actual ETF values as `ETF_ACTUAL` and synthetic fallback values as `SYNTHETIC_PROXY`. Do not change the fallback order, relabel proxy data as actual, forward-fill prices to manufacture returns, or use a partial synthetic basket unless the project owner explicitly revises the mechanism.

## 4. Data-safety rules

1. Never overwrite raw downloads.
2. Keep an untouched rollback copy before any approved in-place correction.
3. Prefer separate candidate files, ledgers, and audit reports.
4. Do not fill a missing value just to reach zero nulls.
5. Distinguish official index data from ETF proxy data.
6. Treat estimated/inferred volume and adjusted-close values as unverified until independently confirmed.
7. Check row count, column names/order, date uniqueness/order, null counts, sample rows, and targeted values before and after a transformation.
8. Fit imputers, scalers, feature selection, and oversampling only on training data after splitting; these source scripts are data preparation utilities, not a complete leakage-safe ML training pipeline.
9. Before committing, inspect `git diff --cached` and keep market datasets, local paths, and credentials out of Git unless intentionally versioned under an approved policy.

## 5. Paths and portability

Several scripts use the hard-coded Windows root `G:\Trade`. Others use `Path(__file__).resolve().parent`. This means the scripts are currently tailored to the author's Windows project layout. A later refactor could centralize paths in a config file or environment variable, but do that separately and test each script before adopting it.

## 6. Recommended safe operating order

1. Verify the current active master path and take a dated backup.
2. Run the read-only audit for that exact master.
3. Run source-date/anomaly audits if there are known gaps.
4. Create a candidate (never promote it automatically).
5. Review its ledger and provenance; independently confirm each researched value.
6. Validate the candidate and inspect all differences against the baseline.
7. Only after approval, promote via a guarded process that preserves a backup and verifies the resulting file.
8. Run the read-only audit again and compare before/after results.
9. Commit only reviewed scripts/docs; do not commit the active market-data CSV by default.

## 7. Known limitations of this review

This review inspected source text only. The scripts were not executed, dependencies were not installed or tested, the local datasets were not included in the ZIP, and market values were not independently re-verified. Any path or data-specific behavior should be tested against the current local files before operational use.
