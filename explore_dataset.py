from pathlib import Path
import pandas as pd

username = "fbfepde"  # REPLACE WITH USERNAME

FILE_PATH = Path(
    f"C:/Users/{username}/Downloads/FIG Open Vulnerabilities_20261125.xlsx"
)

data = pd.read_excel(FILE_PATH)

print(data.columns)
