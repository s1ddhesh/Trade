# Trade

An NSE trading research and machine learning project built in Python.

## Project Goals

- Collect historical market data from the configured sources.
- Clean and validate data while preserving raw inputs.
- Engineer features according to the project blueprint.
- Evaluate the specified machine learning models.
- Backtest the defined trading rules.
- Develop and validate paper trading before considering live execution.

## Development Environment

- Python 3.12
- Git
- Visual Studio Code

## Project Structure

- `src/` — Application and pipeline modules
- `configs/` — Project configuration
- `data/raw/` — Raw datasets (not committed)
- `data/processed/` — Processed datasets (not committed)
- `data/external/` — External datasets (not committed)
- `tests/` — Automated tests
- `logs/` — Local logs (not committed)
- `requirements.txt` — Python dependencies

## Safety

- Raw market data must not be overwritten.
- Credentials and API keys must never be committed.
- Paper trading is the default during development.
- Trading rules and model parameters must follow the approved project blueprint.

## Status

Initial project setup. Strategy implementation and validation are pending.
