import os
import sys
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import joblib
import torch

from imblearn.over_sampling import SMOTE
from sklearn.metrics import precision_recall_curve

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)

from loguru import logger

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from training.feature_engineering import (
    load_and_engineer,
    FEATURE_COLUMNS,
    TARGET_COLUMN,
)
from models.ensemble import FraudEnsemble
from inference.explainer import FraudExplainer


def train():

    os.makedirs(config.ARTIFACTS_DIR, exist_ok=True)
    os.makedirs(config.DATA_PROCESSED, exist_ok=True)

    mlflow.set_tracking_uri(config.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(config.EXPERIMENT_NAME)

    # ─────────────────────────────────────────────────────
    # Load Dataset
    # ─────────────────────────────────────────────────────

    df = load_and_engineer(config.DATA_RAW)

    X = df[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    y = df[TARGET_COLUMN].to_numpy(dtype=np.int32)

    normal_count = int(np.sum(y == 0))
    fraud_count = int(np.sum(y == 1))

    logger.info(f"Class distribution — Normal: {normal_count:,} | Fraud: {fraud_count:,}")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y,
    )

    # ─────────────────────────────────────────────────────
    # Handle Class Imbalance (SMOTE)
    # ─────────────────────────────────────────────────────

    smote = SMOTE(sampling_strategy=0.1, random_state=42)  # type: ignore

    resampled = smote.fit_resample(X_train, y_train)
    X_train_res = resampled[0]
    y_train_res = resampled[1]

    # Ensure numpy arrays (fix Pylance type warnings)
    X_train = np.asarray(X_train_res, dtype=np.float32)
    y_train = np.asarray(y_train_res, dtype=np.int32)

    # ─────────────────────────────────────────────────────
    # Training
    # ─────────────────────────────────────────────────────

    with mlflow.start_run(run_name="ensemble_v1"):

        ensemble = FraudEnsemble()
        ensemble.fit(X_train, y_train)

        # ─────────────────────────────────────────────────────
        # Fast Vectorized Evaluation
        # ─────────────────────────────────────────────────────

        logger.info("Evaluating on test set...")

        X_scaled = ensemble.scaler.transform(X_test)

        # XGBoost
        xgb_probs = ensemble.xgb.predict_proba(X_scaled)[:, 1]

        # Isolation Forest
        iso_scores = ensemble.iso_forest.score_samples(X_scaled)
        iso_probs = np.clip(1 - (iso_scores + 0.5), 0, 1)

        # Autoencoder
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        X_tensor = torch.FloatTensor(X_scaled).to(device)

        assert ensemble.autoencoder is not None
        assert ensemble.ae_threshold is not None

        ae_errors = ensemble.autoencoder.reconstruction_error(X_tensor)

        ae_probs = np.clip(ae_errors / (ensemble.ae_threshold * 2), 0, 1)

        # Ensemble score
        ensemble_scores = (
            ensemble.WEIGHTS["xgboost"] * xgb_probs
            + ensemble.WEIGHTS["isolation_forest"] * iso_probs
            + ensemble.WEIGHTS["autoencoder"] * ae_probs
        )

        y_prob = ensemble_scores

        # ─────────────────────────────────────────────────────
        # Optimal Threshold
        # ─────────────────────────────────────────────────────

        precision_arr, recall_arr, thresholds = precision_recall_curve(y_test, y_prob)

        f1_scores = 2 * (precision_arr * recall_arr) / (precision_arr + recall_arr + 1e-8)

        best_idx = int(np.argmax(f1_scores))

        best_threshold = float(thresholds[best_idx])

        logger.info(f"Optimal threshold: {best_threshold:.4f}")

        y_pred = (y_prob >= best_threshold).astype(int)

        # ─────────────────────────────────────────────────────
        # Metrics
        # ─────────────────────────────────────────────────────

        auc = float(roc_auc_score(y_test, y_prob))
        precision_val = float(precision_score(y_test, y_pred, zero_division=0))
        recall_val = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))

        logger.info(f"\n{'='*50}")
        logger.info(f"  AUC-ROC   : {auc:.4f}")
        logger.info(f"  Precision : {precision_val:.4f}")
        logger.info(f"  Recall    : {recall_val:.4f}")
        logger.info(f"  F1 Score  : {f1:.4f}")
        logger.info(f"{'='*50}")

        logger.info(
            f"\n{classification_report(y_test, y_pred, target_names=['Normal', 'Fraud'])}"
        )

        # ─────────────────────────────────────────────────────
        # MLflow Logging
        # ─────────────────────────────────────────────────────

        mlflow.log_params(
            {
                "model_type": "XGBoost+IsolationForest+Autoencoder",
                "n_features": int(len(FEATURE_COLUMNS)),
                "train_samples": int(len(X_train)),
                "fraud_ratio": float(np.mean(y_train)),
            }
        )

        mlflow.log_metrics(
            {
                "auc_roc": auc,
                "precision": precision_val,
                "recall": recall_val,
                "f1_score": f1,
            }
        )

        # ─────────────────────────────────────────────────────
        # SHAP Explainer
        # ─────────────────────────────────────────────────────

        explainer = FraudExplainer(ensemble.xgb, ensemble.scaler)

        explainer.build(np.asarray(X_train))

        joblib.dump(explainer, f"{config.ARTIFACTS_DIR}/explainer.pkl")

        # ─────────────────────────────────────────────────────
        # Save Models
        # ─────────────────────────────────────────────────────

        ensemble.save(config.ARTIFACTS_DIR)

        joblib.dump(
            FEATURE_COLUMNS,
            f"{config.ARTIFACTS_DIR}/feature_columns.pkl",
        )

        metrics = {
            "auc_roc": round(auc, 4),
            "precision": round(precision_val, 4),
            "recall": round(recall_val, 4),
            "f1_score": round(f1, 4),
            "best_threshold": best_threshold,
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "fraud_ratio": round(float(np.mean(y)), 6),
        }

        joblib.dump(metrics, f"{config.ARTIFACTS_DIR}/metrics.pkl")

        logger.info(f"✅ All artifacts saved to {config.ARTIFACTS_DIR}")

        return metrics


if __name__ == "__main__":
    train()