import pandas as pd
from pathlib import Path
from datetime import datetime


# Current date in YYYYMMDD format
current_date = datetime.now().strftime("%Y%m%d")


# Base MFA Data Path
base_path = Path(
    r"C:\Users\fbfepde\Documents\Temporary\MFA_Data"
)


# MFA Data Path from Insight
latest_mfa_data_path = base_path / f"MFA_COMPLIANCE_{current_date}.csv"


# Latest MFA Compliance Tracker from SharePoint
latest_tracker_path = base_path / "MFA_TRACKER_LATEST.xlsx"


# Output data path
output_data_path = base_path / f"MFA_Tracker_{current_date}.xlsx"


# Open latest MFA data
latest_mfa_data = pd.read_csv(
    latest_mfa_data_path,
    dtype=str
)


# Open latest MFA tracker
latest_tracker = pd.read_excel(
    latest_tracker_path,
    dtype=str
)


# Remove extra spaces from column names
latest_mfa_data.columns = latest_mfa_data.columns.str.strip()
latest_tracker.columns = latest_tracker.columns.str.strip()


# Rename columns from the latest MFA data
column_renames = {
    "Application ID": "APM",
    "App Owner": "Application Owner",
    "App Owner MC-2": "MC-2",
    "App Owner MC-3": "MC-3",
}


# Apply the column renames
latest_mfa_data = latest_mfa_data.rename(columns=column_renames)


# Columns required from the latest MFA data
mfa_columns_to_keep = [
    "APM",
    "Application Name",
    "Status",
    "Application Owner",
    "MC-2",
    "MC-3",
]


# Keep only the required latest MFA columns
latest_mfa_data = latest_mfa_data[mfa_columns_to_keep].copy()


# Columns required from the existing tracker
tracker_columns_to_keep = [
    "APM",
    "Comments",
    "MAP ID",
    "Due Date",
]


# Keep only the tracker columns needed for the merge
latest_tracker = latest_tracker[tracker_columns_to_keep].copy()


# Clean the APM values in both files
latest_mfa_data["APM"] = latest_mfa_data["APM"].str.strip()
latest_tracker["APM"] = latest_tracker["APM"].str.strip()


# Remove tracker rows that do not have an APM
latest_tracker = latest_tracker.dropna(subset=["APM"])


# Keep one tracker row per APM to prevent duplicate output rows
latest_tracker = latest_tracker.drop_duplicates(
    subset=["APM"],
    keep="last"
)


# Merge the latest MFA data with the existing tracker
# The left merge keeps every APM from the latest MFA data
output_data = latest_mfa_data.merge(
    latest_tracker,
    on="APM",
    how="left",
    validate="many_to_one"
)


# Set the final output column order
output_columns = [
    "APM",
    "Application Name",
    "Status",
    "Application Owner",
    "MC-2",
    "MC-3",
    "MAP ID",
    "Comments",
    "Due Date",
]

output_data = output_data[output_columns]


# Sort the output by APM
output_data = output_data.sort_values(
    by="APM",
    na_position="last"
)

# Convert Due Date to MM/DD/YYYY string format
output_data["Due Date"] = (
    pd.to_datetime(output_data["Due Date"], errors="coerce")
    .dt.strftime("%m/%d/%Y")
)

# Save the updated MFA tracker
output_data.to_excel(
    output_data_path,
    index=False
)


print(f"MFA tracker created successfully: {output_data_path}")
print(f"Total latest MFA records: {len(output_data):,}")
print(
    "Records with existing tracker data: "
    f"{output_data['MAP ID'].notna().sum():,}"
)
