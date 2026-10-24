# Trade Project Cleanup

**Date:** 2026-10-24  
**Purpose:** Reduce clutter while protecting the market-data pipeline.

## 1. Goals

The cleanup separates active project files from historical working artifacts.
It is intended to improve navigation and maintainability without deleting
source data, correction evidence, or rollback files.

## 2. What was done

- Audited the project file inventory before making changes.
- Generated a proposed archive list and checked script references.
- Excluded three files from the archive pending review.
- Archived 24 reviewed files into `archive/cleanup_20261024/`.
- Verified the moved files using SHA-256 hashes.
- Recorded move outcomes in `project_cleanup_move_manifest_20261024.csv`.
- Checked the active master dataset after cleanup.

No files were intentionally deleted.

## 3. Active dataset checkpoint

The post-cleanup structural check reported:

- Rows: 1,187
- Columns: 248
- Unique non-empty dates: 1,187
- `Smallcap_Return`: present
- `Smallcap_Return_Source`: present

These checks confirm basic structure and field presence. They do not prove
that every market value is correct, that all null checks pass, or that the
return-splice mechanism has been independently re-executed.

## 4. Data integrity principles

1. Never overwrite raw market data.
2. Back up the active master before any correction.
3. Prefer minimal, targeted changes over replacing an entire dataset.
4. Preserve correction ledgers and research evidence.
5. Do not fabricate market values to eliminate missing data.
6. Preserve the existing ETF-first / synthetic-fallback mechanism:

   `Smallcap_Return = ETF_SC_Return.combine_first(Synthetic_SC_Return)`

7. Preserve provenance labels such as `ETF_ACTUAL` and `SYNTHETIC_PROXY`.
8. Validate the resulting dataset before treating it as a stable checkpoint.

## 5. Important files

The active master at the time of cleanup was:

`data/processed/corrections/master_dataset_corrected_20261024_101411.csv`

The latest rollback backup at the time of cleanup was:

`data/processed/corrections/master_dataset_corrected_20261024_101411.pre_minimal_midcap_promotion_20261024_145359.bak.csv`

The archive was created at:

`archive/cleanup_20261024/`

The move manifest was saved as:

`project_cleanup_move_manifest_20261024.csv`

These paths describe the local project state at the time of cleanup. Verify
that files exist before relying on them in a later environment.

## 6. Files intentionally left for review

The following files were not included in the 24-file archive operation:

- `data/processed/corrections/master_dataset_UPDATED_20261024_091435.csv`
- `data/processed/corrections/vix_research_changes_20261024_124024.csv`
- `data/processed/smallcap_splice/smallcap_return_splice_2020-01-01.csv.bak`

The first file was referenced by `build_minimal_midcap_update.py` and
`validate_updated_master.py`. It must not be promoted as the active master
without a separate review.

## 7. Validation limitations

The structural check confirmed row count, column count, unique non-empty
dates, and the presence of the two small-cap return fields.

Before making further data changes, run the project's read-only data-quality
audit and review its checks for nulls, duplicate columns, duplicate dates,
and other integrity conditions.

## 8. Recovery and maintenance

- Keep the archive and move manifest available for recovery.
- Do not delete rollback backups merely because a newer master exists.
- Before restoring a file, compare its timestamp, contents, and intended role.
- Review `git status` before staging files.
- Do not commit raw datasets, local virtual environments, credentials, or
  large historical backups by default.
- Commit reusable code and documentation separately from generated data.

## 9. Repeating a safe cleanup

1. Generate a fresh inventory.
2. Review proposed archive candidates.
3. Search for references to the candidate filenames.
4. Exclude active data, source evidence, and essential rollback files.
5. Generate a dry-run move plan.
6. Verify source files and ensure destinations do not already exist.
7. Move only reviewed files and verify hashes.
8. Save a manifest and run the data-quality audit.
