from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, TypedDict

import pandas as pd


# Open parquet data files
closed_vulnerabilities = pd.read_parquet(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20261123.parquet")
open_vulnerabilities = pd.read_parquet(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261123.parquet")
suppressed_vulnerabilities = pd.read_csv(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Suppressed_Vulnerabilities\FIG Suppressed Vulnerabilities_20261123.csv")

# Combine vulnerability data
combined_vulnerabilities = pd.concat(
    [closed_vulnerabilities, open_vulnerabilities, suppressed_vulnerabilities],
    ignore_index=True
)

# Create Hash
combined_vulnerabilities["Hash"] = (
    combined_vulnerabilities["saltminer.inventory_asset.attributes.appmap.apm_number"].astype(str)
    + combined_vulnerabilities["saltminer.asset.version"].astype(str)
    + combined_vulnerabilities["saltminer.attributes.issue_instance_id"].astype(str)
)

RIGHT_DATA_PATH = rf"C:\Users\fbfepde\Downloads\FPs for Cognition 1.xlsx"
LEFT_DATA_PATH = rf"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261123.parquet"

# left_data = pd.read_parquet(LEFT_DATA_PATH)
right_data = pd.read_excel(RIGHT_DATA_PATH)

# # Create Hash
# left_data["Hash"] = (
#     left_data["saltminer.inventory_asset.attributes.appmap.apm_number"].astype(str)
#     + left_data["saltminer.asset.version"].astype(str)
#     + left_data["saltminer.attributes.issue_instance_id"].astype(str)
# )

# Right-join so every MAP appears even if its Issue ID is not found
merged = right_data.merge(
    combined_vulnerabilities,
    left_on="Hash",
    right_on="Hash",
    how="left",
)

print("Left rows:", len(combined_vulnerabilities))
print("Right rows:", len(right_data))


merged.to_excel(fr"C:\Users\fbfepde\Downloads\merged_data.xlsx", index=False)
