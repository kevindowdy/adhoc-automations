from pathlib import Path
import pandas as pd

username = "fbfepde"  # REPLACE WITH USERNAME

BASE_PATH = Path(
    f"C:/Users/{username}/Downloads/"
)

# Process every Excel and CSV file in the folder
# files = list(BASE_PATH.glob("*.xlsx")) + list(BASE_PATH.glob("*.csv"))

print(BASE_PATH)
# Process every file with this name 
files = list(BASE_PATH.glob("Copy of Strategic Client Platforms_Crown Jewels.xlsx"))

print(fr"files: {files}")

for filepath in files:

    print(f"Processing: {filepath.name}")

    # Read the file
    if filepath.suffix.lower() == ".xlsx":
        df = pd.read_excel(filepath, dtype=str)
    else:
        df = pd.read_csv(filepath, dtype=str)

    # Replace NaN values in object/string columns with ""
    object_cols = df.select_dtypes(include=["object"]).columns

    # date_columns = [
    #     "saltminer.attributes.Found_Date_Only",
    #     "saltminer.attributes.DueDate",
    #     "saltminer.attributes.Last_Scan_Date_Only"
    # ]
    
    # for col in date_columns:
    #     df[col] = (
    #         pd.to_datetime(df[col], errors="coerce").dt.strftime("%m/%d/%Y").fillna("")
    #         )

    for col in object_cols:
        df[col] = df[col].fillna("").astype(str)

    # Keep the original filename and replace the extension with .parquet
    output_filepath = filepath.with_suffix(".parquet")

    df.to_parquet(output_filepath, index=False)

    print(f"Created: {output_filepath.name}")

#####################

# from pathlib import Path
# import pandas as pd

# username = "fbfepde"  # REPLACE WITH USERNAME

# BASE_PATH = Path(
#     f"C:/Users/{username}/Downloads"
# )

# # Each date is processed independently
# dates = [
#     "20260101"
#     # "20260201",
#     # "20260301",
#     # "20260401",
#     # "20260501",
#     # "20260601",
#     # "20260701",
#     # "20260801",
#     # "20260901",
#     # "20261001",
#     # "20261101",
# ]

# # Columns containing both date and time
# datetime_columns = [
#     "Last found",
#     "Last found.1",
#     "Deferral date",
#     "Last opened",
#     "Due Date",
# ]

# # Date-only columns
# date_columns = [
#     "CISA due date",
# ]


# for date in dates:

#     print(f"\n{'=' * 60}")
#     print(f"Processing date: {date}")
#     print(f"{'=' * 60}")

#     # Find every workbook matching this date
#     files = list(BASE_PATH.glob(f"*{date}.xlsx"))

#     print(f"Matching files: {len(files)}")

#     # DataFrames are reset for each date so dates are not combined
#     dataframes = []

#     for filepath in files:

#         print(f"\nProcessing: {filepath.name}")

#         # Read every sheet in the workbook
#         sheets = pd.read_excel(
#             filepath,
#             sheet_name=None,
#             dtype=str
#         )

#         for sheet_name, df in sheets.items():

#             print(f"  Processing sheet: {sheet_name}")

#             # Pandas automatically makes duplicate column names unique.
#             # For example:
#             # Last found
#             # Last found.1

#             # Convert date/time columns to actual datetime values
#             for col in datetime_columns:
#                 if col in df.columns:
#                     df[col] = pd.to_datetime(
#                         df[col],
#                         errors="coerce"
#                     )

#             # Convert date-only columns to actual datetime values
#             # normalize() sets the time component to 00:00:00
#             for col in date_columns:
#                 if col in df.columns:
#                     df[col] = (
#                         pd.to_datetime(
#                             df[col],
#                             errors="coerce"
#                         )
#                         .dt.normalize()
#                     )

#             # Replace NaN values in remaining object/string columns with ""
#             object_cols = df.select_dtypes(
#                 include=["object"]
#             ).columns

#             for col in object_cols:
#                 df[col] = df[col].fillna("").astype(str)

#             # Add this sheet to this date's data
#             dataframes.append(df)

#             print(f"  Rows: {len(df):,}")

#     # Combine and save ONLY the files/sheets for this date
#     if dataframes:

#         on_prem = pd.concat(
#             dataframes,
#             ignore_index=True
#         )

#         output_filepath = (
#             BASE_PATH / f"on-prem-{date}.parquet"
#         )

#         output_filepath_excel = (
#             BASE_PATH / f"on-prem-{date}.xlsx"
#         )
#         on_prem.to_parquet(
#             output_filepath,
#             index=False
#         )

#         on_prem.to_excel(
#             output_filepath_excel,
#             index=False
#         )

#         print(f"\nCreated: {output_filepath.name}")
#         print(f"Final row count: {len(on_prem):,}")

#     else:

#         print(f"\nNo matching files found for {date}")
