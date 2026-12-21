"""
10_business_insights.py

Indian Telecom Market Intelligence & Subscriber Growth Analysis
Stage 4: Business Insights

This script converts the completed operator and circle analysis outputs
into concise business-insight tables for the project report and Power BI.

It does not investigate, alter, or remove unusual source-data values.
All findings are based on the figures in the existing analysis outputs.
"""

from pathlib import Path
import pandas as pd


# ==================================================
# 1. FILE LOCATIONS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

OPERATOR_DIR = BASE_DIR / "operator_analysis_outputs"
CIRCLE_DIR = BASE_DIR / "circle_analysis_outputs"

OUTPUT_DIR = BASE_DIR / "business_insights_outputs"


# ==================================================
# 2. LOAD EXISTING ANALYSIS OUTPUTS
# ==================================================

print("\nLoading completed analysis outputs...")

required_files = {
    "operator_growth": OPERATOR_DIR / "operator_growth_summary.csv",
    "market_share": OPERATOR_DIR / "operator_market_share.csv",
    "circle_growth": CIRCLE_DIR / "circle_growth_summary.csv",
    "circle_leaders": CIRCLE_DIR / "circle_operator_leaders_jan2026.csv",
    "circle_share": CIRCLE_DIR / "circle_operator_market_share_jan2026.csv",
}

for name, path in required_files.items():
    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}\n"
            "Run Scripts 08 and 09 first."
        )

operator_growth = pd.read_csv(required_files["operator_growth"])
market_share = pd.read_csv(required_files["market_share"])
circle_growth = pd.read_csv(required_files["circle_growth"])
circle_leaders = pd.read_csv(required_files["circle_leaders"])
circle_share = pd.read_csv(required_files["circle_share"])

OUTPUT_DIR.mkdir(exist_ok=True)


# ==================================================
# 3. OPERATOR COMPETITIVE POSITIONING
# ==================================================

# Combine January 2026 market share with Jan 2025-Jan 2026 growth.

jan_share = market_share[
    market_share["month"] == "2026-01"
][
    ["operator", "market_share_pct", "subscribers_mn"]
].copy()

operator_positioning = operator_growth.merge(
    jan_share,
    on="operator",
    how="left"
)

operator_positioning = operator_positioning.rename(
    columns={
        "jan_2025_subscribers_mn": "jan_2025_subscribers_mn",
        "jan_2026_subscribers_mn": "jan_2026_subscribers_mn",
        "market_share_pct": "jan_2026_market_share_pct"
    }
)

def classify_operator(row):
    change = row.get("change_mn")
    share = row.get("jan_2026_market_share_pct")

    if pd.isna(change):
        return "Insufficient comparison data"

    if change > 0 and pd.notna(share) and share >= 30:
        return "Large operator with subscriber growth"

    if change > 0:
        return "Subscriber growth"

    if change < 0:
        return "Subscriber decline"

    return "No reported change"


operator_positioning["business_position"] = (
    operator_positioning.apply(classify_operator, axis=1)
)

operator_positioning.to_csv(
    OUTPUT_DIR / "operator_competitive_positioning.csv",
    index=False
)


# ==================================================
# 4. CIRCLE GROWTH OPPORTUNITIES
# ==================================================

circle_opportunities = circle_growth.copy()

circle_opportunities["growth_direction"] = (
    circle_opportunities["change_mn"].apply(
        lambda x: "Growing"
        if pd.notna(x) and x > 0
        else ("Declining" if pd.notna(x) and x < 0 else "No change")
    )
)

circle_opportunities["business_interpretation"] = (
    circle_opportunities["growth_direction"].map({
        "Growing": "Circle with reported subscriber-base growth",
        "Declining": "Circle requiring attention due to reported decline",
        "No change": "Circle with no reported net change"
    })
)

circle_opportunities = circle_opportunities.sort_values(
    "change_mn",
    ascending=False
)

circle_opportunities.to_csv(
    OUTPUT_DIR / "circle_growth_opportunities.csv",
    index=False
)


# ==================================================
# 5. REGIONAL OPERATOR LEADERSHIP
# ==================================================

regional_leadership = (
    circle_leaders.groupby("leading_operator", as_index=False)
    .agg(
        circles_led=("lsa_clean", "nunique")
    )
    .sort_values("circles_led", ascending=False)
)

regional_leadership.to_csv(
    OUTPUT_DIR / "regional_operator_leadership.csv",
    index=False
)


# ==================================================
# 6. STRONGEST OPERATOR CIRCLE BY REPORTED SHARE
# ==================================================

strongest_circle_rows = []

for operator, group in circle_share.groupby("operator"):

    group = group.dropna(subset=["operator_share_pct"])

    if group.empty:
        continue

    top = group.loc[group["operator_share_pct"].idxmax()]

    strongest_circle_rows.append({
        "operator": operator,
        "strongest_circle": top["lsa_clean"],
        "reported_share_pct": top["operator_share_pct"],
        "subscribers_mn": top["subscribers_mn"],
        "operators_reported": top["operators_reported"]
    })

strongest_circles = pd.DataFrame(strongest_circle_rows)

strongest_circles.to_csv(
    OUTPUT_DIR / "operator_strongest_circles.csv",
    index=False
)


# ==================================================
# 7. EXECUTIVE BUSINESS INSIGHTS
# ==================================================

lines = []

lines.append("INDIAN TELECOM MARKET INTELLIGENCE")
lines.append("BUSINESS INSIGHTS")
lines.append("=" * 55)
lines.append("")
lines.append("Analysis period: January 2025 to January 2026")
lines.append("Subscriber units: Millions")
lines.append("")
lines.append("1. OPERATOR COMPETITIVE POSITIONING")
lines.append("-" * 45)

for _, row in operator_positioning.sort_values(
    "change_mn", ascending=False
).iterrows():

    operator = row["operator"]
    change = row["change_mn"]
    growth_pct = row["change_pct"]
    share = row.get("jan_2026_market_share_pct")

    if pd.notna(change):
        direction = "increased" if change > 0 else (
            "declined" if change < 0 else "remained unchanged"
        )

        sentence = (
            f"{operator}: subscribers {direction} by "
            f"{abs(change):.3f} million "
        )

        if pd.notna(growth_pct):
            sentence += f"({growth_pct:.2f}%)"

        if pd.notna(share):
            sentence += f"; January 2026 reported share: {share:.2f}%"

        lines.append(sentence)

lines.append("")
lines.append("2. CIRCLE-LEVEL GROWTH")
lines.append("-" * 45)

if not circle_opportunities.empty:
    top_growth = circle_opportunities.iloc[0]

    lines.append(
        f"Highest reported increase: {top_growth['lsa_clean']} "
        f"({top_growth['change_mn']:.3f} million; "
        f"{top_growth['change_pct']:.2f}%)."
    )

    positive = circle_opportunities[
        circle_opportunities["change_mn"] > 0
    ]

    negative = circle_opportunities[
        circle_opportunities["change_mn"] < 0
    ]

    lines.append(
        f"Circles with reported growth: {len(positive)}."
    )
    lines.append(
        f"Circles with reported decline: {len(negative)}."
    )

lines.append("")
lines.append("3. REGIONAL OPERATOR LEADERSHIP")
lines.append("-" * 45)

for _, row in regional_leadership.iterrows():
    lines.append(
        f"{row['leading_operator']} leads in "
        f"{int(row['circles_led'])} circles."
    )

lines.append("")
lines.append("4. STRONGEST REPORTED CIRCLE BY OPERATOR")
lines.append("-" * 45)

for _, row in strongest_circles.iterrows():
    lines.append(
        f"{row['operator']}: {row['strongest_circle']} "
        f"({row['reported_share_pct']:.2f}% reported share)."
    )

lines.append("")
lines.append("5. BUSINESS RECOMMENDATIONS")
lines.append("-" * 45)
lines.append(
    "• Operators can use circle-level subscriber trends to identify "
    "regions for deeper market and customer analysis."
)
lines.append(
    "• Operators with reported subscriber declines can review "
    "customer retention, service quality and competitive positioning."
)
lines.append(
    "• Operators with strong circle-level positions can study the "
    "factors supporting their regional performance."
)
lines.append(
    "• Growing circles may warrant further assessment of network "
    "capacity, customer experience and acquisition opportunities."
)
lines.append("")
lines.append("DATA NOTE")
lines.append("-" * 45)
lines.append(
    "All findings are based on the source dataset and the existing "
    "cleaned analysis outputs. Unusual reported values have been "
    "retained as provided. Results should be interpreted with the "
    "known source coverage and extraction limitations in mind."
)

report_text = "\n".join(lines)

report_path = OUTPUT_DIR / "business_insights_report.txt"
report_path.write_text(report_text, encoding="utf-8")


# ==================================================
# 8. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 55)
print("BUSINESS INSIGHTS STAGE COMPLETED")
print("=" * 55)

print("\nOutput folder:", OUTPUT_DIR)

print("\nFiles generated:")
print("1. operator_competitive_positioning.csv")
print("2. circle_growth_opportunities.csv")
print("3. regional_operator_leadership.csv")
print("4. operator_strongest_circles.csv")
print("5. business_insights_report.txt")

print("\nBusiness insights report:")
print(report_text)

print("\nAll tasks completed successfully!")
