from pathlib import Path
import csv
from datetime import datetime

ROOT = Path(r"G:\Trade")
OUTPUT = ROOT / f"project_cleanup_inventory_{datetime.now():%Y%m%d_%H%M%S}.csv"

SKIP_DIRS = {
    ".venv", "venv", ".git", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules"
}

KEEP_NAMES = {
    "master_dataset_corrected_20261024_101411.csv",
    "master_dataset_corrected_20261024_101411.pre_minimal_midcap_promotion_20261024_145359.bak.csv",
}

KEEP_SUFFIXES = {
    ".py", ".toml", ".yaml", ".yml", ".json", ".ini", ".cfg",
    ".ps1", ".bat", ".cmd", ".ipynb", ".md", ".txt", ".requirements"
}

ARCHIVE_MARKERS = (
    "REVIEW_CANDIDATE",
    "_candidate_",
    "_ledger_",
    "_audit_",
    "data_quality_report_",
    ".pre_",
    ".bak.",
    ".bak.csv",
)

def classify(path: Path) -> tuple[str, str]:
    name = path.name
    lower = name.lower()
    parts = {part.lower() for part in path.parts}

    if name in KEEP_NAMES:
        return "KEEP", "Active master or latest rollback backup"

    if any(part in {"raw", "source", "sources", "nse_historical_downloads"} for part in parts):
        return "KEEP", "Raw/source data; preserve provenance"

    if lower in {".env", ".env.example", "requirements.txt", "pyproject.toml",
                 "pipfile", "pipfile.lock", "poetry.lock"}:
        return "KEEP", "Environment or dependency configuration"

    if path.suffix.lower() in KEEP_SUFFIXES:
        return "KEEP", "Code, configuration, documentation, or project instructions"

    if any(marker.lower() in lower for marker in ARCHIVE_MARKERS):
        return "REVIEW_FOR_ARCHIVE", "Generated candidate, ledger, report, or backup"

    if path.suffix.lower() in {".csv", ".parquet", ".feather", ".xlsx", ".xls"}:
        return "REVIEW_DATA", "Dataset or spreadsheet; inspect before moving"

    return "REVIEW", "Unclassified file; inspect before deciding"

def main():
    if not ROOT.is_dir():
        raise FileNotFoundError(f"Project folder not found: {ROOT}")

    rows = []
    skipped_dirs = set()

    for path in ROOT.rglob("*"):
        try:
            relative = path.relative_to(ROOT)
        except ValueError:
            continue

        if path.is_dir():
            if path.name in SKIP_DIRS:
                skipped_dirs.add(str(relative))
            continue

        if any(part in SKIP_DIRS for part in relative.parts):
            continue

        if path.resolve() == OUTPUT.resolve():
            continue

        action, reason = classify(path)
        rows.append({
            "RelativePath": str(relative),
            "SizeBytes": path.stat().st_size,
            "Action": action,
            "Reason": reason,
        })

    rows.sort(key=lambda row: (row["Action"], row["RelativePath"].lower()))

    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["RelativePath", "SizeBytes", "Action", "Reason"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print("=== TRADE PROJECT CLEANUP AUDIT ===")
    print(f"Project root: {ROOT}")
    print(f"Files inventoried: {len(rows):,}")
    for action in ("KEEP", "REVIEW_FOR_ARCHIVE", "REVIEW_DATA", "REVIEW"):
        count = sum(row["Action"] == action for row in rows)
        print(f"{action}: {count:,}")

    print(f"Inventory CSV: {OUTPUT}")
    print("Files moved, renamed, or deleted: 0")
    print("Protected directories skipped:")
    for directory in sorted(skipped_dirs):
        print(f"  {directory}")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"AUDIT FAILED: {type(exc).__name__}: {exc}")
        raise
