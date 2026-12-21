"""
09_circle_level_analysis.py

Indian Telecom Market Intelligence & Subscriber Growth Analysis
Circle-level analysis: January 2025 to January 2026.

Input:
    operator_analysis_outputs/operator_circle_analysis.csv

Outputs:
    circle_analysis_outputs/
        circle_monthly_summary.csv
        circle_growth_summary.csv
        circle_operator_market_share_jan2026.csv
        circle_operator_leaders_jan2026.csv

Subscriber values are in millions.
"""

from pathlib import Path
import pandas as pd


# ==================================================
# 1. SETTINGS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "operator_analysis_outputs"
    / "operator_circle_analysis.csv"
)

OUTPUT_DIR = BASE_DIR / "circle_analysis_outputs"

START_MONTH = "2025-01"
END_MONTH = "2026-01"


# ==================================================
# 2. LOAD DATA
# ==================================================

print("\nLoading circle-level data...")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "Could not find operator_circle_analysis.csv.\n"
        "Make sure the operator_analysis_outputs folder "
        "is in the same project folder as this script."
    )

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "month",
    "lsa_clean",
    "operator",
    "subscribers_mn"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df["month"] = df["month"].astype(str).str.strip()
df["lsa_clean"] = df["lsa_clean"].astype(str).str.strip()
df["operator"] = df["operator"].astype(str).str.strip()

df["subscribers_mn"] = pd.to_numeric(
    df["subscribers_mn"],
    errors="coerce"
)

df = df[
    df["month"].between(START_MONTH, END_MONTH)
    & df["subscribers_mn"].notna()
    & df["lsa_clean"].ne("")
    & df["operator"].ne("")
].copy()

if df.empty:
    raise ValueError(
        "No usable circle-level records found for the selected period."
    )

OUTPUT_DIR.mkdir(exist_ok=True)

print("Records loaded:", len(df))


# ==================================================
# 3. MONTHLY CIRCLE SUMMARY
# ==================================================

# Add subscriber totals across operators for each circle and month.
# Also count how many operators have reported values.

circle_monthly = (
    df.groupby(
        ["month", "lsa_clean"],
        as_index=False
    )
    .agg(
        total_subscribers_mn=("subscribers_mn", "sum"),
        operators_reported=("operator", "nunique")
    )
)

circle_monthly = circle_monthly.sort_values(
    ["month", "total_subscribers_mn"],
    ascending=[True, False]
)

circle_monthly.to_csv(
    OUTPUT_DIR / "circle_monthly_summary.csv",
    index=False
)

print("Monthly circle summary completed.")


# ==================================================
# 4. CIRCLE GROWTH: JAN 2025 TO JAN 2026
# ==================================================

jan_2025 = circle_monthly[
    circle_monthly["month"] == START_MONTH
][
    ["lsa_clean", "total_subscribers_mn"]
].rename(
    columns={
        "total_subscribers_mn": "jan_2025_subscribers_mn"
    }
)

jan_2026 = circle_monthly[
    circle_monthly["month"] == END_MONTH
][
    ["lsa_clean", "total_subscribers_mn"]
].rename(
    columns={
        "total_subscribers_mn": "jan_2026_subscribers_mn"
    }
)

circle_growth = pd.merge(
    jan_2025,
    jan_2026,
    on="lsa_clean",
    how="outer"
)

circle_growth["change_mn"] = (
    circle_growth["jan_2026_subscribers_mn"]
    - circle_growth["jan_2025_subscribers_mn"]
)

circle_growth["change_pct"] = (
    circle_growth["change_mn"]
    / circle_growth["jan_2025_subscribers_mn"]
) * 100

circle_growth["change_mn"] = circle_growth["change_mn"].round(3)
circle_growth["change_pct"] = circle_growth["change_pct"].round(2)

circle_growth["comparison_period"] = "Jan 2025 to Jan 2026"

circle_growth = circle_growth.sort_values(
    "change_mn",
    ascending=False
)

circle_growth.to_csv(
    OUTPUT_DIR / "circle_growth_summary.csv",
    index=False
)

print("Circle growth analysis completed.")


# ==================================================
# 5. OPERATOR SHARE WITHIN EACH CIRCLE: JAN 2026
# ==================================================

# This is the share of the operators represented in the source
# for each circle. It is not an independently verified official share.

jan_2026_data = df[
    df["month"] == END_MONTH
].copy()

circle_totals = (
    jan_2026_data.groupby("lsa_clean")["subscribers_mn"]
    .sum()
    .rename("circle_total_mn")
)

circle_operator_share = jan_2026_data.merge(
    circle_totals,
    on="lsa_clean",
    how="left"
)

circle_operator_share["operator_share_pct"] = (
    circle_operator_share["subscribers_mn"]
    / circle_operator_share["circle_total_mn"]
) * 100

circle_operator_share["operator_share_pct"] = (
    circle_operator_share["operator_share_pct"].round(2)
)

operators_count = (
    jan_2026_data.groupby("lsa_clean")["operator"]
    .nunique()
    .rename("operators_reported")
)

circle_operator_share = circle_operator_share.merge(
    operators_count,
    on="lsa_clean",
    how="left"
)

circle_operator_share = circle_operator_share[
    [
        "lsa_clean",
        "operator",
        "subscribers_mn",
        "circle_total_mn",
        "operator_share_pct",
        "operators_reported"
    ]
].sort_values(
    ["lsa_clean", "operator_share_pct"],
    ascending=[True, False]
)

circle_operator_share.to_csv(
    OUTPUT_DIR / "circle_operator_market_share_jan2026.csv",
    index=False
)

print("January 2026 circle-level operator share completed.")


# ==================================================
# 6. LEADING OPERATOR IN EACH CIRCLE: JAN 2026
# ==================================================

leader_rows = []

for circle, group in jan_2026_data.groupby("lsa_clean"):

    group = group.sort_values(
        "subscribers_mn",
        ascending=False
    )

    if group["operator"].nunique() < 2:
        continue

    top_row = group.iloc[0]

    leader_rows.append({
        "lsa_clean": circle,
        "leading_operator": top_row["operator"],
        "leading_subscribers_mn": round(
            float(top_row["subscribers_mn"]), 3
        ),
        "operators_reported": group["operator"].nunique()
    })

circle_leaders = pd.DataFrame(
    leader_rows,
    columns=[
        "lsa_clean",
        "leading_operator",
        "leading_subscribers_mn",
        "operators_reported"
    ]
)

circle_leaders.to_csv(
    OUTPUT_DIR / "circle_operator_leaders_jan2026.csv",
    index=False
)

print("Circle leadership analysis completed.")


# ==================================================
# 7. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 55)
print("CIRCLE-LEVEL MARKET ANALYSIS COMPLETED")
print("=" * 55)

print("\nOutput folder:", OUTPUT_DIR)

print("\nFiles generated:")
print("1. circle_monthly_summary.csv")
print("2. circle_growth_summary.csv")
print("3. circle_operator_market_share_jan2026.csv")
print("4. circle_operator_leaders_jan2026.csv")

if not circle_growth.empty:
    print("\nTop 5 circles by subscriber increase:")
    print(
        circle_growth[
            ["lsa_clean", "change_mn", "change_pct"]
        ].head(5).to_string(index=False)
    )

if not circle_leaders.empty:
    print("\nJanuary 2026 circle leadership:")
    print(
        circle_leaders["leading_operator"]
        .value_counts()
        .to_string()
    )

print("\nNote:")
print("- Subscriber values are in millions.")
print("- Growth compares January 2025 with January 2026.")
print("- Circle-level shares use the operators with data")
print("  in each circle; check operators_reported before interpreting.")
print("- Missing values are not treated as zero.")

print("\nAll tasks completed successfully!")
