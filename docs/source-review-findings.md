# Source Review Findings — Trade Data Scripts

**Date:** 2026-10-24
**Inputs reviewed:** 15 Python source files supplied in `trade_scripts_for_review.zip`.
**Execution status:** Source inspection only; no script was run and no data values were independently checked.

## Critical: provenance label mismatch

The project's required `Smallcap_Return_Source` contract is:
- `ETF_ACTUAL` for actual ETF-sourced returns
- `SYNTHETIC_PROXY` for synthetic fallback returns

However, the uploaded code uses a different contract in multiple places:

- `build_smallcap_splice.py` writes `ETF`, `SYNTHETIC`, and `MISSING`.
- `update_master_from_splice.py` only permits `ETF` and `SYNTHETIC` as valid non-null source labels.
- `update_master_in_place.py` sets `SOURCE_LABEL = "ETF"` when it updates a recovered ETF return.

This is not just cosmetic. Provenance labels are how downstream work distinguishes observed ETF returns from proxy-derived returns. **Do not run these scripts against the active master until this mismatch is resolved and the result is validated.** Preserve the existing ETF-first selection formula:

`Smallcap_Return = ETF_SC_Return.combine_first(Synthetic_SC_Return)`

Do not change that precedence while correcting the label contract.

## High: in-place correction scripts

The following scripts can replace `data/processed/corrections/master_dataset_corrected_20261024_101411.csv`:
- `update_master_from_splice.py`
- `update_master_in_place.py`
- `update_remaining_missing_values.py`

They create backups and use a temporary CSV before replacement, but each has hard-coded inputs or assumptions. Backups protect recoverability; they do not validate whether the correction itself is accurate. Keep them out of routine execution until their logic and values have been reviewed.

## High: values and series conventions need evidence

- `update_remaining_missing_values.py` embeds Midcap and India VIX close values. It includes source-note text, but the source URLs/evidence are not embedded in the correction records. Confirm each value against the exact intended series and date convention before using it.
- `apply_internet_data_corrections.py` explicitly states that the India VIX value for `2025-02-01` has not been independently matched to the exact source-series convention.
- `create_data_quality_report.py` repeats this caveat in its known-correction list.
- `build_midcap_volume_review_candidate.py` explicitly describes its volume conversion as empirically inferred rather than an official NSE rule. Keep those cells marked as inferred/review-only until independently confirmed.
- The minimal candidate builder notes that reviewed Midcap values may have estimation/inference caveats.

## Medium: different master paths

The scripts refer to at least two separate master datasets:
- `data/processed/master/master_dataset_2022-01-01.csv`
- `data/processed/corrections/master_dataset_corrected_20261024_101411.csv`

`audit_master_dataset.py` audits the first; `create_data_quality_report.py` audits the second. `validate_updated_master.py` reads the separate `master_dataset_UPDATED_20261024_091435.csv` candidate. Always check the printed path before interpreting an audit result.

## Medium: fallback ticker configuration

In `verify_nse_universe.py`, the configured primary and fallback are identical for `Smallcap_Idx` (`HDFCSML250.NS`) and `India_VIX` (`^INDIAVIX`). In these cases, a retry is not a distinct fallback instrument. Also, `NIFTYBEES.NS` and `MID150BEES.NS` are ETFs, not the official index series; proxy status must remain explicit.

## Medium: hard-coded paths

Many scripts use `G:\Trade` absolute paths. This is acceptable for the current Windows project but makes them less portable. Do not perform a broad path refactor as part of this documentation commit; do it separately with tests.

## Git safety recommendation

Do not `git add .` while the repository has untracked `archive/` and generated inventory/preview/manifest files. For this next commit, stage only reviewed documentation. Decide separately whether to version a small cleanup manifest; do not commit market CSVs or historical backup files by default.

## Recommended order for fixes

1. Standardize the source-label contract without changing the ETF-first formula.
2. Add a focused test that checks formula precedence and provenance labels.
3. Verify the hard-coded price corrections against exact-source evidence.
4. Clearly mark inferred volume candidates and avoid promoting them automatically.
5. Reconcile which master is canonical and configure audits to print/accept an explicit path.
6. Add tests for no-overwrite behavior, backup creation, date uniqueness, and before/after schema/null checks.
7. Only then consider running any in-place update script.
