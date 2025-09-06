
import pandas as pd
import numpy as np

# -----------------------------
# 1. File Parser
# -----------------------------
def process_file(file, file_type):
    """Reads uploaded files (Excel, CSV, PDF placeholder)."""
    if file_type.endswith("csv"):
        return pd.read_csv(file)
    elif file_type.endswith(("xlsx", "xls")):
        return pd.read_excel(file)
    elif file_type.endswith("pdf"):
        # TODO: plug in pdfplumber / camelot for real parsing
        return pd.DataFrame({"Message": ["PDF parsing not implemented"]})
    else:
        return pd.DataFrame()


# -----------------------------
# 2. Feature Extraction
# -----------------------------

def extract_bank_features(df: pd.DataFrame):
    """Extract features from Bank statement."""
    if df.empty:
        return {"income_stability": 0, "overdraft_rate": 1}

    inflows = df[df["Type"] == "CREDIT"]["Amount"] if "Type" in df.columns else df.iloc[:, 1]
    income_mean = inflows.mean()
    income_std = inflows.std() if inflows.std() > 0 else 1
    overdrafts = (df["Balance"] < 0).mean() if "Balance" in df.columns else 0

    return {
        "income_stability": float(income_mean / income_std),  # higher = better
        "overdraft_rate": float(overdrafts)                   # lower = better
    }


def extract_momo_features(df: pd.DataFrame):
    """Extract features from MoMo statement."""
    if df.empty:
        return {"net_savings_rate": 0, "tx_frequency": 0, "inflow_consistency": 0}

    inflows = df[df["Type"] == "IN"]["Amount"] if "Type" in df.columns else df.iloc[:, 1]
    outflows = df[df["Type"] == "OUT"]["Amount"] if "Type" in df.columns else df.iloc[:, 1]

    total_in = inflows.sum()
    total_out = outflows.sum()
    net_savings_rate = (total_in - total_out) / total_in if total_in > 0 else 0

    tx_frequency = len(df) / 30  # assume 1 month window
    inflow_std = inflows.std() if inflows.std() > 0 else 1
    inflow_consistency = inflows.mean() / inflow_std

    return {
        "net_savings_rate": float(net_savings_rate),
        "tx_frequency": float(min(tx_frequency, 1)),  # cap at 1
        "inflow_consistency": float(min(inflow_consistency, 1))
    }


def extract_creditcard_features(df: pd.DataFrame):
    """Extract features from Credit Card statement."""
    if df.empty:
        return {"late_payment_rate": 1, "utilization_rate": 1}

    late_payment_rate = df["LatePayment"].mean() if "LatePayment" in df.columns else 0.1
    utilization_rate = df["Utilization"].mean() if "Utilization" in df.columns else 0.3

    return {
        "late_payment_rate": float(late_payment_rate),
        "utilization_rate": float(utilization_rate)
    }


def extract_uber_features(df: pd.DataFrame):
    """Extract features from Uber rides."""
    if df.empty:
        return {"ride_consistency": 0, "late_night_ratio": 0.5, "monthly_spend": 0}

    total_rides = len(df)
    late_night_rides = df[df["Hour"] >= 22].shape[0] if "Hour" in df.columns else 0
    monthly_spend = df["Amount"].sum() if "Amount" in df.columns else 0

    return {
        "ride_consistency": float(min(total_rides / 30, 1)),
        "late_night_ratio": float(late_night_rides / total_rides) if total_rides > 0 else 0,
        "monthly_spend": float(monthly_spend)
    }


# -----------------------------
# 3. Scoring Functions
# -----------------------------
def compute_scores(bank, momo, cc, uber):
    # Normalize sub-scores to 0–100
    bank_score = (60 * bank["income_stability"] + 40 * (1 - bank["overdraft_rate"])) * 100
    momo_score = (50 * momo["net_savings_rate"] +
                  30 * momo["tx_frequency"] +
                  20 * momo["inflow_consistency"]) * 100
    cc_score = (70 * (1 - cc["late_payment_rate"]) +
                30 * (1 - cc["utilization_rate"])) * 100
    uber_score = (50 * uber["ride_consistency"] +
                  30 * (1 - uber["late_night_ratio"]) +
                  20 * (uber["monthly_spend"] / (uber["monthly_spend"] + 1))) * 100

    # Weighted overall score
    combined = (0.35 * bank_score +
                0.35 * momo_score +
                0.20 * cc_score +
                0.10 * uber_score)

    # Rescale to 300–850 like FICO
    final_score = 300 + (combined / 100) * (850 - 300)
    return round(final_score), {
        "BankScore": round(bank_score, 2),
        "MoMoScore": round(momo_score, 2),
        "CreditCardScore": round(cc_score, 2),
        "UberScore": round(uber_score, 2)
    }


def generate_credit_score(momo_df, bank_df, uber_df, cc_df):
    bank = extract_bank_features(bank_df)
    momo = extract_momo_features(momo_df)
    cc = extract_creditcard_features(cc_df)
    uber = extract_uber_features(uber_df)

    score, details = compute_scores(bank, momo, cc, uber)
    return score, details
