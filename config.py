
"""Project configuration for the NSE Stock Prediction System."""

from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Approved historical range. yfinance's end date is exclusive.
START_DATE = "2022-01-01"
END_DATE = None  # None means through the latest available date.

# Complete training universe: 20 stocks from the blueprint.
STOCK_UNIVERSE = [
    "SUZLON.NS",
    "YESBANK.NS",
    "JPPOWER.NS",
    "IDFCFIRSTB.NS",
    "RBLBANK.NS",
    "TTML.NS",
    "IFCI.NS",
    "ALOKINDS.NS",
    "FEDERALBNK.NS",
    "TATACOMM.NS",
    "PERSISTENT.NS",
    "ASHOKLEY.NS",
    "LTTS.NS",
    "IDBI.NS",
    "RELIANCE.NS",
    "TCS.NS",
    "ICICIBANK.NS",
    "SBIN.NS",
    "INFY.NS",
    "TMPV.NS",
]

# Context indices: never treated as tradable stocks.
MARKET_INDICES = {
    "^NSEI": "Nifty_Return",
    "NIFTYMIDCAP150.NS": "Midcap_Return",
    "^CNXSC": "Smallcap_Return",
    "^INDIAVIX": "VIX_Change",
}

# Corporate-action-adjusted OHLC prices.
AUTO_ADJUST = True
DOWNLOAD_ACTIONS = True

# Data hygiene rules from the blueprint.
MINIMUM_VOLUME = 0
MAX_ABSOLUTE_DAILY_RETURN = 0.25
VOLUME_SMA_WINDOW = 20
LOW_VOLUME_SESSION_FRACTION = 0.05
EPSILON = 1e-8

# Target mode is used later by features.py.
# Valid options: "C2C" or "O2C".
TARGET_MODE = "O2C"

# Execution parameters from the blueprint.
INITIAL_CAPITAL = 500.0
STOP_LOSS_PCT = 0.015
TAKE_PROFIT_PCT = 0.030
PROBABILITY_THRESHOLD = 0.55
ROUND_TRIP_COST_PCT = 0.0008

# The PDF's baseline chronological split.
TRAINING_CUTOFF = "2024-01-01"

# Never overwrite a previous download or processed dataset.
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
