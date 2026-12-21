import pandas as pd
from pathlib import Path

# =============================================================
# STEP 07: DECEMBER 2025 TRAI ANNEXURE-II RECONCILIATION
# =============================================================
# Compares December 2025 operator x LSA values in the corrected
# dataset against official TRAI Annexure-II values.
#
# IMPORTANT:
# - Does NOT modify operators_corrected.parquet.
# - TRAI's December report contains November and December columns.
# - Enter official figures in subscribers (not millions) in the
#   generated reference template, then run this script again.
# - Blank TRAI cells mean not reported/not applicable; do not
#   convert them to zero (especially for MTNL).
# =============================================================

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "operators_corrected.parquet"
REFERENCE_FILE = BASE_DIR / "trai_december_annexure_ii_reference.csv"

TARGET_MONTH = pd.Timestamp("2025-12-01")
OPERATORS = ["Airtel", "Reliance Com.", "Vi", "BSNL", "MTNL", "Jio"]

# Canonical 22 LSA names used in the project.
LSAS = [
    "Andhra Pradesh", "Assam", "Bihar", "Delhi", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jammu & Kashmir", "Karnataka", "Kerala",
    "Kolkata", "Madhya Pradesh", "Maharashtra", "Mumbai", "North East",
    "Odisha", "Punjab", "Rajasthan", "Tamil Nadu",
    "Uttar Pradesh (East)", "Uttar Pradesh (West)", "West Bengal"
]

# Names used in TRAI's Annexure-II.
LSA_ALIASES = {
    "J & K": "Jammu & Kashmir",
    "J&K": "Jammu & Kashmir",
    "U.P.(E)": "Uttar Pradesh (East)",
    "U.P. (E)": "Uttar Pradesh (East)",
    "U.P.(W)": "Uttar Pradesh (West)",
    "U.P. (W)": "Uttar Pradesh (West)",
}

OPERATOR_ALIASES = {
    "Bharti Airtel": "Airtel",
    "Airtel": "Airtel",
    "Reliance Com.": "Reliance Com.",
    "Reliance Communications": "Reliance Com.",
    "Vodafone Idea": "Vi",
    "Vi": "Vi",
    "BSNL": "BSNL",
    "MTNL": "MTNL",
    "Reliance Jio": "Jio",
    "Jio": "Jio",
}


def normalise_lsa(value):
    value = str(value).strip()
    return LSA_ALIASES.get(value, value)


def create_reference_template(dataset_december):
    """Create a 132-row official-value input template once."""
    template = pd.MultiIndex.from_product(
        [OPERATORS, LSAS], names=["operator", "lsa"]
    ).to_frame(index=False)

    template = template.merge(
        dataset_december[["operator", "lsa", "dataset_december_mn"]],
        on=["operator", "lsa"], how="left"
    )

    # Enter the official TRAI December subscriber count in this column.
    # Keep blank where TRAI does not publish a value for that operator/LSA.
    template["trai_december_subscribers"] = pd.NA
    template["source_page"] = "Annexure-II, printed page 19"
    template.to_csv(REFERENCE_FILE, index=False)

    print("\nCreated official TRAI input template:")
    print(REFERENCE_FILE)
    print("\nNext: open the CSV and enter the December figures from")
    print("Annexure-II in trai_december_subscribers (actual subscribers).")
    print("Leave genuinely blank TRAI cells empty; do not enter zero.")


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find {INPUT_FILE.name}. Keep this script in the same "
            "folder as operators_corrected.parquet."
        )

    data = pd.read_parquet(INPUT_FILE)
    required = {"data_month", "operator", "subscribers", "analysis_eligible", "lsa_clean"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}. Run Script 04 first.")

    data["data_month"] = pd.to_datetime(data["data_month"])
    data["operator_clean"] = data["operator"].astype(str).str.strip().map(OPERATOR_ALIASES)
    data["lsa"] = data["lsa_clean"].map(normalise_lsa)

    dec = data[
        (data["data_month"] == TARGET_MONTH)
        & (data["analysis_eligible"] == True)
        & data["subscribers"].notna()
        & data["operator_clean"].notna()
    ].copy()

    dataset_december = (
        dec.groupby(["operator_clean", "lsa"], as_index=False)["subscribers"]
        .sum(min_count=1)
        .rename(columns={
            "operator_clean": "operator",
            "subscribers": "dataset_december_mn"
        })
    )

    expected = pd.MultiIndex.from_product(
        [OPERATORS, LSAS], names=["operator", "lsa"]
    ).to_frame(index=False)
    dataset_december = expected.merge(
        dataset_december, on=["operator", "lsa"], how="left"
    )

    # MTNL is reported only for Delhi and Mumbai. Other LSA blanks are
    # structurally not applicable and are not treated as missing coverage.
    dataset_december.loc[
        (dataset_december["operator"] == "MTNL")
        & (~dataset_december["lsa"].isin(["Delhi", "Mumbai"])),
        "dataset_december_mn"
    ] = pd.NA

    if not REFERENCE_FILE.exists():
        create_reference_template(dataset_december)
        return

    reference = pd.read_csv(REFERENCE_FILE)
    required_ref = {"operator", "lsa", "trai_december_subscribers"}
    missing_ref = required_ref - set(reference.columns)
    if missing_ref:
        raise ValueError(f"Reference CSV is missing columns: {sorted(missing_ref)}")

    reference["lsa"] = reference["lsa"].map(normalise_lsa)
    reference["trai_december_subscribers"] = pd.to_numeric(
        reference["trai_december_subscribers"], errors="coerce"
    )

    result = dataset_december.merge(
        reference[["operator", "lsa", "trai_december_subscribers"]],
        on=["operator", "lsa"], how="left", validate="one_to_one"
    )

    # Dataset subscribers are in millions; TRAI table is actual subscribers.
    result["trai_december_mn"] = result["trai_december_subscribers"] / 1_000_000
    result["difference_mn"] = (
        result["dataset_december_mn"] - result["trai_december_mn"]
    )
    result["absolute_difference_subscribers"] = (
        result["difference_mn"].abs() * 1_000_000
    )

    result["validation_status"] = "Official value not entered"
    entered = result["trai_december_subscribers"].notna()
    comparable = entered & result["dataset_december_mn"].notna()
    missing_dataset = entered & result["dataset_december_mn"].isna()

    # Values are compared to nearest subscriber; tolerance is 1 subscriber.
    result.loc[comparable, "validation_status"] = "Review"
    result.loc[
        comparable & (result["absolute_difference_subscribers"] <= 1),
        "validation_status"
    ] = "Match"
    result.loc[missing_dataset, "validation_status"] = "Missing dataset value"

    output = BASE_DIR / "airtel_and_operator_december_circle_reconciliation.csv"
    result.to_csv(output, index=False)

    summary = (
        result[result["trai_december_subscribers"].notna()]
        .groupby("operator", as_index=False)
        .agg(
            circles_with_official_values=("trai_december_subscribers", "count"),
            matches=("validation_status", lambda s: (s == "Match").sum()),
            reviews=("validation_status", lambda s: (s == "Review").sum()),
            missing_dataset_values=("validation_status", lambda s: (s == "Missing dataset value").sum()),
            dataset_total_mn=("dataset_december_mn", "sum"),
            trai_total_mn=("trai_december_mn", "sum"),
        )
    )
    summary["difference_mn"] = summary["dataset_total_mn"] - summary["trai_total_mn"]
    summary.to_csv(BASE_DIR / "december_operator_reconciliation_summary.csv", index=False)

    print("\n========== STEP 07: DECEMBER TRAI RECONCILIATION ==========")
    print("Dataset rows for December:", len(dec))
    print("Official circle values entered:", int(entered.sum()))
    print("\nOperator summary (millions):")
    print(summary.round(6).to_string(index=False))
    print("\nCircle-level reconciliation saved to:", output.name)
    print("Operator summary saved to: december_operator_reconciliation_summary.csv")
    print("\nOriginal Parquet file was not modified.")


if __name__ == "__main__":
    main()
