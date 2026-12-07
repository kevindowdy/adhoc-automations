from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, TypedDict

import pandas as pd



LEFT_DATA_PATH = rf"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261207.parquet"
RIGHT_DATA_PATH = rf"C:\Users\fbfepde\Downloads\Copy of Strategic Client Platforms_Crown Jewels.parquet"

left_data = pd.read_parquet(LEFT_DATA_PATH)
right_data = pd.read_parquet(RIGHT_DATA_PATH)

print("Left rows:", len(left_data))
print("Right rows:", len(right_data))

# Create Hash that uniquely identifies specific vulnerabilities 
left_data["Hash"] = (
    left_data["saltminer.inventory_asset.attributes.appmap.apm_number"].astype(str)
    + left_data["saltminer.asset.version"].astype(str)
    + left_data["saltminer.attributes.issue_instance_id"].astype(str)
)

merged = left_data.merge(
    right_data,
    left_on="saltminer.inventory_asset.attributes.appmap.apm_number",
    right_on="APM ID",
    how="left",
)

merged = merged[
    merged["CJ"].isin(
        ["YES"]
    )
].copy()


merged.to_excel(fr"C:\Users\fbfepde\Downloads\merged_data.xlsx", index=False)
