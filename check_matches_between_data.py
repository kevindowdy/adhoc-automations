from pathlib import Path
import pandas as pd


# --------------------------------------------------
# Load Data
# --------------------------------------------------

apm_data = pd.read_excel(
    r"C:\Users\fbfepde\Downloads\All_APMs_Data 20261216.xlsx"
)

people_data = pd.read_excel(
    r"C:\Users\fbfepde\Downloads\All_People_Data 2021216.xlsx"
)

print("APM rows:", len(apm_data))
print("People rows:", len(people_data))

print("APM columns:", apm_data.columns)
print("People columns:", people_data.columns)


# --------------------------------------------------
# Normalize Email Addresses for Comparison
# --------------------------------------------------

apm_data["Owner Match Key"] = (
    apm_data["Email"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.casefold()
)

people_data["People Match Key"] = (
    people_data["Email"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.casefold()
)


# --------------------------------------------------
# Normalize Employee IDs
# --------------------------------------------------

people_data["Employee ID Match Key"] = (
    people_data["Employee ID"]
    .astype("string")
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
)

# Extract Employee ID from FEADremoved.com addresses only
apm_data["Employee ID Match Key"] = (
    apm_data["Owner Match Key"]
    .str.extract(
        r"^(\d+)@feadremoved\.com$",
        expand=False
    )
)


# --------------------------------------------------
# Define Insight Columns
# --------------------------------------------------

insight_columns = [
    "MC",
    "MC-1",
    "MC-2",
    "MC-3",
    "Business Group",
    "Business Division",
    "Reporting Division"
]


# --------------------------------------------------
# Remove *Undefined Values from Insight MC Fields
# --------------------------------------------------

insight_mc_columns = [
    "MC",
    "MC-1",
    "MC-2",
    "MC-3"
]

people_data[insight_mc_columns] = (
    people_data[insight_mc_columns]
    .replace(
        r"(?i)^\s*\*Undefined\s*$",
        pd.NA,
        regex=True
    )
)


# --------------------------------------------------
# Create Email Lookup
# --------------------------------------------------

email_lookup = people_data.loc[
    people_data["People Match Key"] != "",
    ["People Match Key"] + insight_columns
].drop_duplicates(subset=["People Match Key"])

# Add Insight prefix
email_lookup = email_lookup.rename(
    columns={
        col: f"Insight {col}"
        for col in insight_columns
    }
)


# --------------------------------------------------
# Primary Match: Email
# --------------------------------------------------

apm_data = apm_data.merge(
    email_lookup,
    left_on="Owner Match Key",
    right_on="People Match Key",
    how="left",
    validate="many_to_one"
)

# Initialize match status
apm_data["Match Status"] = "NOT MATCHED"

# Identify email matches
email_matched = apm_data["People Match Key"].notna()

apm_data.loc[
    email_matched,
    "Match Status"
] = "MATCHED BY EMAIL"


# --------------------------------------------------
# Create Employee ID Lookup
# --------------------------------------------------

employee_lookup = people_data.loc[
    people_data["Employee ID Match Key"].notna()
    & (people_data["Employee ID Match Key"] != ""),
    ["Employee ID Match Key"] + insight_columns
].drop_duplicates(subset=["Employee ID Match Key"])

# Rename fallback fields
employee_lookup = employee_lookup.rename(
    columns={
        col: f"Fallback {col}"
        for col in insight_columns
    }
)


# --------------------------------------------------
# Fallback Match: Employee ID
# --------------------------------------------------

apm_data = apm_data.merge(
    employee_lookup,
    on="Employee ID Match Key",
    how="left",
    validate="many_to_one"
)

# Identify records eligible for fallback matching
fallback_matched = (
    (apm_data["Match Status"] == "NOT MATCHED")
    & apm_data["Employee ID Match Key"].notna()
    & apm_data["Employee ID Match Key"].isin(
        employee_lookup["Employee ID Match Key"]
    )
)

# Populate Insight fields using Employee ID fallback
for col in insight_columns:

    insight_col = f"Insight {col}"
    fallback_col = f"Fallback {col}"

    apm_data.loc[
        fallback_matched,
        insight_col
    ] = (
        apm_data.loc[
            fallback_matched,
            fallback_col
        ]
    )

# Update match status
apm_data.loc[
    fallback_matched,
    "Match Status"
] = "MATCHED BY EMPLOYEE ID"

# Remove temporary fallback columns
apm_data = apm_data.drop(
    columns=[
        f"Fallback {col}"
        for col in insight_columns
    ]
)


# --------------------------------------------------
# Generate Match Summary
# --------------------------------------------------

total_apms = len(apm_data)

matched_by_email = (
    apm_data["Match Status"] == "MATCHED BY EMAIL"
).sum()

matched_by_employee_id = (
    apm_data["Match Status"] == "MATCHED BY EMPLOYEE ID"
).sum()

unmatched_apms = (
    apm_data["Match Status"] == "NOT MATCHED"
).sum()

matched_apms = (
    matched_by_email
    + matched_by_employee_id
)

print("\n--- Match Summary ---")
print("Total APMs:", total_apms)
print("Matched by Email:", matched_by_email)
print("Matched by Employee ID:", matched_by_employee_id)
print("Total Matched APMs:", matched_apms)
print("Unmatched APMs:", unmatched_apms)


# --------------------------------------------------
# Identify Unique IT Application Owners
# --------------------------------------------------

unique_owners = (
    apm_data[
        ["IT Application owner", "Match Status"]
    ]
    .drop_duplicates()
    .sort_values("IT Application owner")
)


# --------------------------------------------------
# Check if CMDB Leadership Matches Insight
# --------------------------------------------------

mc_comparison = apm_data.copy()

for level in ["MC-3", "MC-2", "MC-1", "MC"]:

    insight_col = f"Insight {level}"
    comparison_col = f"{level} Comparison"

    original = (
        mc_comparison[level]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.casefold()
    )

    insight = (
        mc_comparison[insight_col]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.casefold()
    )

    mc_comparison[comparison_col] = (
        original == insight
    ).map({
        True: "MATCH",
        False: "MISMATCH"
    })


# --------------------------------------------------
# Overall MC Comparison Status
# --------------------------------------------------

comparison_columns = [
    "MC-3 Comparison",
    "MC-2 Comparison",
    "MC-1 Comparison",
    "MC Comparison"
]

match_count = (
    mc_comparison[comparison_columns]
    .eq("MATCH")
    .sum(axis=1)
)

mc_comparison["Overall MC Comparison"] = match_count.map(
    lambda count: (
        "ALL MATCHED" if count == 4
        else "PARTIALLY MATCHED" if count > 0
        else "NONE MATCHED"
    )
)


# --------------------------------------------------
# Export Results
# --------------------------------------------------

output_path = Path(
    r"C:\Users\fbfepde\Downloads\CMDB_Owner_Validation as of 20261216.xlsx"
)

with pd.ExcelWriter(output_path, engine="openpyxl") as writer:

    # --------------------------------------------------
    # APM Data
    # --------------------------------------------------

    apm_data[
        [
            'Division',
            'Number',
            'AppMap UAID',
            'Application Class',
            'Name',
            'Install Status',
            'Architecture type',
            'Technology stack',
            'Install type',
            'Cloud Service Provider',
            'Cloud Service Provider Type',
            'Vendor',
            'Business Owner',
            'AppOps Owner',
            'Email.4',
            'Application SME',
            'Support group',
            'Exclude from DR Test',
            'Exclusion Reason',
            'Application type',
            'Email.2',
            'Email',
            'Active',
            'Email.1',
            'Email.3',
            'IT Application owner',

            'Match Status',
            'Employee ID Match Key',

            'MC-3',
            'Insight MC-3',

            'MC-2',
            'Insight MC-2',

            'MC-1',
            'Insight MC-1',

            'MC',
            'Insight MC'
        ]
    ].to_excel(
        writer,
        sheet_name="APM Data",
        index=False
    )

    # --------------------------------------------------
    # All People
    # --------------------------------------------------

    people_data[
        [
            'Employee ID',
            'First Name',
            'Last Name',
            'Employee Status',
            'Email',
            'Job Title',
            'Employee Type',
            'Manager Name',
            'MC',
            'MC-1',
            'MC-2',
            'MC-3',
            'Hired On',
            'Business Group',
            'Business Division',
            'Reporting Division'
        ]
    ].to_excel(
        writer,
        sheet_name="All People",
        index=False
    )

    # --------------------------------------------------
    # MC Comparison
    # --------------------------------------------------

    mc_comparison[
        [
            "Number",
            "Name",
            "IT Application owner",
            "Email",
            "Employee ID Match Key",
            "Match Status",

            "MC-3",
            "Insight MC-3",
            "MC-3 Comparison",

            "MC-2",
            "Insight MC-2",
            "MC-2 Comparison",

            "MC-1",
            "Insight MC-1",
            "MC-1 Comparison",

            "MC",
            "Insight MC",
            "MC Comparison",

            "Overall MC Comparison"
        ]
    ].to_excel(
        writer,
        sheet_name="MC Comparison",
        index=False
    )


print(f"\nResults exported to: {output_path}")
