from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


PRODUCT_MAP_PATH = Path(
    r"C:\Users\fbfepde\Downloads\Crown Jewels list 7-22.xlsx"
)

APP_INVENTORY_PATH = Path(
    r"C:\Users\fbfepde\Downloads\FIG All Apps 2.0_entire FS.xlsx"
)

OPEN_VULNERABILITIES_PATH = Path(
    r"C:\Users\fbfepde\Documents\Temporary"
    r"\FIG_Open_Vulnerabilities"
    r"\FIG Open Vulnerabilities_20261106.parquet"
)

OUTPUT_PATH = Path(
    r"C:\Users\fbfepde\Downloads"
    r"\Vulnerabilities_By_Leader_Product.xlsx"
)

LEADER_COL = (
    "MC-2"
)
APM_SOURCE_COL = (
    "saltminer.inventory_asset.attributes.appmap.apm_number"
)
PRODUCT_COL = "Application/Product"
APM_COL = "APM ID"
SEVERITY_COL = "vulnerability.severity"

REPORT_COLUMNS = [
    "MC-1",
    "MC-2 / Product",
    "APMs",
    "Total Vulnerabilities",
    "Critical",
    "High",
    "Medium",
    "Low",
]

# --------------------------------------------------
# Load data
# --------------------------------------------------

open_vulnerabilities_data = pd.read_parquet(
    OPEN_VULNERABILITIES_PATH
)

product_to_apm_map_data = pd.read_excel(
    PRODUCT_MAP_PATH,
    engine="openpyxl",
)

app_inventory_data = pd.read_excel(
    APP_INVENTORY_PATH,
    engine="openpyxl",
)


# --------------------------------------------------
# Merge product associations
# --------------------------------------------------

df = open_vulnerabilities_data.merge(
    product_to_apm_map_data,
    left_on=APM_SOURCE_COL,
    right_on=APM_COL,
    how="left",
)


# --------------------------------------------------
# Merge app inventory associations
# --------------------------------------------------

df = df.merge(
    app_inventory_data,
    left_on=APM_SOURCE_COL,
    right_on="Number",
    how="left",
)

# --------------------------------------------------
# Clean reporting columns
# --------------------------------------------------

df[LEADER_COL] = (
    df[LEADER_COL]
    .fillna("No Leader Assigned")
    .astype(str)
    .str.strip()
)

df[PRODUCT_COL] = (
    df[PRODUCT_COL]
    .fillna("No Underlying Production App Service")
    .astype(str)
    .str.strip()
)

df[SEVERITY_COL] = (
    df[SEVERITY_COL]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.title()
)


# --------------------------------------------------
# Prevent blank strings
# --------------------------------------------------

df.loc[df[LEADER_COL].eq(""), LEADER_COL] = "No Leader Assigned"

df.loc[
    df[PRODUCT_COL].eq(""),
    PRODUCT_COL,
] = "No Underlying Production App Service"


# --------------------------------------------------
# Helper function to summarize vulnerabilities
# --------------------------------------------------

def create_summary_row(
    label: str,
    label2: str,
    data: pd.DataFrame,
    row_type: str,
) -> dict:
    return {
        "MC-1": label2,
        "MC-2 / Product": label,
        "APMs": data[APM_SOURCE_COL].nunique(dropna=True),
        "Total Vulnerabilities": len(data),
        "Critical": data[SEVERITY_COL].eq("Critical").sum(),
        "High": data[SEVERITY_COL].eq("High").sum(),
        "Medium": data[SEVERITY_COL].eq("Medium").sum(),
        "Low": data[SEVERITY_COL].eq("Low").sum(),
        "_RowType": row_type,
    }


# --------------------------------------------------
# Build hierarchical report
# --------------------------------------------------

report_rows = []

# Leaders sorted by total vulnerability count, highest first
leader_order = (
    df.groupby(LEADER_COL, dropna=False)
    .size()
    .sort_values(ascending=False)
    .index
)

for leader_number, leader in enumerate(leader_order):

    leader_df = df.loc[
        df[LEADER_COL].eq(leader)
    ]

    leader2 = df.loc[df[LEADER_COL].eq(leader), "MC-1"].iloc[0]

    # Leader summary row
    report_rows.append(
        create_summary_row(
            label=leader,
            label2=leader2,
            data=leader_df,
            row_type="Leader",
        )
    )

    # Products sorted by total vulnerability count, highest first
    product_order = (
        leader_df.groupby(PRODUCT_COL, dropna=False)
        .size()
        .sort_values(ascending=False)
        .index
    )

    for product in product_order:

        product_df = leader_df.loc[
            leader_df[PRODUCT_COL].eq(product)
        ]

        report_rows.append(
            create_summary_row(
                label=product,
                label2="",
                data=product_df,
                row_type="Product",
            )
        )

    # Add a blank row between leader sections
    # if leader_number < len(leader_order) - 1:
    #     report_rows.append({
    #         "Leader / Product": "",
    #         "APMs": "",
    #         "Total Vulnerabilities": "",
    #         "Critical": "",
    #         "High": "",
    #         "Medium": "",
    #         "Low": "",
    #         "_RowType": "Blank",
    #     })


report = pd.DataFrame(report_rows)


# --------------------------------------------------
# Export the report data
# --------------------------------------------------

with pd.ExcelWriter(
    OUTPUT_PATH,
    engine="openpyxl",
) as writer:

    # Start the report on row 3 so rows 1 and 2 can hold
    # the sort description and spacing.
    report[REPORT_COLUMNS].to_excel(
        writer,
        sheet_name="Leader Product Summary",
        index=False,
        startrow=2,
    )


# --------------------------------------------------
# Format the Excel workbook
# --------------------------------------------------

workbook = load_workbook(OUTPUT_PATH)
worksheet = workbook["Leader Product Summary"]

worksheet.sheet_view.showGridLines = False
worksheet.freeze_panes = "A4"

# Sort description
worksheet["A1"] = "Sort by"
worksheet["C1"] = "Total, Leader, Product"

worksheet["A1"].font = Font(
    name="Calibri",
    size=12,
)

worksheet["C1"].font = Font(
    name="Calibri",
    size=12,
)

# Colors
HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="FF6600",
)

LEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="FCE4D6",
)

WHITE_FONT = Font(
    name="Calibri",
    size=12,
    color="FFFFFF",
)

LEADER_FONT = Font(
    name="Calibri",
    size=11,
    bold=True,
)

PRODUCT_FONT = Font(
    name="Calibri",
    size=11,
    italic=True,
)

THIN_GRAY = Side(
    style="thin",
    color="D9D9D9",
)

MEDIUM_ORANGE = Side(
    style="medium",
    color="FF6600",
)

THICK_DARK = Side(
    style="medium",
    color="7F6000",
)

# Header is row 3 because startrow=2
HEADER_ROW = 3

for cell in worksheet[HEADER_ROW]:
    cell.fill = HEADER_FILL
    cell.font = WHITE_FONT
    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
    )
    cell.border = Border(
        bottom=MEDIUM_ORANGE,
    )

worksheet["A3"].alignment = Alignment(
    horizontal="left",
    vertical="center",
)

worksheet.row_dimensions[HEADER_ROW].height = 23


# --------------------------------------------------
# Format leader and product sections
# --------------------------------------------------

excel_row = HEADER_ROW + 1
leader_start_row = None
last_product_row = None

for _, report_row in report.iterrows():

    row_type = report_row["_RowType"]

    if row_type == "Leader":

        leader_start_row = excel_row
        last_product_row = None

        for column_number in range(1, 8):
            cell = worksheet.cell(
                row=excel_row,
                column=column_number,
            )

            cell.fill = LEADER_FILL
            cell.font = LEADER_FONT
            cell.border = Border(
                top=THICK_DARK,
                bottom=THIN_GRAY,
            )

        worksheet.cell(
            row=excel_row,
            column=1,
        ).alignment = Alignment(
            horizontal="left",
            vertical="center",
        )

        for column_number in range(2, 8):
            worksheet.cell(
                row=excel_row,
                column=column_number,
            ).alignment = Alignment(
                horizontal="right",
                vertical="center",
            )

        worksheet.row_dimensions[excel_row].height = 20

    elif row_type == "Product":

        for column_number in range(1, 8):
            cell = worksheet.cell(
                row=excel_row,
                column=column_number,
            )

            cell.border = Border(
                bottom=THIN_GRAY,
            )

        worksheet.cell(row=excel_row,
                     column=1,
        ).font = PRODUCT_FONT

        worksheet.cell(
            row=excel_row,
            column=1,
        ).alignment = Alignment(
            horizontal="left",
            vertical="center",
            indent=1,
        )

        for column_number in range(2, 8):
            worksheet.cell(
                row=excel_row,
                column=column_number,
            ).alignment = Alignment(
                horizontal="right",
                vertical="center",
            )

        # Place product rows into an Excel outline group
        worksheet.row_dimensions[excel_row].outlineLevel = 1

        last_product_row = excel_row

    elif row_type == "Blank":

        # Add a strong bottom border to the last product row.
        if last_product_row is not None:
            for column_number in range(1, 8):
                cell = worksheet.cell(
                    row=last_product_row,
                    column=column_number,
                )

                cell.border = Border(
                    bottom=THICK_DARK,
                )

        worksheet.row_dimensions[excel_row].height = 7

    excel_row += 1


# Add a bottom border to the final leader section
if last_product_row is not None:
    for column_number in range(1, 8):
        cell = worksheet.cell(
            row=last_product_row,
            column=column_number,
        )

        cell.border = Border(
            bottom=THICK_DARK,
        )


# --------------------------------------------------
# Apply number formatting
# --------------------------------------------------

for row_number in range(HEADER_ROW + 1, worksheet.max_row + 1):
    for column_number in range(2, 8):
        worksheet.cell(
            row=row_number,
            column=column_number,
        ).number_format = "#,##0"


# --------------------------------------------------
# Set column widths
# --------------------------------------------------

worksheet.column_dimensions["A"].width = 48
worksheet.column_dimensions["B"].width = 14
worksheet.column_dimensions["C"].width = 22
worksheet.column_dimensions["D"].width = 15
worksheet.column_dimensions["E"].width = 15
worksheet.column_dimensions["F"].width = 15
worksheet.column_dimensions["G"].width = 15


# --------------------------------------------------
# Configure row grouping
# --------------------------------------------------

worksheet.sheet_properties.outlinePr.summaryBelow = False
worksheet.sheet_format.outlineLevelRow = 1


# --------------------------------------------------
# Add filter to report headers
# --------------------------------------------------

worksheet.auto_filter.ref = (
    f"A{HEADER_ROW}:G{worksheet.max_row}"
)


# --------------------------------------------------
# Save final workbook
# --------------------------------------------------

workbook.save(OUTPUT_PATH)

print(f"Excel report created: {OUTPUT_PATH}")


