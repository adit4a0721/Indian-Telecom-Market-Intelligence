
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


# =====================================================
# SETTINGS
# =====================================================

# True = Display charts
# False = Do not open chart windows

SHOW_CHARTS = False


# Function to display or close charts
def finish_chart():

    if SHOW_CHARTS:
        plt.show()

    plt.close()


# =====================================================
# STEP 1: LOAD THE CLEANED DATASET
# =====================================================

print("\nLoading telecom dataset...")

try:
    telecom = pd.read_parquet("telecom_clean.parquet")
    print("Dataset loaded successfully!")

except FileNotFoundError:
    print("ERROR: telecom_clean.parquet not found!")
    print("Please run 01_data_understanding.py first.")
    raise SystemExit


# =====================================================
# STEP 2: DATA PREPARATION
# =====================================================

telecom["data_month"] = pd.to_datetime(telecom["data_month"])

telecom = telecom.sort_values("data_month")
telecom = telecom.reset_index(drop=True)

print("\n========== DATASET INFORMATION ==========")

print("Number of rows:", telecom.shape[0])
print("Number of columns:", telecom.shape[1])

print("\nFirst 5 records:")
print(telecom.head())


# =====================================================
# STEP 3: TOTAL TELECOM SUBSCRIBER GROWTH
# =====================================================

plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["total_subscribers_mn"],
    marker="o",
    markersize=3,
    linewidth=2,
    label="Total Subscribers"
)

# Starting and ending values
start = telecom.iloc[0]
end = telecom.iloc[-1]

plt.annotate(
    f'{start["total_subscribers_mn"]:.2f} Mn',
    (start["data_month"], start["total_subscribers_mn"]),
    xytext=(10, -20),
    textcoords="offset points"
)

plt.annotate(
    f'{end["total_subscribers_mn"]:.2f} Mn',
    (end["data_month"], end["total_subscribers_mn"]),
    xytext=(-65, 10),
    textcoords="offset points"
)

plt.title("India's Total Telecom Subscriber Growth (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Subscribers (Millions)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

finish_chart()


# =====================================================
# STEP 4: WIRELESS VS WIRELINE SUBSCRIBERS
# =====================================================

plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["wireless_total_mn"],
    label="Wireless Subscribers",
    linewidth=2
)

plt.plot(
    telecom["data_month"],
    telecom["wireline_total_mn"],
    label="Wireline Subscribers",
    linewidth=2
)

plt.title("Wireless vs Wireline Subscribers in India (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Subscribers (Millions)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

finish_chart()


# =====================================================
# STEP 5: BROADBAND SUBSCRIBER GROWTH
# =====================================================

plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["broadband_total_mn"],
    marker="o",
    markersize=3,
    linewidth=2,
    label="Total Broadband Subscribers"
)

plt.title("India's Broadband Subscriber Growth (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Broadband Subscribers (Millions)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

finish_chart()


# =====================================================
# STEP 6: WIRELESS VS WIRELINE BROADBAND
# =====================================================

plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["broadband_wireless_mn"],
    label="Wireless Broadband",
    linewidth=2
)

plt.plot(
    telecom["data_month"],
    telecom["broadband_wireline_mn"],
    label="Wireline Broadband",
    linewidth=2
)

plt.title("Wireless vs Wireline Broadband Subscribers (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Broadband Subscribers (Millions)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

finish_chart()


# =====================================================
# STEP 7: URBAN VS RURAL WIRELESS SUBSCRIBERS
# =====================================================

plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["urban_wireless_mn"],
    label="Urban Wireless Subscribers",
    linewidth=2
)

plt.plot(
    telecom["data_month"],
    telecom["rural_wireless_mn"],
    label="Rural Wireless Subscribers",
    linewidth=2
)

plt.title("Urban vs Rural Wireless Subscribers in India (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Subscribers (Millions)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

finish_chart()


# =====================================================
# STEP 8: URBAN VS RURAL WIRELESS MARKET SHARE
# =====================================================

# Calculate combined urban and rural subscribers
telecom["urban_rural_total"] = (
    telecom["urban_wireless_mn"] +
    telecom["rural_wireless_mn"]
)

# Calculate market share
telecom["urban_share_pct"] = (
    telecom["urban_wireless_mn"] /
    telecom["urban_rural_total"]
) * 100

telecom["rural_share_pct"] = (
    telecom["rural_wireless_mn"] /
    telecom["urban_rural_total"]
) * 100


# Create market share chart
plt.figure(figsize=(13, 6))

plt.plot(
    telecom["data_month"],
    telecom["urban_share_pct"],
    label="Urban Market Share",
    linewidth=2
)

plt.plot(
    telecom["data_month"],
    telecom["rural_share_pct"],
    label="Rural Market Share",
    linewidth=2
)

plt.title("Urban vs Rural Wireless Market Share (2016–2026)")
plt.xlabel("Year")
plt.ylabel("Market Share (%)")

plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

finish_chart()


# Display market share results
print("\n========== URBAN VS RURAL MARKET SHARE ==========")

print("\nJanuary 2016:")
print("Urban Share:", round(telecom.iloc[0]["urban_share_pct"], 2), "%")
print("Rural Share:", round(telecom.iloc[0]["rural_share_pct"], 2), "%")

print("\nJanuary 2026:")
print("Urban Share:", round(telecom.iloc[-1]["urban_share_pct"], 2), "%")
print("Rural Share:", round(telecom.iloc[-1]["rural_share_pct"], 2), "%")


# =====================================================
# STEP 9: ANNUAL TELECOM SUBSCRIBER GROWTH
# =====================================================

# Select January records for each year
annual_data = telecom[
    telecom["data_month"].dt.month == 1
].copy()

annual_data = annual_data.sort_values("data_month")

# Calculate annual percentage growth
annual_data["total_growth_pct"] = (
    annual_data["total_subscribers_mn"].pct_change() * 100
)

annual_data["wireless_growth_pct"] = (
    annual_data["wireless_total_mn"].pct_change() * 100
)

annual_data["wireline_growth_pct"] = (
    annual_data["wireline_total_mn"].pct_change() * 100
)


# Display annual growth results
print("\n========== ANNUAL SUBSCRIBER GROWTH ==========")

print(
    annual_data[
        [
            "data_month",
            "total_subscribers_mn",
            "total_growth_pct",
            "wireless_growth_pct",
            "wireline_growth_pct"
        ]
    ].round(2).to_string(index=False)
)


# =====================================================
# STEP 10: FINAL SUMMARY
# =====================================================

print("\n========== EDA COMPLETED ==========")

print("1. Total telecom subscriber growth analysed.")
print("2. Wireless vs wireline subscribers analysed.")
print("3. Broadband subscriber growth analysed.")
print("4. Wireless vs wireline broadband analysed.")
print("5. Urban vs rural subscribers analysed.")
print("6. Urban vs rural market share calculated.")
print("7. Annual subscriber growth calculated.")

if SHOW_CHARTS:
    print("\nCharts were displayed successfully.")
else:
    print("\nChart display is OFF.")
    print("Change SHOW_CHARTS = True to view charts.")

print("\nNext step: Advanced Telecom Market Analysis.")


# =====================================================
# STEP 9: ANNUAL TELECOM SUBSCRIBER GROWTH
# =====================================================

# Select January records for each year
annual_data = telecom[
    telecom["data_month"].dt.month == 1
].copy()

# Sort by year
annual_data = annual_data.sort_values("data_month")

# Calculate annual percentage growth
annual_data["total_growth_pct"] = (
    annual_data["total_subscribers_mn"].pct_change() * 100
)

annual_data["wireless_growth_pct"] = (
    annual_data["wireless_total_mn"].pct_change() * 100
)

annual_data["wireline_growth_pct"] = (
    annual_data["wireline_total_mn"].pct_change() * 100
)

# Display annual results
print("\n========== ANNUAL SUBSCRIBER GROWTH ==========")

print(
    annual_data[
        [
            "data_month",
            "total_subscribers_mn",
            "total_growth_pct",
            "wireless_growth_pct",
            "wireline_growth_pct"
        ]
    ].round(2).to_string(index=False)
)
