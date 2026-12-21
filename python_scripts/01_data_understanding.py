
import pandas as pd

# ============================================================
# PROJECT: INDIAN TELECOM MARKET INTELLIGENCE
# FILE: 01_data_understanding.py
# ============================================================


# ============================================================
# SECTION 1: LOAD DATASETS
# ============================================================

telecom = pd.read_parquet("telecom_monthly.parquet")
operators = pd.read_parquet("operators_monthly.parquet")

# Sort datasets chronologically
telecom = telecom.sort_values("data_month").reset_index(drop=True)
operators = operators.sort_values(
    ["data_month", "operator", "lsa"]
).reset_index(drop=True)

print("\n========== DATASET OVERVIEW ==========")

print("\nTELECOM DATASET")
print("Shape:", telecom.shape)
print("Columns:", telecom.columns.tolist())
print("\nFirst 5 records:")
print(telecom.head())

print("\nOPERATOR DATASET")
print("Shape:", operators.shape)
print("Columns:", operators.columns.tolist())
print("\nFirst 5 records:")
print(operators.head())


# ============================================================
# SECTION 2: INITIAL DATA QUALITY CHECKS
# ============================================================

print("\n========== INITIAL DATA QUALITY ==========")

print("\nTELECOM MISSING VALUES")
print(telecom.isnull().sum())

print("\nTELECOM DUPLICATES")
print(telecom.duplicated().sum())

print("\nOPERATOR MISSING VALUES")
print(operators.isnull().sum())

print("\nOPERATOR DUPLICATES")
print(operators.duplicated().sum())


# ============================================================
# SECTION 3: OPERATOR DATA QUALITY ANALYSIS
# ============================================================

print("\n========== OPERATOR DATA QUALITY ==========")

# Missing values by month
missing_by_month = operators.groupby("data_month").agg(
    total_records=("operator", "size"),
    missing_subscribers=("subscribers", lambda x: x.isna().sum()),
    missing_previous_month=("prev_month", lambda x: x.isna().sum()),
    missing_net_add=("net_add", lambda x: x.isna().sum())
)

print("\n--- MISSING VALUES BY MONTH ---")
print(missing_by_month.to_string())

# Missing values by operator
operator_missing = operators.groupby("operator").agg(
    total_records=("lsa", "size"),
    missing_subscribers=("subscribers", lambda x: x.isna().sum()),
    missing_previous_month=("prev_month", lambda x: x.isna().sum()),
    missing_net_add=("net_add", lambda x: x.isna().sum())
)

print("\n--- MISSING VALUES BY OPERATOR ---")
print(operator_missing.to_string())

# Records available per month
print("\n--- RECORD COUNT BY MONTH ---")
print(operators.groupby("data_month").size().to_string())

# Available operators
print("\n--- OPERATORS AVAILABLE ---")
print(operators["operator"].unique())

# September and October 2025
selected_months = operators[
    operators["data_month"].isin(["2025-09", "2025-10"])
]

print("\n--- SEPTEMBER AND OCTOBER 2025 ---")

print(
    selected_months.groupby(
        ["data_month", "operator"]
    ).agg(
        total_records=("lsa", "size"),
        missing_subscribers=("subscribers", lambda x: x.isna().sum())
    ).to_string()
)


# ============================================================
# SECTION 4: TELECOM CIRCLE STANDARDISATION
# ============================================================

print("\n========== TELECOM CIRCLE ANALYSIS ==========")

circle_mapping = {
    "J & K": "Jammu & Kashmir",
    "U.P.(E)": "Uttar Pradesh (East)",
    "Uttar Pradesh (E)": "Uttar Pradesh (East)",
    "U.P.(W)": "Uttar Pradesh (West)",
    "Uttar Pradesh (W)": "Uttar Pradesh (West)"
}

operators["lsa_clean"] = operators["lsa"].replace(circle_mapping)

print("\n--- CIRCLE STANDARDISATION ---")
print("Before cleaning:", operators["lsa"].nunique())
print("After cleaning:", operators["lsa_clean"].nunique())

print("\n--- STANDARDISED CIRCLE NAMES ---")
print(sorted(operators["lsa_clean"].unique()))

# October missing circles
all_circles = set(operators["lsa_clean"].unique())

october_circles = set(
    operators.loc[
        operators["data_month"] == "2025-10",
        "lsa_clean"
    ].unique()
)

missing_circles = all_circles - october_circles

print("\n--- OCTOBER 2025 MISSING CIRCLES ---")
print("Expected circles:", len(all_circles))
print("Available circles:", len(october_circles))
print("Missing circles:", len(missing_circles))

for circle in sorted(missing_circles):
    print(circle)

# Monthly circle coverage
print("\n--- UNIQUE CIRCLES BY MONTH ---")
print(
    operators.groupby("data_month")["lsa_clean"]
    .nunique().to_string()
)

# Duplicate business keys
duplicate_keys = operators[
    operators.duplicated(
        subset=["data_month", "lsa_clean", "operator"],
        keep=False
    )
]

print("\n--- DUPLICATE BUSINESS KEYS ---")
print(duplicate_keys.to_string(index=False))


# ============================================================
# SECTION 5: OPERATOR-SPECIFIC INVESTIGATION
# ============================================================

print("\n========== OPERATOR INVESTIGATION ==========")

# MTNL missing values
mtnl_data = operators[
    operators["operator"] == "MTNL"
].copy()

print("\n--- MTNL MISSING VALUES BY MONTH ---")

print(
    mtnl_data.groupby("data_month").agg(
        total_records=("lsa", "size"),
        missing_subscribers=("subscribers", lambda x: x.isna().sum())
    ).to_string()
)

# MTNL available subscriber values
print("\n--- MTNL NON-MISSING SUBSCRIBERS ---")

print(
    mtnl_data[
        mtnl_data["subscribers"].notna()
    ][
        ["data_month", "lsa", "subscribers"]
    ].to_string(index=False)
)

# Suspicious MTNL values
print("\n--- MTNL VALUES ABOVE 1 MILLION ---")

mtnl_suspicious = mtnl_data[
    mtnl_data["subscribers"] > 1
]

print(
    mtnl_suspicious[
        ["data_month", "lsa", "subscribers"]
    ].to_string(index=False)
)

# Airtel and BSNL missing values
print("\n--- AIRTEL AND BSNL MISSING VALUES ---")

major_operators = operators[
    operators["operator"].isin(["Airtel", "BSNL"])
]

print(
    major_operators.groupby(
        ["data_month", "operator"]
    )["subscribers"].apply(
        lambda x: x.isna().sum()
    ).to_string()
)

# Major operator subscriber statistics
print("\n--- MAJOR OPERATOR STATISTICS ---")

major_data = operators[
    operators["operator"].isin(["Airtel", "Jio", "Vi"])
]

print(
    major_data.groupby("operator")["subscribers"]
    .agg(["min", "max", "mean", "count"])
)

# Negative subscriber values
print("\n--- NEGATIVE SUBSCRIBER VALUES ---")

negative_values = operators[
    operators["subscribers"] < 0
]

print(negative_values.to_string(index=False))


# ============================================================
# SECTION 6: INDUSTRY DATASET ANALYSIS
# ============================================================

print("\n========== INDUSTRY DATASET ==========")

print("Shape:", telecom.shape)

print("\n--- DATE RANGE ---")
print("Start:", telecom["data_month"].min())
print("End:", telecom["data_month"].max())

print("\n--- INDUSTRY MISSING VALUES ---")
print(telecom.isnull().sum())

print("\n--- INDUSTRY DATA SAMPLE ---")
print(telecom.head(10).to_string(index=False))

print("\n--- RECENT SUBSCRIBER TRENDS ---")

print(
    telecom[
        ["data_month", "wireless_total_mn",
         "wireline_total_mn", "total_subscribers_mn"]
    ].tail(15).to_string(index=False)
)


# ============================================================
# SECTION 7: INDUSTRY DATA VALIDATION
# ============================================================

print("\n========== INDUSTRY DATA VALIDATION ==========")

# Check total subscribers
telecom["calculated_total"] = (
    telecom["wireless_total_mn"] +
    telecom["wireline_total_mn"]
)

telecom["total_difference"] = (
    telecom["total_subscribers_mn"] -
    telecom["calculated_total"]
)

print("\n--- TOTAL SUBSCRIBER VALIDATION ---")
print(
    "Maximum absolute difference:",
    telecom["total_difference"].abs().max()
)

# Monthly subscriber changes
telecom["subscriber_change"] = (
    telecom["total_subscribers_mn"].diff()
)

print("\n--- RECENT MONTHLY SUBSCRIBER CHANGES ---")

print(
    telecom[
        ["data_month", "total_subscribers_mn",
         "subscriber_change"]
    ].tail(20).to_string(index=False)
)

# Timeline validation
dates = pd.PeriodIndex(telecom["data_month"], freq="M")

expected_dates = pd.period_range(
    start=dates.min(),
    end=dates.max(),
    freq="M"
)

missing_months = expected_dates.difference(dates)

print("\n--- MONTHLY TIMELINE CHECK ---")
print("Expected months:", len(expected_dates))
print("Available months:", len(dates))
print("Missing months:", list(missing_months))


# ============================================================
# SECTION 8: CREATE CLEANED ANALYSIS DATASET
# ============================================================

# Original telecom dataset remains unchanged
telecom_clean = telecom.drop(
    columns=["calculated_total", "total_difference", "subscriber_change"]
).copy()

# Documented November reporting revision
# Revised comparison figure from TRAI December 2025 report

original_november_value = 1187.48
revised_november_value = 1250.56

telecom_clean.loc[
    telecom_clean["data_month"] == "2025-11",
    "wireless_total_mn"
] = revised_november_value

# Recalculate total subscribers
telecom_clean["total_subscribers_mn"] = (
    telecom_clean["wireless_total_mn"] +
    telecom_clean["wireline_total_mn"]
)

# Create correction log
correction_log = pd.DataFrame([
    {
        "data_month": "2025-11",
        "column": "wireless_total_mn",
        "original_value": original_november_value,
        "corrected_value": revised_november_value,
        "reason": "Revised November comparison figure in December report",
        "source": "TRAI December 2025 report"
    }
])

# Add quality note
telecom_clean["data_quality_note"] = ""

telecom_clean.loc[
    telecom_clean["data_month"] == "2025-11",
    "data_quality_note"
] = "Revised reporting figure; previous-month comparison not directly comparable"

print("\n========== CLEANED DATASET ==========")

print("\n--- CORRECTION LOG ---")
print(correction_log.to_string(index=False))

print("\n--- NOVEMBER CORRECTION VERIFICATION ---")

print(
    telecom_clean[
        telecom_clean["data_month"].isin(
            ["2025-10", "2025-11", "2025-12"]
        )
    ][
        ["data_month", "wireless_total_mn",
         "wireline_total_mn", "total_subscribers_mn",
         "data_quality_note"]
    ].to_string(index=False)
)


# ============================================================
# SECTION 9: OVERALL TELECOM SUBSCRIBER GROWTH
# ============================================================

print("\n========== OVERALL TELECOM GROWTH ==========")

start_value = telecom_clean.iloc[0]["total_subscribers_mn"]
end_value = telecom_clean.iloc[-1]["total_subscribers_mn"]

absolute_growth = end_value - start_value
percentage_growth = (absolute_growth / start_value) * 100

print(f"Starting subscribers: {start_value:.2f} million")
print(f"Latest subscribers: {end_value:.2f} million")
print(f"Total increase: {absolute_growth:.2f} million")
print(f"Percentage growth: {percentage_growth:.2f}%")


# ============================================================
# SECTION 10: WIRELESS VS WIRELINE GROWTH
# ============================================================

print("\n========== WIRELESS VS WIRELINE ==========")

for column in ["wireless_total_mn", "wireline_total_mn"]:

    start = telecom_clean.iloc[0][column]
    end = telecom_clean.iloc[-1][column]

    increase = end - start
    growth = (increase / start) * 100

    print(f"\n{column}")
    print(f"Starting value: {start:.2f} million")
    print(f"Latest value: {end:.2f} million")
    print(f"Absolute increase: {increase:.2f} million")
    print(f"Growth: {growth:.2f}%")


# ============================================================
# SECTION 11: BROADBAND GROWTH
# ============================================================

print("\n========== BROADBAND GROWTH ==========")

start = telecom_clean.iloc[0]["broadband_total_mn"]
end = telecom_clean.iloc[-1]["broadband_total_mn"]

increase = end - start
growth = (increase / start) * 100

print(f"Starting broadband: {start:.2f} million")
print(f"Latest broadband: {end:.2f} million")
print(f"Absolute increase: {increase:.2f} million")
print(f"Percentage growth: {growth:.2f}%")


# ============================================================
# SECTION 12: WIRELESS VS WIRELINE BROADBAND
# ============================================================

print("\n========== BROADBAND TYPE ANALYSIS ==========")

for column in [
    "broadband_wireless_mn",
    "broadband_wireline_mn"
]:

    start = telecom_clean.iloc[0][column]
    end = telecom_clean.iloc[-1][column]

    if pd.isna(start) or pd.isna(end):
        print(f"\n{column}: Missing starting or latest value")
        continue

    increase = end - start
    growth = (increase / start) * 100

    print(f"\n{column}")
    print(f"Starting value: {start:.2f} million")
    print(f"Latest value: {end:.2f} million")
    print(f"Absolute increase: {increase:.2f} million")
    print(f"Growth: {growth:.2f}%")


# ============================================================
# SECTION 13: URBAN VS RURAL WIRELESS GROWTH
# ============================================================

print("\n========== URBAN VS RURAL GROWTH ==========")

for column in [
    "urban_wireless_mn",
    "rural_wireless_mn"
]:

    start = telecom_clean.iloc[0][column]
    end = telecom_clean.iloc[-1][column]

    increase = end - start
    growth = (increase / start) * 100

    print(f"\n{column}")
    print(f"Starting subscribers: {start:.2f} million")
    print(f"Latest subscribers: {end:.2f} million")
    print(f"Absolute increase: {increase:.2f} million")
    print(f"Growth: {growth:.2f}%")


# ============================================================
# SECTION 14: URBAN VS RURAL MARKET SHARE
# ============================================================

print("\n========== URBAN VS RURAL MARKET SHARE ==========")

for index in [0, len(telecom_clean) - 1]:

    row = telecom_clean.iloc[index]

    urban = row["urban_wireless_mn"]
    rural = row["rural_wireless_mn"]
    total = row["wireless_total_mn"]

    urban_share = (urban / total) * 100
    rural_share = (rural / total) * 100

    print(f"\nMonth: {row['data_month']}")
    print(f"Urban share: {urban_share:.2f}%")
    print(f"Rural share: {rural_share:.2f}%")


# ============================================================
# SECTION 15: MONTHLY WIRELESS SUBSCRIBER GROWTH
# ============================================================

print("\n========== MONTHLY WIRELESS GROWTH ==========")

telecom_clean["wireless_monthly_change"] = (
    telecom_clean["wireless_total_mn"].diff()
)

telecom_clean["wireless_monthly_growth_pct"] = (
    telecom_clean["wireless_total_mn"].pct_change() * 100
)

# Exclude November 2025 from month-on-month comparisons.
# Its revised value is not directly comparable with October's
# original reporting value.

november_mask = telecom_clean["data_month"] == "2025-11"

telecom_clean.loc[
    november_mask,
    ["wireless_monthly_change", "wireless_monthly_growth_pct"]
] = float("nan")

print("\n--- TOP 10 MONTHS BY SUBSCRIBER INCREASE ---")

print(
    telecom_clean.nlargest(10, "wireless_monthly_change")[
        ["data_month", "wireless_monthly_change",
         "wireless_monthly_growth_pct"]
    ].to_string(index=False)
)

print("\n--- BOTTOM 10 MONTHS BY SUBSCRIBER INCREASE ---")

print(
    telecom_clean.nsmallest(10, "wireless_monthly_change")[
        ["data_month", "wireless_monthly_change",
         "wireless_monthly_growth_pct"]
    ].to_string(index=False)
)


# ============================================================
# SECTION 16: FINAL DATA QUALITY SUMMARY
# ============================================================

print("\n========== FINAL DATA QUALITY SUMMARY ==========")

print("\nOriginal telecom dataset shape:", telecom.shape)
print("Cleaned telecom dataset shape:", telecom_clean.shape)

print("\nOriginal November wireless value:",
      original_november_value)

print("Revised November wireless value:",
      revised_november_value)

print("\nCorrected November total subscribers:")

print(
    telecom_clean.loc[
        telecom_clean["data_month"] == "2025-11",
        "total_subscribers_mn"
    ].iloc[0]
)

print("\nNovember monthly growth comparison:")
print("Excluded because reporting versions differ.")

print("\nData understanding and initial EDA completed.")

# Save cleaned dataset for further analysis
telecom_clean.to_parquet("telecom_clean.parquet", index=False)

print("\nCleaned dataset saved successfully!")