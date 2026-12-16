from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, TypedDict

import pandas as pd




left_data = pd.read_excel(rf"C:\Users\fbfepde\Documents\Temporary\Temp\tracked-sql-vulnerabilities-status-as-of-20261216.xlsx")
right_data = pd.read_excel(rf"C:\Users\fbfepde\Documents\Temporary\SQL Injection Data\OPEN_SQL_Injection_Vulnerability_Data_20261216.xlsx")

print("Left rows:", len(left_data))
print("Right rows:", len(right_data))
print("Left columns: ", left_data.columns)
print("Right columns: ", right_data.columns)

# Create Hash that uniquely identifies specific vulnerabilities 
# left_data["Hash"] = (
#     left_data["saltminer.inventory_asset.attributes.appmap.apm_number"].astype(str)
#     + left_data["saltminer.asset.version"].astype(str)
#     + left_data["saltminer.attributes.issue_instance_id"].astype(str)
# )

left_data["Tracked"] = "YES"

merged = left_data.merge(
    right_data,
    left_on="Hash",
    right_on="Hash",
    how="right",
)


merged.to_excel(fr"C:\Users\fbfepde\Downloads\merged_data.xlsx", index=False)
