import pandas as pd
import numpy as np
from loguru import logger


TARGET_COLUMN = "Class"

FEATURE_COLUMNS = [
    "Time",
    "Amount",
    "Amount_log",
    "Amount_zscore",
    "V1","V2","V3","V4","V5","V6","V7","V8","V9","V10",
    "V11","V12","V13","V14","V15","V16","V17","V18","V19",
    "V20","V21","V22","V23","V24","V25","V26","V27","V28"
]


def load_and_engineer(filepath: str) -> pd.DataFrame:

    logger.info(f"Loading dataset from {filepath}")

    df = pd.read_csv(filepath)

    logger.info(f"Raw shape: {df.shape}")

    # ── Basic validation ──────────────────────────────────────────────────────
    if TARGET_COLUMN not in df.columns:
        raise ValueError("Dataset must contain 'Class' column as fraud label")

    # ── Feature 1: Log transform of amount (reduces skew) ─────────────────────
    df["Amount_log"] = np.log1p(df["Amount"])

    # ── Feature 2: Z-score normalization indicator ────────────────────────────
    df["Amount_zscore"] = (df["Amount"] - df["Amount"].mean()) / (df["Amount"].std() + 1e-6)

    # ── Remove missing values (if any) ────────────────────────────────────────
    df = df.dropna()

    logger.info(f"Engineered shape: {df.shape}")

    fraud_rate = df[TARGET_COLUMN].mean()
    logger.info(f"Fraud rate: {fraud_rate:.4%}")

    return df