
import pandas as pd
from pathlib import Path

# =====================================================
# 1. LOAD CORRECTED DATA
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

input_path = BASE_DIR / "operators_corrected.parquet"

operators = pd.read_parquet(input_path)

print("Corrected operator dataset loaded!")
print("Total records:", len(operators))


# =====================================================
# 2. FILTER ELIGIBLE DATA
# =====================================================

data = operators[
    (operators["analysis_eligible"] == True)
    & (operators["subscribers"].notna())
].copy()

print("\nEligible records:", len(data))


# =====================================================
# 3. OPERATOR-WISE SUBSCRIBER SUMMARY
# =====================================================

operator_summary = (
    data.groupby("operator")["subscribers"]
    .agg(
        total_records="count",
        average_subscribers="mean",
        minimum_subscribers="min",
        maximum_subscribers="max"
    )
    .sort_values("average_subscribers", ascending=False)
)

print("\n========== OPERATOR SUMMARY ==========")
print(operator_summary.round(3))


# =====================================================
# 4. MONTHLY OPERATOR SUBSCRIBER TOTALS
# =====================================================

monthly_totals = (
    data.groupby(["data_month", "operator"])["subscribers"]
    .sum()
    .reset_index()
)

monthly_pivot = monthly_totals.pivot(
    index="data_month",
    columns="operator",
    values="subscribers"
)

print("\n========== MONTHLY SUBSCRIBER TOTALS ==========")
print(monthly_pivot.round(3).to_string())


# =====================================================
# 5. CHECK DATA COMPLETENESS
# =====================================================

expected_lsas = 22

coverage = (
    data.groupby(["data_month", "operator"])
    .agg(
        available_circles=("lsa_clean", "nunique"),
        available_records=("subscribers", "count")
    )
    .reset_index()
)

coverage["coverage_percentage"] = (
    coverage["available_circles"] / expected_lsas * 100
)

print("\n========== DATA COVERAGE ==========")
print(coverage.to_string(index=False))


# =====================================================
# 6. CHECK WHICH MONTHS ARE COMPLETE
# =====================================================

complete_months = (
    coverage.groupby("data_month")
    .agg(
        operators_present=("operator", "nunique"),
        minimum_circle_coverage=("available_circles", "min"),
        minimum_record_count=("available_records", "min")
    )
)

complete_months["complete"] = (
    (complete_months["operators_present"] == 6)
    & (complete_months["minimum_circle_coverage"] == expected_lsas)
    & (complete_months["minimum_record_count"] == expected_lsas)
)

print("\n========== MONTHLY COMPLETENESS ==========")
print(complete_months.to_string())


# =====================================================
# 7. MARKET SHARE - ONLY COMPLETE MONTHS
# =====================================================

valid_months = complete_months[
    complete_months["complete"]
].index

market_data = data[
    data["data_month"].isin(valid_months)
]

if len(valid_months) > 0:

    market_share = (
        market_data.groupby(["data_month", "operator"])["subscribers"]
        .sum()
        .reset_index()
    )

    market_share["monthly_total"] = (
        market_share.groupby("data_month")["subscribers"]
        .transform("sum")
    )

    market_share["market_share_percentage"] = (
        market_share["subscribers"]
        / market_share["monthly_total"] * 100
    )

    market_share_pivot = market_share.pivot(
        index="data_month",
        columns="operator",
        values="market_share_percentage"
    )

    print("\n========== MARKET SHARE ==========")
    print(market_share_pivot.round(2).to_string())

else:
    print(
        "\nNo fully complete months found."
        "\nMarket share calculation skipped."
    )


# =====================================================
# 8. SAVE ANALYSIS OUTPUTS
# =====================================================

operator_summary.to_csv(
    BASE_DIR / "operator_summary.csv"
)

monthly_pivot.to_csv(
    BASE_DIR / "monthly_operator_totals.csv"
)

coverage.to_csv(
    BASE_DIR / "operator_data_coverage.csv",
    index=False
)

complete_months.to_csv(
    BASE_DIR / "monthly_completeness.csv"
)

if len(valid_months) > 0:
    market_share_pivot.to_csv(
        BASE_DIR / "operator_market_share.csv"
    )

print("\n========== ANALYSIS COMPLETED ==========")
print("Analysis files saved successfully!")
