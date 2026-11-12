"""
Count how many vulnerabilities were open during each month of a given year.

A vulnerability counts for a month if it was open at any point in that month:
    opened_date < first day of next month  AND  closed_date >= first day of the month
That includes vulnerabilities opened and closed in the same month, and the month it was closed.
"""

from datetime import date

import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
OPEN_VULNS_FILE = r"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261112.parquet"
CLOSED_VULNS_FILE = r"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20261112.parquet"

REPORT_YEAR = 2026

FOUND_DATE_COL = "vulnerability.found_date"           # e.g. "Nov 12, 2026 @ 00:15:25.000"
CLOSED_DATE_COL = "saltminer.attributes.DateClosed"    # e.g. "11/11/2026"

FOUND_DATE_FORMAT = "%b %d, %Y @ %H:%M:%S.%f"
CLOSED_DATE_FORMAT = "%m/%d/%Y"


def to_datetime(series: pd.Series, fmt: str) -> pd.Series:
    """Parse to datetime. Parquet may already store the column as datetime, so only parse strings."""
    if pd.api.types.is_datetime64_any_dtype(series):
        # Drop timezone (if any) so comparisons with naive month boundaries work
        return series.dt.tz_localize(None) if series.dt.tz is not None else series
    return pd.to_datetime(series, format=fmt, errors="coerce")


def build_total_vulnerabilities(open_df: pd.DataFrame, closed_df: pd.DataFrame) -> pd.DataFrame:
    """Combine open + closed into one frame with parsed opened_date / closed_date columns."""
    open_part = pd.DataFrame({
        "opened_date": to_datetime(open_df[FOUND_DATE_COL], FOUND_DATE_FORMAT),
        "closed_date": pd.NaT,  # still open -> no closed date
        "source": "Open",
    })

    closed_part = pd.DataFrame({
        "opened_date": to_datetime(closed_df[FOUND_DATE_COL], FOUND_DATE_FORMAT),
        "closed_date": to_datetime(closed_df[CLOSED_DATE_COL], CLOSED_DATE_FORMAT),
        "source": "Closed",
    })

    # Flag rows that failed to parse so they don't get silently dropped
    bad_open = open_part["opened_date"].isna().sum()
    bad_closed_found = closed_part["opened_date"].isna().sum()
    bad_closed_date = closed_part["closed_date"].isna().sum()
    if bad_open or bad_closed_found or bad_closed_date:
        print(
            f"WARNING: unparseable dates -> Open found_date: {bad_open}, "
            f"Closed found_date: {bad_closed_found}, Closed DateClosed: {bad_closed_date}"
        )

    total = pd.concat([open_part, closed_part], ignore_index=True)

    # Open vulns have no closed date: treat them as open through today,
    # so future months in the report year don't count them.
    is_open = total["source"].eq("Open")
    total.loc[is_open, "closed_date"] = pd.Timestamp(date.today())

    return total


def count_open_per_month(total: pd.DataFrame, year: int) -> list[dict]:
    monthly_open_counts = []

    for month in range(1, 13):
        first_day_of_month = pd.Timestamp(year=year, month=month, day=1)
        first_day_of_next_month = first_day_of_month + pd.offsets.MonthBegin(1)

        # Inverse of the pseudocode skip condition:
        #   skip if opened_date > last_day_of_month OR closed_date < first_day_of_month
        was_open_in_month = (
            (total["opened_date"] < first_day_of_next_month)
            & (total["closed_date"] >= first_day_of_month)
        )

        monthly_open_counts.append({
            "month": first_day_of_month.strftime("%b"),
            "count": int(was_open_in_month.sum()),
        })

    return monthly_open_counts


def main():
    open_df = pd.read_parquet(OPEN_VULNS_FILE, columns=[FOUND_DATE_COL])
    closed_df = pd.read_parquet(CLOSED_VULNS_FILE, columns=[FOUND_DATE_COL, CLOSED_DATE_COL])
    print(f"Open rows: {len(open_df):,} | Closed rows: {len(closed_df):,}")

    total = build_total_vulnerabilities(open_df, closed_df)
    monthly_open_counts = count_open_per_month(total, REPORT_YEAR)

    for row in monthly_open_counts:
        print(f"{row['month']}: {row['count']:,}")

    # Optional: export for Excel / Power BI
    # pd.DataFrame(monthly_open_counts).to_excel("monthly_open_counts.xlsx", index=False)


if __name__ == "__main__":
    main()
