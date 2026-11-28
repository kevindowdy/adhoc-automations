from pathlib import Path
import pandas as pd

username = "fbfepde"  # REPLACE WITH USERNAME

BASE_PATH = Path(
    f"C:/Users/{username}/Downloads"
)

# Process every Excel and CSV file in the folder
files = list(BASE_PATH.glob("*.xlsx")) + list(BASE_PATH.glob("*.csv"))

for filepath in files:

    print(f"Processing: {filepath.name}")

    # Read the file
    if filepath.suffix.lower() == ".xlsx":
        df = pd.read_excel(filepath, dtype=str)
    else:
        df = pd.read_csv(filepath, dtype=str)

    # Replace NaN values in object/string columns with ""
    object_cols = df.select_dtypes(include=["object"]).columns

    date_columns = [
        "saltminer.attributes.Found_Date_Only",
        "saltminer.attributes.DueDate",
        "saltminer.attributes.Last_Scan_Date_Only"
    ]
    
    for col in date_columns:
        df[col] = (
            pd.to_datetime(df[col], errors="coerce").dt.strftime("%m/%d/%Y").fillna("")
            )

    for col in object_cols:
        df[col] = df[col].fillna("").astype(str)

    # Keep the original filename and replace the extension with .parquet
    output_filepath = filepath.with_suffix(".parquet")

    df.to_parquet(output_filepath, index=False)

    print(f"Created: {output_filepath.name}")
