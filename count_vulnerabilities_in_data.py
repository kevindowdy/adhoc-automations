import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, TypedDict

import pandas as pd

BASE_PATH = Path(r"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities")

INPUT_FILES = [
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260102.xlsx", "month": "January"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260202.xlsx", "month": "February"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260302.xlsx", "month": "March"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260401.xlsx", "month": "April"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260504.xlsx", "month": "May"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260601.xlsx", "month": "June"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260701.xlsx", "month": "July"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260803.xlsx", "month": "August"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20260901.xlsx", "month": "September"},
    # {"filePath": fr"{BASE_PATH}\FIG Open Vulnerabilities_20261030.parquet", "month": "10/30/2026"},
    {"filePath": fr"{BASE_PATH}\FIG_Closed_Vulnerabilities_20261112.parquet", "month": "11/12/2026"},
]

OUTPUT_FILE = "data/output/filtered_vulnerabilities.xlsx"

"""
    These filters work for any combination of string values you are searching for.
    Results may differ when searching for dates values
"""
FILTERS = {
    # "saltminer.inventory_asset.attributes.appmap.apm_number": ["APM0001026", "APM0001024"],
    # "vulnerability.severity": ["Critical", "High"],
    # "saltminer.attributes.DaysPastDue": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30"]
    "saltminer.inventory_asset.attributes.appmap.business_group": ["Issuer Solutions", "Financial Institutions Group"]
}


def filter_vulnerabilities(df):
    mask = pd.Series(True, index=df.index)

    for column, values in FILTERS.items():
        mask &= df[column].isin(values)

    return df[mask]


def main():

    # Count all individual vulnerabilities in each input file
    for input in INPUT_FILES:

        print(f"Processing file: {input['filePath']}")
        dataframe = pd.read_parquet(input["filePath"])

        print(f"Total vulnerabilities in file: {len(dataframe)}")

        print(f"Applying filters for file")
        filtered_df = filter_vulnerabilities(dataframe)

        print(f"Filtered vulnerabilities in file: {len(filtered_df)}")
        print(f"Month: {input['month']}, Count: {len(filtered_df)}")

        # Print the columns and unique values in the filtered DataFrame for verification (useful for debugging large datasets)
        # columns = filtered_df.columns.tolist()
        # print(f"Columns in filtered file: {columns}")

        unique_values_in_column = filtered_df["saltminer.inventory_asset.attributes.appmap.business_group"].unique()
        print(f"Unique values in 'saltminer.inventory_asset.attributes.appmap.business_group' column: {unique_values_in_column}")

        # Write filtered vulnerabilities to the output Excel file
        try:
            with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
                filtered_df.to_excel(writer, index=False)
        except Exception as e:
            print(f"Issues found: {e}   File: {input['filePath']}")

if __name__ == "__main__":
    main()
