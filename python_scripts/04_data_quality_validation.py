
import pandas as pd
from pathlib import Path

# ==========================================================
# 1. LOAD DATA
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

input_path = BASE_DIR / "operators_monthly.parquet"
output_path = BASE_DIR / "operators_corrected.parquet"

print("Loading original operator dataset...")

operators = pd.read_parquet(input_path)
cleaned = operators.copy()

cleaned["data_month"] = pd.to_datetime(cleaned["data_month"])

print("Original dataset loaded!")
print("Total records:", len(cleaned))


# ==========================================================
# 2. CORRECT VERIFIED RELIANCE COMMUNICATIONS UNITS
# ==========================================================
# TRAI reports Reliance Com. subscriber figures in actual
# subscriber counts for Jan, Feb, Nov and Dec 2025.
#
# Our dataset stores subscriber figures in MILLIONS.
# Therefore, divide these values by 1,000,000.

verified_months = [1, 2, 11, 12]

reliance_mask = (
    (cleaned["operator"] == "Reliance Com.")
    & (cleaned["data_month"].dt.year == 2025)
    & (cleaned["data_month"].dt.month.isin(verified_months))
)

columns_to_correct = [
    "subscribers",
    "prev_month",
    "net_add"
]

for column in columns_to_correct:
    cleaned.loc[reliance_mask, column] = (
        cleaned.loc[reliance_mask, column] / 1_000_000
    )

cleaned.loc[reliance_mask, "quality_flag"] = (
    "Verified unit correction - TRAI"
)

print("\nVerified Reliance unit corrections:", reliance_mask.sum())


# ==========================================================
# 3. FLAG INCOMPLETE MONTHS
# ==========================================================
# September 2025: missing operator records.
# October 2025: incomplete extraction and column-mapping issues.
#
# Keep these records in the dataset, but do not use them
# for operator comparisons until they are reconstructed.

cleaned["analysis_eligible"] = True

incomplete_months = [9, 10]

incomplete_mask = (
    (cleaned["data_month"].dt.year == 2025)
    & (cleaned["data_month"].dt.month.isin(incomplete_months))
)

cleaned.loc[incomplete_mask, "analysis_eligible"] = False

cleaned.loc[incomplete_mask, "quality_flag"] = (
    "Exclude from analysis - incomplete extraction"
)

print("Records excluded from operator analysis:",
      incomplete_mask.sum())


# ==========================================================
# 4. INITIALISE QUALITY FLAGS
# ==========================================================

if "quality_flag" not in cleaned.columns:
    cleaned["quality_flag"] = "Review - unverified"
else:
    cleaned["quality_flag"] = cleaned["quality_flag"].fillna(
        "Review - unverified"
    )

# Keep verified corrections and incomplete-month flags intact.


# ==========================================================
# 5. CHECK UNUSUALLY HIGH SUBSCRIBER VALUES
# ==========================================================
# This is only a warning, not an automatic correction.
# Values above 50 million per circle need investigation.

high_values = cleaned[
    cleaned["subscribers"] > 50
]

print("\nUnusually high subscriber values:")
print(
    high_values[
        [
            "data_month",
            "lsa",
            "operator",
            "subscribers"
        ]
    ].to_string(index=False)
)


# ==========================================================
# 6. STANDARDISE LSA NAMES
# ==========================================================

circle_mapping = {
    "J & K": "Jammu & Kashmir",
    "J&K": "Jammu & Kashmir",
    "U.P.(E)": "Uttar Pradesh (East)",
    "Uttar Pradesh (E)": "Uttar Pradesh (East)",
    "U.P.(W)": "Uttar Pradesh (West)",
    "U.P.(W )": "Uttar Pradesh (West)",
    "Uttar Pradesh (W)": "Uttar Pradesh (West)"
}

cleaned["lsa_clean"] = cleaned["lsa"].replace(circle_mapping)


# ==========================================================
# 7. MONTH-ON-MONTH CONSISTENCY VALIDATION
# ==========================================================
# Compare the reported previous-month value with the
# previous available month's subscriber figure.
#
# Only consecutive calendar months are compared.
# Incomplete September and October records are excluded.

eligible = cleaned[cleaned["analysis_eligible"]].copy()

eligible = eligible.sort_values(
    ["operator", "lsa_clean", "data_month"]
)

grouped = eligible.groupby(["operator", "lsa_clean"])

eligible["calculated_prev_month"] = (
    grouped["subscribers"].shift(1)
)

eligible["previous_record_month"] = (
    grouped["data_month"].shift(1)
)

eligible["month_gap"] = (
    (eligible["data_month"].dt.year
     - eligible["previous_record_month"].dt.year) * 12
    + eligible["data_month"].dt.month
    - eligible["previous_record_month"].dt.month
)

eligible["previous_month_difference"] = (
    eligible["prev_month"]
    - eligible["calculated_prev_month"]
)

eligible["consistency_flag"] = "Not checked"

consecutive = eligible["month_gap"] == 1

eligible.loc[consecutive, "consistency_flag"] = "Match"

mismatch = (
    consecutive
    & eligible["prev_month"].notna()
    & eligible["calculated_prev_month"].notna()
    & eligible["previous_month_difference"].abs().gt(0.01)
)

eligible.loc[mismatch, "consistency_flag"] = "Mismatch"

# Add validation results back to the complete dataset.
cleaned["calculated_prev_month"] = pd.NA
cleaned["previous_record_month"] = pd.NaT
cleaned["month_gap"] = pd.NA
cleaned["previous_month_difference"] = pd.NA
cleaned["consistency_flag"] = "Not checked"

validation_columns = [
    "calculated_prev_month",
    "previous_record_month",
    "month_gap",
    "previous_month_difference",
    "consistency_flag"
]

cleaned.loc[eligible.index, validation_columns] = (
    eligible[validation_columns]
)

print("\nConsistency check results:")
print(cleaned["consistency_flag"].value_counts())


# ==========================================================
# 8. DISPLAY MISMATCH RECORDS
# ==========================================================

mismatch_records = cleaned[
    cleaned["consistency_flag"] == "Mismatch"
]

print("\nRecords with month-on-month mismatches:")

if len(mismatch_records) > 0:
    print(
        mismatch_records[
            [
                "data_month",
                "lsa",
                "operator",
                "subscribers",
                "prev_month",
                "calculated_prev_month",
                "previous_month_difference"
            ]
        ].to_string(index=False)
    )
else:
    print("No mismatches found.")


# ==========================================================
# 9. DATA QUALITY SUMMARY
# ==========================================================

print("\n========== DATA QUALITY SUMMARY ==========")

print("Total records:", len(cleaned))

print("\nMissing values:")
print(cleaned.isnull().sum())

print("\nQuality flags:")
print(cleaned["quality_flag"].value_counts())

print("\nAnalysis eligibility:")
print(cleaned["analysis_eligible"].value_counts())

print("\nConsistency flags:")
print(cleaned["consistency_flag"].value_counts())


# ==========================================================
# 10. SAVE CORRECTED DATASET
# ==========================================================

cleaned.to_parquet(output_path, index=False)

print("\nCorrected dataset saved successfully!")
print("File:", output_path)
print("\nOriginal dataset remains unchanged.")
