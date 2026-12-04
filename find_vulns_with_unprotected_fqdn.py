from pathlib import Path

import pandas as pd


# ============================================================
# Configuration
# ============================================================


OPEN_VULNERABILITIES_PATH = Path(
    r"C:\Users\fbfepde\Documents\Temporary\FIG_Open_Vulnerabilities\FIG Open Vulnerabilities_20261201.parquet"

)

OUTPUT_PATH = Path(
    r"C:\Users\fbfepde\Documents\Temporary\SQL Injection Data\SQL_Injection_Vulnerability_Data.xlsx"
) 

OUTPUT_FILE = Path(
    r"C:\Users\fbfepde\Documents\Temporary\SQL Injection Data\SQL_Injection_Vulnerability_Data.xlsx"
) 

# ============================================================
# Column names
# ============================================================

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

# ============================================================
# Load data
# ============================================================

print("Loading open vulnerability data...")
open_vulnerabilities = pd.read_parquet(
    OPEN_VULNERABILITIES_PATH
)

print(
    f"Open vulnerability rows loaded: "
    f"{len(open_vulnerabilities):,}"
)

print(fr"columns: {open_vulnerabilities.columns.tolist()}")

sql_injection_vulnerabilities = open_vulnerabilities[
    open_vulnerabilities[VULNERABILITY_NAME_COLUMN].isin(
        SQL_INJECTION_VULNERABILITIES
    )
].copy()

print(
    f"SQL Injection vulnerability rows: "
    f"{len(sql_injection_vulnerabilities):,}"
)

sql_injection_vulnerabilities["Hash"] = (
    sql_injection_vulnerabilities["saltminer.inventory_asset.attributes.appmap.apm_number"] +
    sql_injection_vulnerabilities["saltminer.asset.version"] +
    sql_injection_vulnerabilities["saltminer.attributes.issue_instance_id"]    
)

# ============================================================
# 6. Summary
# ============================================================

print()
print("=" * 60)
print("RESULT SUMMARY")
print("=" * 60)

print(
    f"SQL Injection vulnerabilities and Class 1/Class 2 before APM match: "
    f"{len(sql_injection_vulnerabilities):,}"
)

# ============================================================
# 7. Save result
# ============================================================

print(rf"total: {len(sql_injection_vulnerabilities)}")
sql_injection_vulnerabilities.to_excel(
    OUTPUT_FILE,
    index=False,
)
