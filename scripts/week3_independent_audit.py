
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
OUTPUT_DIR = os.path.join(REPORTS_DIR, "week3_independent_audit")

os.makedirs(OUTPUT_DIR, exist_ok=True)

files = [
    "store_viability_rankings.csv",
    "pedestrian_catchment_radii.csv",
    "cross_shopping_affinity_matrix.csv",
    "store_cannibalization_risk.csv",
    "catchment_monetization_estimates.csv"
]

audit_results = []

def check_range(df, column, minimum=None, maximum=None, strictly_positive=False):
    if column not in df.columns:
        return False

    values = pd.to_numeric(df[column], errors="coerce")

    if values.isnull().any():
        return False

    if minimum is not None and not (values >= minimum).all():
        return False

    if maximum is not None and not (values <= maximum).all():
        return False

    if strictly_positive and not (values > 0).all():
        return False

    return True


print("\n========== WEEK 3 ADVANCED DATA AUDIT ==========\n")

for filename in files:
    path = os.path.join(REPORTS_DIR, filename)

    if not os.path.exists(path):
        print(f"Missing file: {filename}")
        continue

    df = pd.read_csv(path)

    result = {
        "file_name": filename,
        "row_count": len(df),
        "missing_cells": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    }

    checks = {}

    if filename == "store_viability_rankings.csv":
        checks["SVI score"] = check_range(
            df, "store_viability_index", 0, 100
        )
        for col in [
            "score_volume", "score_stability",
            "score_weekend_surge", "score_precinct_synergy"
        ]:
            checks[col] = check_range(df, col, 0, 100)

    elif filename == "cross_shopping_affinity_matrix.csv":
        checks["Forward propensity"] = check_range(
            df, "forward_propensity", 0, 1
        )
        checks["Reverse propensity"] = check_range(
            df, "reverse_propensity", 0, 1
        )

    elif filename == "store_cannibalization_risk.csv":
        checks["Risk index"] = check_range(
            df, "cannibalization_risk_index", 0, 100
        )
        checks["Distance"] = check_range(
            df, "distance_meters", 0
        )

    elif filename == "pedestrian_catchment_radii.csv":
        checks["Effective capture"] = check_range(
            df, "effective_capture_potential", 0
        )
        checks["Gravity accessibility"] = check_range(
            df, "spatial_gravity_accessibility", 0
        )

    elif filename == "catchment_monetization_estimates.csv":
        for col in [
            "monthly_paying_customers",
            "estimated_monthly_turnover_aud",
            "estimated_annual_turnover_aud",
            "sustainable_monthly_rent_aud",
            "sustainable_annual_rent_aud",
            "rent_per_sqm_annual_aud"
        ]:
            checks[col] = check_range(df, col, 0)

    result["range_checks_passed"] = sum(checks.values())
    result["range_checks_total"] = len(checks)
    result["range_check_details"] = str(checks)

    basic_pass = (
        result["missing_cells"] == 0
        and result["duplicate_rows"] == 0
    )

    result["status"] = (
        "PASS" if basic_pass and all(checks.values()) else "REVIEW"
    )

    audit_results.append(result)

    print(f"\nFile: {filename}")
    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'REVIEW'}")

    print(f"Overall status: {result['status']}")

summary = pd.DataFrame(audit_results)

output_path = os.path.join(
    OUTPUT_DIR, "week3_advanced_audit_summary.csv"
)

summary.to_csv(output_path, index=False)

print("\n========== FINAL SUMMARY ==========")
print(summary[[
    "file_name", "range_checks_passed",
    "range_checks_total", "status"
]].to_string(index=False))

print(f"\nSaved: {output_path}")
