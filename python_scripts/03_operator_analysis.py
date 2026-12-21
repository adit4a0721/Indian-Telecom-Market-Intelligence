
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# =====================================================
# STEP 1: LOAD OPERATOR DATASET
# =====================================================

print("\nLoading operator dataset...")

try:
    operators = pd.read_parquet("operators_monthly.parquet")
    print("Operator dataset loaded successfully!")

except FileNotFoundError:
    print("ERROR: operators_monthly.parquet not found!")
    raise SystemExit


# =====================================================
# STEP 2: DATA UNDERSTANDING
# =====================================================

print("\n========== DATASET INFORMATION ==========")

print("Rows:", operators.shape[0])
print("Columns:", operators.shape[1])

print("\nColumn names:")
print(operators.columns.tolist())

print("\nFirst 5 records:")
print(operators.head())


# =====================================================
# STEP 3: DATA PREPARATION
# =====================================================

# Convert date column
operators["data_month"] = pd.to_datetime(operators["data_month"])

# Sort records chronologically
operators = operators.sort_values("data_month")

# Standardise telecom circle names
circle_mapping = {
    "J & K": "Jammu & Kashmir",
    "U.P.(E)": "Uttar Pradesh (East)",
    "Uttar Pradesh (E)": "Uttar Pradesh (East)",
    "U.P.(W)": "Uttar Pradesh (West)",
    "Uttar Pradesh (W)": "Uttar Pradesh (West)"
}

operators["lsa_clean"] = operators["lsa"].replace(circle_mapping)


# =====================================================
# STEP 4: OPERATOR OVERVIEW
# =====================================================

print("\n========== OPERATORS ==========")

print(operators["operator"].value_counts())


# =====================================================
# STEP 5: DATE RANGE
# =====================================================

print("\n========== DATASET DATE RANGE ==========")

print("First month:", operators["data_month"].min())
print("Last month:", operators["data_month"].max())


# =====================================================
# STEP 6: MISSING VALUES
# =====================================================

print("\n========== MISSING VALUES ==========")

print(operators.isnull().sum())


# =====================================================
# STEP 7: OPERATOR SUBSCRIBER SUMMARY
# =====================================================

print("\n========== OPERATOR SUBSCRIBER SUMMARY ==========")

operator_summary = operators.groupby("operator")["subscribers"].agg(
    ["count", "mean", "min", "max"]
)

print(operator_summary.round(2))


# =====================================================
# STEP 8: FINAL MESSAGE
# =====================================================

print("\n========== OPERATOR DATA UNDERSTANDING COMPLETED ==========")


# =====================================================
# STEP 9: MONTHLY OPERATOR MARKET SHARE
# =====================================================

# Group subscribers by month and operator
monthly_operator = operators.groupby(
    ["data_month", "operator"],
    as_index=False
)["subscribers"].sum(min_count=1)

# Calculate total subscribers for each month
monthly_total = monthly_operator.groupby(
    "data_month"
)["subscribers"].transform("sum")

# Calculate market share
monthly_operator["market_share_pct"] = (
    monthly_operator["subscribers"] / monthly_total
) * 100

# Display January 2026 market share
latest_month = monthly_operator["data_month"].max()

latest_market_share = monthly_operator[
    monthly_operator["data_month"] == latest_month
].sort_values("market_share_pct", ascending=False)

print("\n========== JANUARY 2026 OPERATOR MARKET SHARE ==========")

print(
    latest_market_share[
        ["operator", "subscribers", "market_share_pct"]
    ].round(2).to_string(index=False)
)


# =====================================================
# STEP 10: MONTHLY OPERATOR MARKET SHARE TREND
# =====================================================

# Pivot table: months as rows, operators as columns
market_share_pivot = monthly_operator.pivot(
    index="data_month",
    columns="operator",
    values="market_share_pct"
)

# Display monthly market share
print("\n========== MONTHLY MARKET SHARE ==========")

print(market_share_pivot.round(2).to_string())


# =====================================================
# STEP 11: MARKET SHARE TREND CHART
# =====================================================

plt.figure(figsize=(13, 6))

for operator in market_share_pivot.columns:

    plt.plot(
        market_share_pivot.index,
        market_share_pivot[operator],
        marker="o",
        linewidth=2,
        label=operator
    )

plt.title("Monthly Telecom Operator Market Share (2025–2026)")
plt.xlabel("Month")
plt.ylabel("Market Share (%)")

plt.gca().xaxis.set_major_formatter(
    mdates.DateFormatter("%b %Y")
)

plt.xticks(rotation=45)

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.show()


# =====================================================
# STEP 12: INVESTIGATE SUSPICIOUS MONTHLY VALUES
# =====================================================

# Calculate monthly operator totals
monthly_check = operators.groupby(
    ["data_month", "operator"]
).agg(
    total_subscribers=("subscribers", "sum"),
    available_records=("subscribers", "count"),
    missing_records=("subscribers", lambda x: x.isna().sum()),
    maximum_value=("subscribers", "max")
).reset_index()

# Display all monthly operator totals
print("\n========== MONTHLY OPERATOR DATA CHECK ==========")

print(
    monthly_check.pivot(
        index="data_month",
        columns="operator",
        values="total_subscribers"
    ).round(2).to_string()
)


# Display suspiciously high individual values
print("\n========== EXTREMELY HIGH SUBSCRIBER VALUES ==========")

suspicious = operators[
    operators["subscribers"] > 50
][
    ["data_month", "lsa", "operator", "subscribers"]
]

print(suspicious.to_string(index=False))


# Check monthly record completeness
print("\n========== MONTHLY RECORD COUNTS ==========")

record_check = operators.groupby("data_month").agg(
    total_records=("operator", "count"),
    available_subscriber_values=("subscribers", "count")
)

print(record_check.to_string())


# =====================================================
# STEP 13: DETAILED INVESTIGATION OF SUSPICIOUS DATA
# =====================================================

print("\n========== RELIANCE COM. RECORDS ==========")

reliance_data = operators[
    operators["operator"] == "Reliance Com."
][
    [
        "data_month",
        "lsa",
        "subscribers",
        "prev_month",
        "net_add"
    ]
]

print(
    reliance_data.sort_values(
        ["data_month", "subscribers"],
        ascending=[True, False]
    ).to_string(index=False)
)


# =====================================================
# INVESTIGATE OCTOBER 2025
# =====================================================

print("\n========== OCTOBER 2025 ALL OPERATOR RECORDS ==========")

october_data = operators[
    operators["data_month"] == "2025-10-01"
]

print(
    october_data[
        [
            "lsa",
            "operator",
            "subscribers",
            "prev_month",
            "net_add"
        ]
    ].sort_values(
        ["operator", "lsa"]
    ).to_string(index=False)
)


# =====================================================
# INVESTIGATE MISSING VALUES BY OPERATOR AND MONTH
# =====================================================

print("\n========== MISSING SUBSCRIBER VALUES BY OPERATOR ==========")

missing_check = operators.pivot_table(
    index="data_month",
    columns="operator",
    values="subscribers",
    aggfunc=lambda x: x.isna().sum()
)

print(missing_check.to_string())

# Check Reliance Communications data
reliance = operators[
    operators["operator"].str.contains(
        "Reliance Com", case=False, na=False
    )
]

print("\nRELIANCE COMMUNICATIONS DATA")
print(
    reliance[
        ["data_month", "lsa", "subscribers",
         "prev_month", "net_add"]
    ].sort_values(["data_month", "lsa"]).to_string(index=False)
)

# Find suspicious Reliance Communications values
reliance = operators[
    operators["operator"].str.contains(
        "Reliance Com", case=False, na=False
    )
].copy()

suspicious = reliance[
    reliance["subscribers"] > 0.001
]

print("\nRELIANCE VALUES ABOVE 0.001 MILLION")

print(
    suspicious[
        ["data_month", "lsa", "subscribers"]
    ].sort_values(["data_month", "lsa"]).to_string(index=False)
)

print("\nMONTHLY RELIANCE TOTALS")

print(
    reliance.groupby("data_month")["subscribers"]
    .sum()
    .to_string()
)