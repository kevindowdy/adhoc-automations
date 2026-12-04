import pandas as pd

# ============================================================================
# File Paths
# ============================================================================
closed_file = fr"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20261119.parquet"

# ============================================================================
# Open closed vulnerabilities
# ============================================================================
df_closed = pd.read_parquet(closed_file)

df_closed = df_closed[
    df_closed["saltminer.inventory_asset.attributes.appmap.business_group"].isin(
        ['Issuer Solutions', 'Financial Institutions Group']
    )
].copy()

# ============================================================================
# Convert date columns
# Adjust column names if necessary
# ============================================================================
df_closed["saltminer.attributes.DateClosed"] = pd.to_datetime(df_closed["saltminer.attributes.DateClosed"], errors="coerce")

# ============================================================================
# Get vulnerabilities closed in month of may
# ============================================================================

for month in range(9,10):

    closed_in_month = df_closed[df_closed["saltminer.attributes.DateClosed"].dt.month == month]

    print(rf"--- {month}/2026 ---")
    print(f"Closed:      {len(closed_in_month):,}")

    closed_in_month.to_excel(
        rf"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\Count_Closed_Vulnerabilities_2026{month:02d}.xlsx",
        index=False
    )

