
"""
08_operator_market_analysis.py

Indian Telecom Market Intelligence & Subscriber Growth Analysis

Analysis Period: January 2025 to January 2026

Input:
    operators_corrected.parquet

Output:
    operator_analysis_outputs/
        operator_monthly_analysis.csv
        operator_market_share.csv
        operator_growth_summary.csv
        operator_circle_analysis.csv
        operator_circle_leaders.csv

Subscriber values are measured in millions.
"""

from pathlib import Path
import pandas as pd


# ==================================================
# 1. SETTINGS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "operators_corrected.parquet"

OUTPUT_DIR = BASE_DIR / "operator_analysis_outputs"

START_MONTH = pd.Timestamp("2025-01-01")
END_MONTH = pd.Timestamp("2026-01-01")

MIN_COVERAGE_PCT = 90

EXPECTED_CIRCLES = {
    "Airtel": 22,
    "BSNL": 22,
    "Jio": 22,
    "MTNL": 2,
    "Reliance Com.": 22,
    "Vi": 22
}

OPERATORS = list(EXPECTED_CIRCLES.keys())


# ==================================================
# 2. LOAD DATA
# ==================================================

print("\nLoading operator dataset...")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "operators_corrected.parquet not found. "
        "Keep it in the project folder."
    )

df = pd.read_parquet(INPUT_FILE)

print("Dataset loaded successfully!")
print("Original records:", len(df))


# ==================================================
# 3. DATA PREPARATION
# ==================================================

required_columns = [
    "data_month",
    "operator",
    "subscribers",
    "analysis_eligible",
    "lsa_clean"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

df["data_month"] = pd.to_datetime(
    df["data_month"], errors="coerce"
)

df["subscribers"] = pd.to_numeric(
    df["subscribers"], errors="coerce"
)

df["operator"] = df["operator"].astype(str).str.strip()

df["lsa_clean"] = df["lsa_clean"].astype(str).str.strip()

# Keep the selected analysis period and eligible records.

df = df[
    (df["data_month"] >= START_MONTH)
    & (df["data_month"] <= END_MONTH)
    & (df["analysis_eligible"].fillna(False).astype(bool))
    & (df["subscribers"].notna())
    & (df["lsa_clean"].notna())
    & (df["lsa_clean"] != "")
].copy()


# ==================================================
# 4. MTNL CIRCLE CORRECTION
# ==================================================

# MTNL operates only in Delhi and Mumbai.
# Other circle entries should not be included in its coverage.

df = df[
    (df["operator"] != "MTNL")
    | (
        df["lsa_clean"].str.casefold().isin(
            ["delhi", "mumbai"]
        )
    )
].copy()

if df.empty:
    raise ValueError(
        "No eligible records found for the selected period."
    )

print("Eligible records after cleaning:", len(df))


# Create output folder.

OUTPUT_DIR.mkdir(exist_ok=True)


# ==================================================
# 5. MONTHLY OPERATOR ANALYSIS
# ==================================================

monthly = (
    df.groupby(
        ["data_month", "operator"],
        as_index=False
    )
    .agg(
        subscribers_mn=("subscribers", "sum"),
        circles_reported=("lsa_clean", "nunique"),
        records=("subscribers", "count")
    )
)

monthly["expected_circles"] = (
    monthly["operator"].map(EXPECTED_CIRCLES)
)

monthly["coverage_pct"] = (
    monthly["circles_reported"]
    / monthly["expected_circles"]
) * 100

monthly["coverage_pct"] = monthly["coverage_pct"].round(1)

monthly["data_status"] = monthly["coverage_pct"].apply(
    lambda x: "Meets coverage threshold"
    if pd.notna(x) and x >= MIN_COVERAGE_PCT
    else "Partial coverage - interpret cautiously"
)

monthly["month"] = monthly["data_month"].dt.strftime("%Y-%m")

monthly_output = monthly[
    [
        "month",
        "operator",
        "subscribers_mn",
        "circles_reported",
        "expected_circles",
        "coverage_pct",
        "data_status",
        "records"
    ]
].sort_values(["month", "operator"])

monthly_output.to_csv(
    OUTPUT_DIR / "operator_monthly_analysis.csv",
    index=False
)

print("\nMonthly operator analysis completed.")


# ==================================================
# 6. OPERATOR MARKET SHARE
# ==================================================

# A month qualifies only if:
# 1. All six operators are present.
# 2. Every operator meets the 90% coverage threshold.

coverage_table = monthly_output.pivot(
    index="month",
    columns="operator",
    values="coverage_pct"
)

# Make sure all six operators are represented.
coverage_table = coverage_table.reindex(
    columns=OPERATORS
)

eligible_months = coverage_table.index[
    coverage_table.notna().all(axis=1)
    & (coverage_table >= MIN_COVERAGE_PCT).all(axis=1)
].tolist()

market_share = monthly_output[
    monthly_output["month"].isin(eligible_months)
].copy()

if not market_share.empty:

    market_share["month_total_mn"] = (
        market_share.groupby("month")["subscribers_mn"]
        .transform("sum")
    )

    market_share["market_share_pct"] = (
        market_share["subscribers_mn"]
        / market_share["month_total_mn"]
    ) * 100

    market_share["market_share_pct"] = (
        market_share["market_share_pct"].round(2)
    )

    market_share = market_share[
        [
            "month",
            "operator",
            "subscribers_mn",
            "month_total_mn",
            "market_share_pct",
            "circles_reported",
            "expected_circles",
            "coverage_pct"
        ]
    ]

else:

    market_share = pd.DataFrame(
        columns=[
            "month",
            "operator",
            "subscribers_mn",
            "month_total_mn",
            "market_share_pct",
            "circles_reported",
            "expected_circles",
            "coverage_pct"
        ]
    )

market_share.to_csv(
    OUTPUT_DIR / "operator_market_share.csv",
    index=False
)

print("Market-share analysis completed.")


# ==================================================
# 7. OPERATOR GROWTH ANALYSIS
# ==================================================

# Compare January 2025 with January 2026.

growth_data = monthly_output.copy()

growth_data["data_month"] = pd.to_datetime(
    growth_data["month"] + "-01"
)

jan_2025 = growth_data[
    growth_data["data_month"] == START_MONTH
][
    ["operator", "subscribers_mn"]
].rename(
    columns={
        "subscribers_mn": "jan_2025_subscribers_mn"
    }
)

jan_2026 = growth_data[
    growth_data["data_month"] == END_MONTH
][
    ["operator", "subscribers_mn"]
].rename(
    columns={
        "subscribers_mn": "jan_2026_subscribers_mn"
    }
)

growth = pd.merge(
    jan_2025,
    jan_2026,
    on="operator",
    how="outer"
)

growth["change_mn"] = (
    growth["jan_2026_subscribers_mn"]
    - growth["jan_2025_subscribers_mn"]
)

growth["change_pct"] = (
    growth["change_mn"]
    / growth["jan_2025_subscribers_mn"]
) * 100

growth["change_mn"] = growth["change_mn"].round(3)

growth["change_pct"] = growth["change_pct"].round(2)

growth["comparison_period"] = "Jan 2025 to Jan 2026"

growth.to_csv(
    OUTPUT_DIR / "operator_growth_summary.csv",
    index=False
)

print("Operator growth analysis completed.")


# ==================================================
# 8. CIRCLE-LEVEL OPERATOR ANALYSIS
# ==================================================

circle_analysis = (
    df.groupby(
        ["data_month", "lsa_clean", "operator"],
        as_index=False
    )
    .agg(
        subscribers_mn=("subscribers", "sum")
    )
)

circle_analysis["month"] = (
    circle_analysis["data_month"].dt.strftime("%Y-%m")
)

circle_analysis = circle_analysis[
    [
        "month",
        "lsa_clean",
        "operator",
        "subscribers_mn"
    ]
]

circle_analysis.to_csv(
    OUTPUT_DIR / "operator_circle_analysis.csv",
    index=False
)

print("Circle-level analysis completed.")


# ==================================================
# 9. LEADING OPERATOR IN EACH CIRCLE
# ==================================================

circle_pivot = circle_analysis.pivot_table(
    index=["month", "lsa_clean"],
    columns="operator",
    values="subscribers_mn",
    aggfunc="sum"
)

leader_rows = []

for (month, circle), row in circle_pivot.iterrows():

    available_operators = row.dropna()

    # Compare only when at least two operators have data.

    if len(available_operators) < 2:
        continue

    leader = available_operators.idxmax()

    leader_subscribers = available_operators.max()

    leader_rows.append({
        "month": month,
        "lsa_clean": circle,
        "leading_operator": leader,
        "leading_subscribers_mn": round(
            float(leader_subscribers), 3
        ),
        "operators_with_data": len(available_operators)
    })


leaders = pd.DataFrame(
    leader_rows,
    columns=[
        "month",
        "lsa_clean",
        "leading_operator",
        "leading_subscribers_mn",
        "operators_with_data"
    ]
)

leaders.to_csv(
    OUTPUT_DIR / "operator_circle_leaders.csv",
    index=False
)

print("Circle leader analysis completed.")


# ==================================================
# 10. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 50)
print("OPERATOR MARKET ANALYSIS COMPLETED")
print("=" * 50)

print("\nOutput folder:", OUTPUT_DIR)

print("\nFiles generated:")

print("1. operator_monthly_analysis.csv")
print("2. operator_market_share.csv")
print("3. operator_growth_summary.csv")
print("4. operator_circle_analysis.csv")
print("5. operator_circle_leaders.csv")

print("\nMTNL coverage check:")

mtnl_coverage = monthly_output[
    monthly_output["operator"] == "MTNL"
][
    ["month", "circles_reported", "expected_circles", "coverage_pct"]
]

print(mtnl_coverage.to_string(index=False))

if eligible_months:

    print("\nMonths included in market-share analysis:")
    print(", ".join(eligible_months))

else:

    print(
        "\nNo month met the coverage threshold for all six operators."
    )

    print(
        "Market-share output is empty to avoid misleading results."
    )

print("\nAll tasks completed successfully!")
