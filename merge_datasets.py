from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, TypedDict

import pandas as pd


PRODUCT_LIST_PATH = rf"C:\Users\fbfepde\Downloads\Copy of u_app_services_and_bus_apps (1).xlsx"
OPEN_VULNERABILITIES_PATH = rf"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261106.parquet"

left_data = pd.read_parquet(OPEN_VULNERABILITIES_PATH)
right_data = pd.read_excel(PRODUCT_LIST_PATH, sheet_name="Page 1")

# Right-join so every MAP appears even if its Issue ID is not found
merged = left_data.merge(
    right_data,
    left_on="saltminer.inventory_asset.attributes.appmap.apm_number",
    right_on="APM Number",
    how="left",
)

print("Left rows:", len(left_data))
print("Right rows:", len(right_data))

print("Duplicate APM rows on right:")
print(right_data["APM Number"].duplicated().sum())

print("\nMost common APM Numbers on right:")
print(right_data["APM Number"].value_counts().head(100))

# merged.to_excel(fr"C:\Users\fbfepde\Downloads\merged_data.xlsx")
