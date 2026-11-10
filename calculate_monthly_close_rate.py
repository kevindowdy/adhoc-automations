"""
Monthly Close Rate Report
-------------------------
Counts closed vulnerabilities per month (by saltminer.attributes.DateClosed)
for all DEVIN-onboarded APMs combined and for each APM individually.
Writes everything to one Excel workbook:
    - "Overall" sheet
    - One sheet per APM
"""

from pathlib import Path

import pandas as pd

# =============================================================================
# CONFIGURATIONS
# =============================================================================
# ---- Inputs ----
APM_DATA_FILE = Path(r"C:\Users\fbfepde\Downloads\APMs for MoM Closure Rate.xlsx")
CLOSED_VULNERABILITIES_FILE = Path(r"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20261110.parquet")

# ---- Output ----
OUTPUT_FILE = Path(r"C:\Users\fbfepde\Downloads\monthly_close_rate.xlsx")

# ---- Column names ----
APM_DATA_APM_COL = "APM"
CLOSED_APM_COL = "saltminer.inventory_asset.attributes.appmap.apm_number"
CLOSED_DATE_COL = "saltminer.attributes.DateClosed"
CLOSED_DATE_FORMAT = "%m/%d/%Y"  # e.g. 09/18/2018

# ---- Output column names / sheet names ----
MONTH_COL = "Month"
CLOSED_COUNT_COL = "Closed Count"
OVERALL_SHEET_NAME = "Overall"

# Fill months with no closures as 0 so the timeline has no gaps
FILL_MISSING_MONTHS = True


# =============================================================================
# HELPERS
# =============================================================================
def read_data(path: Path) -> pd.DataFrame:
    """Read a CSV, Excel, or Parquet file based on its extension."""
    suffix = path.suffix.lower()
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path)
    if suffix == ".csv":
        return pd.read_csv(path, low_memory=False)
    raise ValueError(f"Unsupported file type: {path}")


def normalize_apm(series: pd.Series) -> pd.Series:
    """Trim whitespace and uppercase APM IDs so matching is consistent."""
    return series.astype("string").str.strip().str.upper()


def calculate_monthly_close_rate(closed_vulnerabilities: pd.DataFrame) -> pd.DataFrame:
    """Return a Month / Closed Count table from closed vulnerability rows."""
    closed_months = closed_vulnerabilities["_closed_month"].dropna()

    if closed_months.empty:
        return pd.DataFrame(columns=[MONTH_COL, CLOSED_COUNT_COL])

    counts = closed_months.value_counts().sort_index()

    if FILL_MISSING_MONTHS:
        full_range = pd.period_range(counts.index.min(), counts.index.max(), freq="M")
        counts = counts.reindex(full_range, fill_value=0)

    report = counts.rename_axis(MONTH_COL).reset_index(name=CLOSED_COUNT_COL)
    report[MONTH_COL] = report[MONTH_COL].dt.strftime("%Y-%m")  # e.g. 2018-09
    return report


def safe_sheet_name(name: str, used: set) -> str:
    """Excel sheet names: max 31 chars, no []:*?/\\ and must be unique."""
    cleaned = "".join("_" if c in '[]:*?/\\' else c for c in str(name))[:31] or "Sheet"
    candidate, i = cleaned, 1
    while candidate.lower() in used:
        suffix = f"_{i}"
        candidate = cleaned[: 31 - len(suffix)] + suffix
        i += 1
    used.add(candidate.lower())
    return candidate


# =============================================================================
# MAIN
# =============================================================================
def main():
    # Open APM data
    apm_data = pd.read_excel(APM_DATA_FILE, sheet_name="Sheet1")
    print(apm_data.columns)
    devin_onboarded_apms = sorted(
        normalize_apm(apm_data[APM_DATA_APM_COL]).dropna().loc[lambda s: s != ""].unique()
    )
    print(f"DEVIN onboarded APMs: {len(devin_onboarded_apms)}")

    # Open closed vulnerability data
    closed_vulnerabilities = read_data(CLOSED_VULNERABILITIES_FILE)
    print(f"Closed vulnerabilities loaded: {len(closed_vulnerabilities):,}")

    # Keep only closed vulnerabilities for onboarded APMs
    closed_vulnerabilities["_apm"] = normalize_apm(closed_vulnerabilities[CLOSED_APM_COL])
    closed_vulnerabilities = closed_vulnerabilities[
        closed_vulnerabilities["_apm"].isin(devin_onboarded_apms)
    ].copy()
    print(f"Closed vulnerabilities for onboarded APMs: {len(closed_vulnerabilities):,}")

    # Parse DateClosed -> month bucket
    closed_dates = pd.to_datetime(
        closed_vulnerabilities[CLOSED_DATE_COL], format=CLOSED_DATE_FORMAT, errors="coerce"
    )
    bad_dates = closed_dates.isna().sum()
    if bad_dates:
        print(f"WARNING: {bad_dates:,} rows have a blank/invalid {CLOSED_DATE_COL} and are excluded.")
    closed_vulnerabilities["_closed_month"] = closed_dates.dt.to_period("M")

    # Build reports: (sheet name, dataframe)
    reports = [(OVERALL_SHEET_NAME, calculate_monthly_close_rate(closed_vulnerabilities))]
    for apm in devin_onboarded_apms:
        apm_rows = closed_vulnerabilities[closed_vulnerabilities["_apm"] == apm]
        reports.append((apm, calculate_monthly_close_rate(apm_rows)))

    # Write each report to its own sheet in the same workbook
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    used_names = set()
    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        for name, report in reports:
            sheet = safe_sheet_name(name, used_names)
            report.to_excel(writer, sheet_name=sheet, index=False)
            ws = writer.sheets[sheet]
            ws.column_dimensions["A"].width = 12
            ws.column_dimensions["B"].width = 14
            ws.freeze_panes = "A2"

    print(f"Saved {len(reports)} sheets to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
