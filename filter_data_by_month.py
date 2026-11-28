import pandas as pd

# ============================================================================
# File Paths
# ============================================================================
suppressed_file = fr"C:\Users\fbfepde\Documents\Temporary\FIG_Suppressed_Vulnerabilities\FIG Suppressed Vulnerabilities_20261007.parquet"
closed_file = fr"C:\Users\fbfepde\Documents\Temporary\FIG_Closed_Vulnerabilities\FIG_Closed_Vulnerabilities_20260901.parquet"

# ============================================================================
# Open suppressed vulnerabilities
# ============================================================================
df_suppressed = pd.read_parquet(suppressed_file)

# ============================================================================
# Open closed vulnerabilities
# ============================================================================
df_closed = pd.read_parquet(closed_file)

# ============================================================================
# Convert date columns
# Adjust column names if necessary
# ============================================================================
df_closed["saltminer.attributes.DateClosed"] = pd.to_datetime(df_closed["saltminer.attributes.DateClosed"], errors="coerce")
df_suppressed["Suppressed Date"] = pd.to_datetime(df_suppressed["Suppressed Date"], format="mixed", errors="coerce")

# ============================================================================
# Get vulnerabilities closed in month of may
# ============================================================================
closed_may = df_closed[df_closed["saltminer.attributes.DateClosed"].dt.month == 7 & df_closed["saltminer.attributes.DateClosed"].dt.year == 7]

# ============================================================================
# Get vulnerabilities closed in month of june
# ============================================================================
closed_june = df_closed[df_closed["saltminer.attributes.DateClosed"].dt.month == 7]

# ============================================================================
# Get vulnerabilities suppressed in month of may
# ============================================================================
suppressed_may = df_suppressed[
    df_suppressed["Suppressed Date"].dt.month == 7
]

# ============================================================================
# Get vulnerabilities suppressed in month of june
# ============================================================================
suppressed_june = df_suppressed[
    df_suppressed["Suppressed Date"].dt.month == 7
]

# ============================================================================
# Combined data for all months and statuses
# ============================================================================
df_closed["Status"] = "Closed"
df_suppressed["Status"] = "Suppressed"

combined_df = pd.concat(
    [df_closed, df_suppressed],
    ignore_index=True,
    sort=False
)

# ============================================================================
# Print vulnerabilities closed or suppressed in may
# ============================================================================
may_combined = pd.concat(
    [closed_may, suppressed_may],
    ignore_index=True,
    sort=False
)

print("\n=== Closed or Suppressed in may ===")
print(f"Count: {len(may_combined):,}")

# ============================================================================
# Print vulnerabilities closed or suppressed in june
# ============================================================================
june_combined = pd.concat(
    [closed_june, suppressed_june],
    ignore_index=True,
    sort=False
)

print("\n=== Closed or Suppressed in june ===")
print(f"Count: {len(june_combined):,}")

# ============================================================================
# Optional detailed counts
# ============================================================================
print("\n--- may ---")
print(f"Closed:      {len(closed_may):,}")
print(f"Suppressed:  {len(suppressed_may):,}")

print("\n--- june ---")
print(f"Closed:      {len(closed_june):,}")
print(f"Suppressed:  {len(suppressed_june):,}")


print("\n=== may Closed Severity ===")
print(
    closed_may["vulnerability.severity"]
    .value_counts(dropna=False)
)

print("\n=== may Suppressed Severity ===")
print(
    suppressed_may["vulnerability.severity"]
    .value_counts(dropna=False)
)

print("\n=== june Closed Severity ===")
print(
    closed_june["vulnerability.severity"]
    .value_counts(dropna=False)
)

print("\n=== june Suppressed Severity ===")
print(
    suppressed_june["vulnerability.severity"]
    .value_counts(dropna=False)
)
