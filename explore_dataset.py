from pathlib import Path
import pandas as pd

username = "fbfepde"  # REPLACE WITH USERNAME

FILE_PATH = Path(
    f"C:/Users/{username}/Downloads/Copy of Strategic Client Platforms_Crown Jewels.parquet"
)

# c:\Users\fbfepde\Downloads\on-prem-20261101.parquet
# c:\Users\fbfepde\Downloads\on-prem-20260201.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260301.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260401.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260501.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260601.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260701.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260801.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20260901.parquet 
# c:\Users\fbfepde\Downloads\on-prem-20261001.parquet

data = pd.read_parquet(FILE_PATH)

print(data.columns.tolist())

print(len(data))
