# Data Dictionary — Known Fields and Provenance

This document describes fields that are explicitly referenced in the reviewed scripts. It is not a complete schema for the 248-column active master because that CSV was not included in the review ZIP.

## Date and calendar

| Field | Meaning in the code | Notes |
|---|---|---|
| `Date` | Normalized trading date used to align series. | Scripts reject invalid/duplicate dates in many paths. The master builder uses Nifty 50 dates as the calendar. |

## Small-cap return splice

| Field | Meaning | Important rule |
|---|---|---|
| `ETF_SC_Close` | HDFC Smallcap 250 ETF closing price series. | Actual ETF close observations; gaps should not be fabricated. |
| `ETF_SC_Return` | Daily percentage return derived from ETF closes. | Calculated as current close / previous close - 1; first valid return requires a previous close. |
| `Synthetic_SC_Return` | Equal-weight mean return of the eight configured Phase-1 stocks. | Valid only when all eight constituent returns are available for that date. |
| `Smallcap_Return` | Selected return series used by the project. | `ETF_SC_Return.combine_first(Synthetic_SC_Return)`: actual ETF return has priority, synthetic fills missing ETF returns. |
| `Smallcap_Return_Source` | Provenance label for the selected return. | Required project labels: `ETF_ACTUAL` and `SYNTHETIC_PROXY`. The supplied scripts currently use incompatible labels and need review. |
| `Synthetic_Constituents_Count` | Count of available constituent returns on a date. | A synthetic return should be used only when the count equals the full basket size (8). |
| `Nifty_Close` | Nifty 50 close used for calendar/audit context in the splice output. | The Nifty series supplies trading dates. |
| `Return_<ticker>` | Daily return for an individual synthetic basket constituent. | Retained so the synthetic average can be audited. |

## Market fields explicitly used by correction/audit scripts

| Field | Meaning / use | Caveat |
|---|---|---|
| `Midcap_Index__Close` | Midcap index close in the master. | Confirm the exact index series and date before applying researched values. |
| `Midcap_Index__Adj Close` | Adjusted-close field for the Midcap series. | The code includes candidate research and review workflows; values may be estimated/inferred. |
| `Midcap_Index__Volume` | Volume-like field for Midcap series. | One candidate script uses an empirically inferred conversion, not an official NSE rule. |
| `India_VIX__Close` | India VIX close. | At least one correction is explicitly not independently matched to the exact source-series convention. |
| `TATACOMM_NS__Close` | Tata Communications close in the master. | Internet-correction script records source provenance for a proposed value. |
| `ETF_SC_Close_Source` | Provenance for ETF close values in the splice/update path. | Review source-label values in the actual generated file before promotion. |
| `ETF_SC_Return_Source` | Provenance for ETF return values in the splice/update path. | Review source-label values in the actual generated file before promotion. |

## Source/proxy metadata in verification downloads

| Field | Meaning |
|---|---|
| `Source_Ticker` | Ticker actually used for the downloaded dataset. |
| `Is_Proxy` | Boolean indicating whether the verification script says a proxy was used. |
| `Category`, `Name`, `Ticker`, `Rows`, `Status`, `Proxy`, `File` | Summary columns used by the verification scripts to record the instrument, outcome, and file path. |

## Interpretation principles

- A proxy ETF is not the same thing as an official index.
- A value being non-null does not prove it is correct.
- Keep the provenance label alongside the value.
- Do not convert missing source observations into invented OHLC/adjusted-close/volume data.
- This document is not a complete field list. To finish a complete data dictionary, generate a column inventory from the current active CSV and review each column's source and semantics.
