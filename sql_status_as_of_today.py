import pandas as pd

# Open parquet data files
closed_vulnerabilities = pd.read_parquet(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20261203.parquet")
open_vulnerabilities = pd.read_parquet(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261203.parquet")
suppressed_vulnerabilities = pd.read_csv(rf"C:\Users\fbfepde\Documents\Temporary\FIG_Suppressed_Vulnerabilities\FIG Suppressed Vulnerabilities_20261202.csv")
latest_tracker = pd.read_excel(rf"C:\Users\fbfepde\Documents\Temporary\SQL Injection Data\OLD_SQL_Injection_Tracker.xlsx", sheet_name="Tracker")

# Add status column since missing in open vulnerability data
open_vulnerabilities["saltminer.attributes.Status"] = "Open"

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

# Keep every row from latest_tracker and bring in matching vulnerability data
latest_tracker = latest_tracker.merge(
    combined_vulnerabilities,
    on="Hash",
    how="left"
)

# Export selected columns
latest_tracker[["Hash", "saltminer.attributes.Status"]].to_excel(
    rf"C:\Users\fbfepde\Documents\Temporary\Temp\status-as-of-20261203.xlsx",
    index=False
)
