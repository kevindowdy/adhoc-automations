from pathlib import Path

import pandas as pd


# --------------------------------------------------
# Load Data
# --------------------------------------------------

apm_data = pd.read_excel(
    rf"C:\Users\fbfepde\Downloads\CMDB_APM_Data.xlsx"
)

people_data = pd.read_excel(
    rf"C:\Users\fbfepde\Downloads\People_Data.xlsx"
)


print("APM rows:", len(apm_data))
print("People rows:", len(people_data))

print("APM columns:", apm_data.columns)
print("People columns:", people_data.columns)


# --------------------------------------------------
# Create Full Name in People Data
# --------------------------------------------------

people_data["Full Name"] = (
    people_data["First Name"].fillna("").astype(str).str.strip()
    + " "
    + people_data["Last Name"].fillna("").astype(str).str.strip()
).str.strip()


# --------------------------------------------------
# Normalize Names for Comparison
# --------------------------------------------------

apm_data["Owner Match Key"] = (
    apm_data["IT Application owner"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.casefold()
)

people_data["People Match Key"] = (
    people_data["Full Name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.casefold()
)


# Select the columns needed from People data
people_lookup = people_data.loc[
    people_data["People Match Key"] != "",
    ["People Match Key", "MC", "MC-1", "MC-2", "MC-3", "Business Group", "Business Division", "Reporting Division"]
].drop_duplicates(subset=["People Match Key"])


# Merge People data into APM data
apm_data = apm_data.merge(
    people_lookup,
    left_on="Owner Match Key",
    right_on="People Match Key",
    how="left",
    validate="many_to_one"
)

# Create Match Status
apm_data["Match Status"] = (
    apm_data["People Match Key"]
    .notna()
    .map({
        True: "MATCHED",
        False: "NOT MATCHED"
    })
)

# --------------------------------------------------
# Generate Summary
# --------------------------------------------------

total_apms = len(apm_data)

matched_apms = (
    apm_data["Match Status"] == "MATCHED"
).sum()

unmatched_apms = (
    apm_data["Match Status"] == "NOT MATCHED"
).sum()


print("\n--- Match Summary ---")
print("Total APMs:", total_apms)
print("Matched APMs:", matched_apms)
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
# Export Results
# --------------------------------------------------

output_path = Path(
    r"C:\Users\fbfepde\Downloads\CMDB_Owner_Validation.xlsx"
)

with pd.ExcelWriter(output_path, engine="openpyxl") as writer:

    # All APM records with match status
    apm_data.drop(
        columns=["Owner Match Key"]
    ).to_excel(
        writer,
        sheet_name="APM Validation",
        index=False
    )

    # Unique IT application owners
    unique_owners.to_excel(
        writer,
        sheet_name="Unique Owners",
        index=False
    )

    # Unmatched APM records
    apm_data.loc[
        apm_data["Match Status"] == "NOT MATCHED"
    ].drop(
        columns=["Owner Match Key"]
    ).to_excel(
        writer,
        sheet_name="Unmatched APMs",
        index=False
    )


print(f"\nResults exported to: {output_path}")
