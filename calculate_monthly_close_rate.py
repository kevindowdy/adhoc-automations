"""
Monthly Open Vulnerability and Close Rate Report
------------------------------------------------
For each month in REPORT_YEAR, calculates:

1. Open During Month
   A vulnerability counts as open during a month when:

       opened_date < first day of next month
       AND
       closed_date >= first day of month

   This includes:
   - Vulnerabilities opened during the month
   - Vulnerabilities closed during the month
   - Vulnerabilities opened and closed in the same month
   - Vulnerabilities that remained open across multiple months

2. Closed During Month
   Number of vulnerabilities with DateClosed in that month.

3. Close Rate
   Closed During Month / Open During Month

The Excel workbook contains:
    - Overall sheet
    - One sheet per DEVIN-onboarded APM
"""

from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


# =============================================================================
# CONFIGURATION
# =============================================================================

# ---- Inputs ----
APM_DATA_FILE = Path(
    r"C:\Users\fbfepde\Downloads\APMs for MoM Closure Rate.xlsx"
)

OPEN_VULNERABILITIES_FILE = Path(
    r"C:\Users\fbfepde\Documents\Temporary"
    r"\FIG_Open_Vulnerabilities"
    r"\FIG Open Vulnerabilities_20261112.parquet"
)

CLOSED_VULNERABILITIES_FILE = Path(
    r"C:\Users\fbfepde\Documents\Temporary"
    r"\FIG_Closed_Vulnerabilities"
    r"\FIG_Closed_Vulnerabilities_20261112.parquet"
)

# ---- Output ----
OUTPUT_FILE = Path(
    r"C:\Users\fbfepde\Downloads\monthly_open_and_close_rate.xlsx"
)

# ---- Reporting year ----
REPORT_YEAR = 2026

# Do not create future months when REPORT_YEAR is the current year
EXCLUDE_FUTURE_MONTHS = True

# ---- APM columns ----
APM_DATA_APM_COL = "APM"

OPEN_APM_COL = (
    "saltminer.inventory_asset.attributes.appmap.apm_number"
)

CLOSED_APM_COL = (
    "saltminer.inventory_asset.attributes.appmap.apm_number"
)

# ---- Date columns ----
FOUND_DATE_COL = "vulnerability.found_date"
CLOSED_DATE_COL = "saltminer.attributes.DateClosed"

FOUND_DATE_FORMAT = "%b %d, %Y @ %H:%M:%S.%f"
CLOSED_DATE_FORMAT = "%m/%d/%Y"

# ---- Output columns ----
MONTH_COL = "Month"
OPEN_COUNT_COL = "Open During Month"
CLOSED_COUNT_COL = "Closed During Month"
CLOSE_RATE_COL = "Close Rate"

OVERALL_SHEET_NAME = "Overall"


# =============================================================================
# HELPERS
# =============================================================================

def read_data(path: Path, columns: list[str] | None = None) -> pd.DataFrame:
    """Read CSV, Excel, or Parquet data based on the file extension."""
    suffix = path.suffix.lower()

    if suffix == ".parquet":
        return pd.read_parquet(path, columns=columns)

    if suffix in (".xlsx", ".xls"):
        data = pd.read_excel(path)

        if columns is not None:
            data = data[columns]

        return data

    if suffix == ".csv":
        return pd.read_csv(
            path,
            usecols=columns,
            low_memory=False,
        )

    raise ValueError(f"Unsupported file type: {path}")


def normalize_apm(series: pd.Series) -> pd.Series:
    """
    Normalize APM values so open, closed, and onboarding data match.

    Examples:
        " 12345 " -> "12345"
        "abc123"  -> "ABC123"
        12345.0   -> "12345"
    """
    normalized = (
        series.astype("string")
        .str.strip()
        .str.upper()
        .str.replace(r"\.0$", "", regex=True)
    )

    return normalized


def to_datetime(series: pd.Series, fmt: str) -> pd.Series:
    """
    Convert a Series to timezone-naive pandas datetime values.

    Parquet files may already contain datetime columns, so strings are
    parsed only when necessary.
    """
    if pd.api.types.is_datetime64_any_dtype(series):
        try:
            return series.dt.tz_localize(None)
        except TypeError:
            return series

    return pd.to_datetime(
        series,
        format=fmt,
        errors="coerce",
    )


def get_report_months(year: int) -> pd.PeriodIndex:
    """
    Return the months that should appear in the report.

    For the current year, months after the current month are excluded when
    EXCLUDE_FUTURE_MONTHS is True.
    """
    current_date = date.today()

    if EXCLUDE_FUTURE_MONTHS and year == current_date.year:
        ending_month = current_date.month
    elif EXCLUDE_FUTURE_MONTHS and year > current_date.year:
        return pd.PeriodIndex([], freq="M")
    else:
        ending_month = 12

    return pd.period_range(
        start=f"{year}-01",
        end=f"{year}-{ending_month:02d}",
        freq="M",
    )


def safe_sheet_name(name: str, used_names: set[str]) -> str:
    """
    Create a valid and unique Excel worksheet name.

    Excel worksheet restrictions:
        - Maximum 31 characters
        - Cannot contain: []:*?/\\
    """
    cleaned = "".join(
        "_" if character in '[]:*?/\\' else character
        for character in str(name)
    )

    cleaned = cleaned[:31] or "Sheet"

    candidate = cleaned
    duplicate_number = 1

    while candidate.lower() in used_names:
        suffix = f"_{duplicate_number}"
        candidate = cleaned[: 31 - len(suffix)] + suffix
        duplicate_number += 1

    used_names.add(candidate.lower())

    return candidate


# =============================================================================
# DATA PREPARATION
# =============================================================================

def build_vulnerability_history(
    open_vulnerabilities: pd.DataFrame,
    closed_vulnerabilities: pd.DataFrame,
) -> pd.DataFrame:
    """
    Combine current open and historical closed vulnerabilities.

    The resulting DataFrame contains:

        _apm
        _opened_date
        _closed_date
        _source

    Current open vulnerabilities receive an effective closed date equal to
    today. This allows them to count through the current month without
    counting in future months.
    """
    open_part = pd.DataFrame(
        {
            "_apm": normalize_apm(
                open_vulnerabilities[OPEN_APM_COL]
            ),
            "_opened_date": to_datetime(
                open_vulnerabilities[FOUND_DATE_COL],
                FOUND_DATE_FORMAT,
            ),
            "_closed_date": pd.NaT,
            "_source": "Open",
        }
    )

    closed_part = pd.DataFrame(
        {
            "_apm": normalize_apm(
                closed_vulnerabilities[CLOSED_APM_COL]
            ),
            "_opened_date": to_datetime(
                closed_vulnerabilities[FOUND_DATE_COL],
                FOUND_DATE_FORMAT,
            ),
            "_closed_date": to_datetime(
                closed_vulnerabilities[CLOSED_DATE_COL],
                CLOSED_DATE_FORMAT,
            ),
            "_source": "Closed",
        }
    )

    # Report date parsing problems
    bad_open_found_dates = open_part["_opened_date"].isna().sum()
    bad_closed_found_dates = closed_part["_opened_date"].isna().sum()
    bad_closed_dates = closed_part["_closed_date"].isna().sum()

    if (
        bad_open_found_dates
        or bad_closed_found_dates
        or bad_closed_dates
    ):
        print(
            "WARNING: Unparseable dates detected:"
            f"\n  Open found dates: {bad_open_found_dates:,}"
            f"\n  Closed found dates: {bad_closed_found_dates:,}"
            f"\n  Closed dates: {bad_closed_dates:,}"
        )

    # Current open vulnerabilities remain open through today
    open_part["_closed_date"] = pd.Timestamp(date.today())

    total = pd.concat(
        [open_part, closed_part],
        ignore_index=True,
    )

    # Rows without a valid found date cannot be allocated to a month
    missing_opened_date = total["_opened_date"].isna()

    if missing_opened_date.any():
        print(
            f"WARNING: Excluding {missing_opened_date.sum():,} rows "
            "with invalid or blank found dates."
        )

        total = total.loc[~missing_opened_date].copy()

    return total


# =============================================================================
# REPORT CALCULATIONS
# =============================================================================

def calculate_monthly_report(
    vulnerability_history: pd.DataFrame,
    report_year: int,
) -> pd.DataFrame:
    """
    Calculate monthly open counts, closed counts, and close rate.

    Close Rate:

        Closed During Month / Open During Month
    """
    report_rows = []

    report_months = get_report_months(report_year)

    for month_period in report_months:
        first_day_of_month = month_period.start_time.normalize()
        first_day_of_next_month = (
            month_period + 1
        ).start_time.normalize()

        # Vulnerability was open at some point during the month
        was_open_during_month = (
            (
                vulnerability_history["_opened_date"]
                < first_day_of_next_month
            )
            &
            (
                vulnerability_history["_closed_date"]
                >= first_day_of_month
            )
        )

        open_count = int(was_open_during_month.sum())

        # Vulnerability closed during this specific month
        closed_during_month = (
            vulnerability_history["_source"].eq("Closed")
            &
            (
                vulnerability_history["_closed_date"]
                >= first_day_of_month
            )
            &
            (
                vulnerability_history["_closed_date"]
                < first_day_of_next_month
            )
        )

        closed_count = int(closed_during_month.sum())

        close_rate = (
            closed_count / open_count
            if open_count > 0
            else 0.0
        )

        report_rows.append(
            {
                MONTH_COL: first_day_of_month.strftime("%Y-%m"),
                OPEN_COUNT_COL: open_count,
                CLOSED_COUNT_COL: closed_count,
                CLOSE_RATE_COL: close_rate,
            }
        )

    return pd.DataFrame(report_rows)


# =============================================================================
# EXCEL FORMATTING
# =============================================================================

def format_worksheet(worksheet, report: pd.DataFrame) -> None:
    """Apply basic business-ready formatting to an output worksheet."""
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78",
    )

    header_font = Font(
        color="FFFFFF",
        bold=True,
    )

    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions

    column_widths = {
        MONTH_COL: 14,
        OPEN_COUNT_COL: 20,
        CLOSED_COUNT_COL: 22,
        CLOSE_RATE_COL: 15,
    }

    for column_number, column_name in enumerate(
        report.columns,
        start=1,
    ):
        column_letter = get_column_letter(column_number)

        worksheet.column_dimensions[column_letter].width = (
            column_widths.get(column_name, 15)
        )

    # Format counts with commas and close rate as a percentage
    column_positions = {
        column_name: position
        for position, column_name in enumerate(
            report.columns,
            start=1,
        )
    }

    open_count_position = column_positions[OPEN_COUNT_COL]
    closed_count_position = column_positions[CLOSED_COUNT_COL]
    close_rate_position = column_positions[CLOSE_RATE_COL]

    for row_number in range(2, len(report) + 2):
        worksheet.cell(
            row=row_number,
            column=open_count_position,
        ).number_format = "#,##0"

        worksheet.cell(
            row=row_number,
            column=closed_count_position,
        ).number_format = "#,##0"

        worksheet.cell(
            row=row_number,
            column=close_rate_position,
        ).number_format = "0.0%"


# =============================================================================
# MAIN
# =============================================================================

def main() -> None:
    # -------------------------------------------------------------------------
    # Load DEVIN-onboarded APMs
    # -------------------------------------------------------------------------
    apm_data = pd.read_excel(
        APM_DATA_FILE,
        sheet_name="Sheet1",
        usecols=[APM_DATA_APM_COL],
    )

    devin_onboarded_apms = sorted(
        normalize_apm(apm_data[APM_DATA_APM_COL])
        .dropna()
        .loc[lambda values: values.ne("")]
        .unique()
        .tolist()
    )

    print(
        f"DEVIN-onboarded APMs: "
        f"{len(devin_onboarded_apms):,}"
    )

    # -------------------------------------------------------------------------
    # Load current open vulnerabilities
    # -------------------------------------------------------------------------
    open_vulnerabilities = read_data(
        OPEN_VULNERABILITIES_FILE,
        columns=[
            OPEN_APM_COL,
            FOUND_DATE_COL,
        ],
    )

    print(
        f"Open vulnerabilities loaded: "
        f"{len(open_vulnerabilities):,}"
    )

    open_vulnerabilities["_apm_filter"] = normalize_apm(
        open_vulnerabilities[OPEN_APM_COL]
    )

    open_vulnerabilities = open_vulnerabilities.loc[
      open_vulnerabilities["_apm_filter"].isin(
            devin_onboarded_apms
        )
    ].copy()

    open_vulnerabilities.drop(
        columns="_apm_filter",
        inplace=True,
    )

    print(
        f"Open vulnerabilities for onboarded APMs: "
        f"{len(open_vulnerabilities):,}"
    )

    # -------------------------------------------------------------------------
    # Load historical closed vulnerabilities
    # -------------------------------------------------------------------------
    closed_vulnerabilities = read_data(
        CLOSED_VULNERABILITIES_FILE,
        columns=[
            CLOSED_APM_COL,
            FOUND_DATE_COL,
            CLOSED_DATE_COL,
        ],
    )

    print(
        f"Closed vulnerabilities loaded: "
        f"{len(closed_vulnerabilities):,}"
    )

    closed_vulnerabilities["_apm_filter"] = normalize_apm(
        closed_vulnerabilities[CLOSED_APM_COL]
    )

    closed_vulnerabilities = closed_vulnerabilities.loc[
        closed_vulnerabilities["_apm_filter"].isin(
            devin_onboarded_apms
        )
    ].copy()

    closed_vulnerabilities.drop(
        columns="_apm_filter",
        inplace=True,
    )

    print(
        f"Closed vulnerabilities for onboarded APMs: "
        f"{len(closed_vulnerabilities):,}"
    )

    # -------------------------------------------------------------------------
    # Combine open and closed vulnerability history
    # -------------------------------------------------------------------------
    vulnerability_history = build_vulnerability_history(
        open_vulnerabilities=open_vulnerabilities,
        closed_vulnerabilities=closed_vulnerabilities,
    )

    print(
        f"Combined vulnerability history rows: "
        f"{len(vulnerability_history):,}"
    )

    # -------------------------------------------------------------------------
    # Build Overall report
    # -------------------------------------------------------------------------
    reports: list[tuple[str, pd.DataFrame]] = [
        (
            OVERALL_SHEET_NAME,
            calculate_monthly_report(
                vulnerability_history,
                REPORT_YEAR,
            ),
        )
    ]

    # -------------------------------------------------------------------------
    # Build one report per APM
    # -------------------------------------------------------------------------
    for apm in devin_onboarded_apms:
        apm_history = vulnerability_history.loc[
            vulnerability_history["_apm"].eq(apm)
        ]

        apm_report = calculate_monthly_report(
            apm_history,
            REPORT_YEAR,
        )

        reports.append((apm, apm_report))

    # -------------------------------------------------------------------------
    # Write all reports to one workbook
    # -------------------------------------------------------------------------
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    used_sheet_names: set[str] = set()

    with pd.ExcelWriter(
        OUTPUT_FILE,
        engine="openpyxl",
    ) as writer:
        for report_name, report in reports:
            sheet_name = safe_sheet_name(
                report_name,
                used_sheet_names,
            )

            report.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

            worksheet = writer.sheets[sheet_name]

            format_worksheet(
                worksheet,
                report,
            )

    print(
        f"Saved {len(reports):,} worksheets to:"
        f"\n{OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()
