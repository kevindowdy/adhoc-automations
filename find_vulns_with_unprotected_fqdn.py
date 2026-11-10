from pathlib import Path

import pandas as pd


# ============================================================
# Configuration
# ============================================================

FQDN_DATA_PATH = Path(
    r"C:\Users\fbfepde\Downloads\fqdn_data.xlsx"
)

OPEN_VULNERABILITIES_PATH = Path(
    r"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261110.parquet"

)

OUTPUT_PATH = Path(
    r"C:\Users\fbfepde\Downloads\fqdn_sql_injection_vulnerabilities.xlsx"
)


# ============================================================
# Column names
# ============================================================

FQDN_APM_COLUMN = "Application ID"
FQDN_PROTECTION_COLUMN = "Protection Level"

VULNERABILITY_APM_COLUMN = (
    "saltminer.inventory_asset.attributes.appmap.apm_number"
)

VULNERABILITY_NAME_COLUMN = "vulnerability.name"


# ============================================================
# SQL Injection vulnerability names
# ============================================================

SQL_INJECTION_VULNERABILITIES = [
    "SQL Injection",
    "SQL Injection: Poor Validation",
    "SQL Injection: Hibernate",
    "SQL Injection: Persistence",
    "SQL Injection: NHibernate",
]

FQDN_VULNERABLE_STATUSES = [
    "Not_Behind_WAF",
    "Needs_Protection_Adjustment",
]


# ============================================================
# Load data
# ============================================================

print("Loading FQDN data...")
fqdn_data = pd.read_excel(FQDN_DATA_PATH)

print("Loading open vulnerability data...")
open_vulnerabilities = pd.read_parquet(
    OPEN_VULNERABILITIES_PATH
)

print(f"FQDN rows loaded: {len(fqdn_data):,}")
print(
    f"Open vulnerability rows loaded: "
    f"{len(open_vulnerabilities):,}"
)


# ============================================================
# 1. Filter FQDNs that are not protected / partially protected
# ============================================================
#
# IMPORTANT:
# This assumes Protection Level contains values such as:
#
#   Protected
#   Partially Protected
#   Not Protected
#
# If your actual column/value names differ, update this section.
#

unprotected_fqdn_data = fqdn_data[
    fqdn_data[FQDN_PROTECTION_COLUMN].isin(
        FQDN_VULNERABLE_STATUSES
    )
].copy()

print(
    f"Not/partially protected FQDN rows: "
    f"{len(unprotected_fqdn_data):,}"
)


# ============================================================
# 2. Get unique APMs from the filtered FQDN data
# ============================================================

fqdn_apms = (
    unprotected_fqdn_data[[FQDN_APM_COLUMN]]
    .dropna()
    .drop_duplicates()
    .copy()
)

print(
    f"Unique FQDN APMs: "
    f"{len(fqdn_apms):,}"
)


# ============================================================
# 3. Filter open vulnerabilities for SQL Injection AND CLASS
# ============================================================

class_1_2_vulnerabilities = open_vulnerabilities[
    open_vulnerabilities["saltminer.inventory_asset.attributes.appmap.class"].isin(
        ["Class 1", "Class 2"]
    )
].copy()


sql_injection_vulnerabilities = class_1_2_vulnerabilities[
    class_1_2_vulnerabilities[VULNERABILITY_NAME_COLUMN].isin(
        SQL_INJECTION_VULNERABILITIES
    )
].copy()

print(
    f"SQL Injection vulnerability on Class 1/Class 2 rows: "
    f"{len(sql_injection_vulnerabilities):,}"
)


# ============================================================
# 4. Normalize APM numbers before matching
# ============================================================
#
# This avoids mismatches caused by Excel/parquet datatype
# differences, whitespace, etc.
#

fqdn_apms[FQDN_APM_COLUMN] = (
    fqdn_apms[FQDN_APM_COLUMN]
    .astype("string")
    .str.strip()
)

sql_injection_vulnerabilities[VULNERABILITY_APM_COLUMN] = (
    sql_injection_vulnerabilities[VULNERABILITY_APM_COLUMN]
    .astype("string")
    .str.strip()
)


# ============================================================
# 5. Merge SQL Injection vulnerabilities with FQDN APMs
# ============================================================
#
# INNER JOIN is intentional.
#
# Only vulnerabilities whose SaltMiner APM number matches an
# Application ID in the filtered FQDN population are retained.
#
# One FQDN APM can therefore return:
#
#   0 vulnerabilities
#   1 vulnerability
#   multiple vulnerabilities
#
# APMs with zero vulnerabilities will not appear in this output.
#

result = sql_injection_vulnerabilities.merge(
    fqdn_apms,
    left_on=VULNERABILITY_APM_COLUMN,
    right_on=FQDN_APM_COLUMN,
    how="inner",
)


# ============================================================
# 6. Summary
# ============================================================

print()
print("=" * 60)
print("RESULT SUMMARY")
print("=" * 60)

print(
    f"Unique FQDN APMs considered: "
    f"{len(fqdn_apms):,}"
)

print(
    f"SQL Injection vulnerabilities and Class 1/Class 2 before APM match: "
    f"{len(sql_injection_vulnerabilities):,}"
)

print(
    f"SQL Injection vulnerabilities and Class 1/Class 2 matching FQDN APMs: "
    f"{len(result):,}"
)

print(
    f"Unique APMs with matching vulnerabilities: "
    f"{result[VULNERABILITY_APM_COLUMN].nunique():,}"
)


# ============================================================
# 7. Save result
# ============================================================

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True,
)

result.to_excel(
    OUTPUT_PATH,
    index=False,
)

print()
print(f"Saved output to:")
print(OUTPUT_PATH)

sql_injection_vulnerabilities.to_excel(
    r"C:\Users\fbfepde\Downloads\sql_injection_vulnerabilities_in_internet_facing_apps.xlsx",
    index=False,
)
