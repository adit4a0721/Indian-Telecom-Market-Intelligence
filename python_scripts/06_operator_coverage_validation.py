
import pandas as pd
from pathlib import Path

# =====================================================
# 1. LOAD DATA
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

input_path = BASE_DIR / "operators_corrected.parquet"

data = pd.read_parquet(input_path)

data["data_month"] = pd.to_datetime(data["data_month"])

print("Dataset loaded successfully!")
print("Total records:", len(data))

if "analysis_eligible" not in data.columns:
    raise ValueError(
        "analysis_eligible column is missing. "
        "Please run Script 04 first."
    )

if "lsa_clean" not in data.columns:
    raise ValueError(
        "lsa_clean column is missing. "
        "Please run Script 04 first."
    )


# =====================================================
# 2. SEPARATE ELIGIBLE AND EXCLUDED RECORDS
# =====================================================

analysis_data = data[
    (data["analysis_eligible"] == True)
    & (data["subscribers"].notna())
].copy()

print("\n========== DATA ELIGIBILITY ==========")

print("Total records:", len(data))
print("Eligible records:", len(analysis_data))
print("Excluded records:", len(data) - len(analysis_data))

print("\nExcluded months:")

excluded_months = data.loc[
    data["analysis_eligible"] == False,
    "data_month"
].dt.strftime("%Y-%m").value_counts().sort_index()

print(excluded_months)


# =====================================================
# 3. OPERATOR-SPECIFIC CIRCLE COVERAGE
# =====================================================

# Other operators are checked across 22 LSAs.
# MTNL has two active service areas: Delhi and Mumbai.

expected_circles = {
    "Airtel": 22,
    "BSNL": 22,
    "Jio": 22,
    "Vi": 22,
    "Reliance Com.": 22,
    "MTNL": 2
}

coverage = (
    data.groupby(["data_month", "operator"])
    .agg(
        reported_rows=("lsa_clean", "size"),
        reported_circles=("lsa_clean", "nunique"),
        non_missing_values=("subscribers", "count"),
        zero_values=("subscribers", lambda x: (x == 0).sum()),
        active_circles=("subscribers", lambda x: (x > 0).sum())
    )
    .reset_index()
)

coverage["expected_circles"] = (
    coverage["operator"].map(expected_circles)
)

# MTNL: check its two active circles.
# Other operators: check non-missing values across 22 LSAs.

coverage["coverage_measure"] = coverage.apply(
    lambda row: (
        row["active_circles"]
        if row["operator"] == "MTNL"
        else row["non_missing_values"]
    ),
    axis=1
)

coverage["coverage_percentage"] = (
    coverage["coverage_measure"]
    / coverage["expected_circles"] * 100
)

# Prevent percentages above 100%.
coverage["coverage_percentage"] = (
    coverage["coverage_percentage"].clip(upper=100)
)

coverage["coverage_status"] = "Review"

coverage.loc[
    coverage["coverage_measure"] >= coverage["expected_circles"],
    "coverage_status"
] = "Expected coverage found"

coverage.loc[
    coverage["coverage_measure"] < coverage["expected_circles"],
    "coverage_status"
] = "Incomplete coverage"

# Flag incomplete circle reporting separately.
coverage.loc[
    coverage["reported_circles"] < 22,
    "coverage_status"
] = "Incomplete LSA reporting"

print("\n========== OPERATOR COVERAGE ==========")

print(
    coverage[
        [
            "data_month",
            "operator",
            "reported_rows",
            "reported_circles",
            "non_missing_values",
            "zero_values",
            "active_circles",
            "expected_circles",
            "coverage_percentage",
            "coverage_status"
        ]
    ].to_string(index=False)
)


# =====================================================
# 4. ELIGIBLE MONTHLY OPERATOR TOTALS
# =====================================================

monthly_totals = (
    analysis_data.groupby(["data_month", "operator"])["subscribers"]
    .sum(min_count=1)
    .reset_index()
)

monthly_pivot = monthly_totals.pivot(
    index="data_month",
    columns="operator",
    values="subscribers"
)

print("\n========== ELIGIBLE MONTHLY TOTALS (MILLIONS) ==========")

print(monthly_pivot.round(6).to_string())


# =====================================================
# 5. COMPARE WITH OFFICIAL NOVEMBER TRAI BENCHMARKS
# =====================================================

# November 2025 Annexure-II figures.
# All values are in millions.

trai_benchmarks = {
    "2025-11-01": {
        "Airtel": 394.880318,
        "Reliance Com.": 0.000523,
        "Vi": 199.712037,
        "BSNL": 92.963513,
        "MTNL": 0.235882,
        "Jio": 486.089648
    }
}

benchmark_rows = []

for month, operator_values in trai_benchmarks.items():

    month_date = pd.Timestamp(month)

    for operator, official_value in operator_values.items():

        matching = monthly_totals[
            (monthly_totals["data_month"] == month_date)
            & (monthly_totals["operator"] == operator)
        ]

        dataset_value = (
            matching["subscribers"].iloc[0]
            if not matching.empty
            else None
        )

        difference = (
            dataset_value - official_value
            if dataset_value is not None
            else None
        )

        benchmark_rows.append({
            "data_month": month_date,
            "operator": operator,
            "dataset_total_mn": dataset_value,
            "trai_total_mn": official_value,
            "difference_mn": difference,
            "validation_status": (
                "Match"
                if difference is not None and abs(difference) < 0.000001
                else "Review"
            )
        })

benchmark_comparison = pd.DataFrame(benchmark_rows)

print("\n========== TRAI BENCHMARK COMPARISON ==========")

print(
    benchmark_comparison.round(6).to_string(index=False)
)


# =====================================================
# 6. MONTH-ON-MONTH OPERATOR CHANGES
# =====================================================

monthly_sorted = monthly_totals.sort_values(
    ["operator", "data_month"]
).copy()

monthly_sorted["previous_total"] = (
    monthly_sorted.groupby("operator")["subscribers"].shift(1)
)

monthly_sorted["previous_month"] = (
    monthly_sorted.groupby("operator")["data_month"].shift(1)
)

# Calculate the gap between available records.

monthly_sorted["month_gap"] = (
    (monthly_sorted["data_month"].dt.year
     - monthly_sorted["previous_month"].dt.year) * 12
    + monthly_sorted["data_month"].dt.month
    - monthly_sorted["previous_month"].dt.month
)

# Calculate growth only when months are consecutive.

monthly_sorted["change_mn"] = (
    monthly_sorted["subscribers"]
    - monthly_sorted["previous_total"]
).where(monthly_sorted["month_gap"] == 1)

monthly_sorted["change_percentage"] = (
    monthly_sorted["change_mn"]
    / monthly_sorted["previous_total"].replace(0, pd.NA)
    * 100
)

monthly_sorted["comparison_status"] = "Consecutive month"

monthly_sorted.loc[
    monthly_sorted["month_gap"] != 1,
    "comparison_status"
] = "Comparison skipped - month gap"


# =====================================================
# 7. INVESTIGATE AIRTEL NOVEMBER VS DECEMBER
# =====================================================

airtel_check = analysis_data[
    (analysis_data["operator"] == "Airtel")
    & (analysis_data["data_month"].isin([
        pd.Timestamp("2025-11-01"),
        pd.Timestamp("2025-12-01")
    ]))
].pivot_table(
    index="lsa_clean",
    columns="data_month",
    values="subscribers",
    aggfunc="first"
)

nov_date = pd.Timestamp("2025-11-01")
dec_date = pd.Timestamp("2025-12-01")

if nov_date in airtel_check.columns and dec_date in airtel_check.columns:

    airtel_check["change_mn"] = (
        airtel_check[dec_date] - airtel_check[nov_date]
    )

    print("\n========== AIRTEL NOVEMBER VS DECEMBER ==========")

    print(airtel_check.round(6).to_string())

else:
    print("\nAirtel November or December data is unavailable.")


# =====================================================
# 8. SAVE OUTPUT FILES
# =====================================================

coverage.to_csv(
    BASE_DIR / "operator_coverage_validation.csv",
    index=False
)

monthly_totals.to_csv(
    BASE_DIR / "eligible_monthly_operator_totals.csv",
    index=False
)

benchmark_comparison.to_csv(
    BASE_DIR / "trai_benchmark_comparison.csv",
    index=False
)

monthly_sorted.to_csv(
    BASE_DIR / "operator_monthly_changes.csv",
    index=False
)

airtel_check.to_csv(
    BASE_DIR / "airtel_december_investigation.csv"
)


# =====================================================
# 9. FINAL SUMMARY
# =====================================================

print("\n========== VALIDATION COMPLETED ==========")

print("Total records:", len(data))
print("Eligible records:", len(analysis_data))
print("Monthly operator records:", len(monthly_totals))

print("\nFive output files saved successfully:")

print("1. operator_coverage_validation.csv")
print("2. eligible_monthly_operator_totals.csv")
print("3. trai_benchmark_comparison.csv")
print("4. operator_monthly_changes.csv")
print("5. airtel_december_investigation.csv")

print("\nOriginal and corrected datasets remain unchanged.")
