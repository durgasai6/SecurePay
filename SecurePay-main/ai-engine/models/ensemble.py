import numpy as np
import joblib
import torch
from typing import Optional
from xgboost import XGBClassifier
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from loguru import logger
from models.autoencoder import FraudAutoencoder, device


class FraudEnsemble:
    """
    3-model ensemble:
      1. XGBoost — supervised fraud classifier
      2. IsolationForest — unsupervised anomaly detector
      3. Autoencoder — deep anomaly detector

    Final risk score = weighted combination of all three models.
    """

    WEIGHTS = {
        "xgboost": 0.60,
        "isolation_forest": 0.20,
        "autoencoder": 0.20,
    }

    def __init__(self):

        self.xgb = XGBClassifier(
                n_estimators=600,
                max_depth=8,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                gamma=1,
                min_child_weight=5,
                eval_metric="auc",
                random_state=42,
                n_jobs=-1,
                tree_method="hist",
        )

        self.iso_forest = IsolationForest(
            n_estimators=200,
            contamination=0.01,
            random_state=42,
            n_jobs=-1,
        )

        self.autoencoder: Optional[FraudAutoencoder] = None
        self.scaler = StandardScaler()

        self.ae_threshold: Optional[float] = None
        self.input_dim: Optional[int] = None

    # ───────────────── TRAINING ─────────────────

    def fit(self, X_train: np.ndarray, y_train: np.ndarray):

        from models.autoencoder import train_autoencoder

        self.input_dim = int(X_train.shape[1])

        logger.info(
            f"Training ensemble on {X_train.shape[0]} samples, {self.input_dim} features"
        )

        # Scale features
        X_scaled = self.scaler.fit_transform(X_train)

        # ── Train XGBoost
        logger.info("Training XGBoost...")

        scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
        self.xgb.set_params(scale_pos_weight=scale_pos_weight)
        self.xgb.fit(
            X_scaled,
            y_train,
            eval_set=[(X_scaled, y_train)],
            verbose=False,
        )

        # ── Train Isolation Forest
        logger.info("Training Isolation Forest...")
        self.iso_forest.fit(X_scaled)

        # ── Train Autoencoder (only normal samples)
        logger.info("Training Autoencoder on normal transactions only...")

        X_normal = X_scaled[y_train == 0]

        assert self.input_dim is not None

        self.autoencoder = train_autoencoder(X_normal, self.input_dim)

        normal_tensor = torch.FloatTensor(X_normal)

        assert self.autoencoder is not None

        errors = self.autoencoder.reconstruction_error(normal_tensor)

        self.ae_threshold = float(np.percentile(errors, 95))

        logger.info(
            f"Autoencoder anomaly threshold (95th percentile): {self.ae_threshold:.6f}"
        )

        logger.info("✅ Ensemble training complete")

    # ───────────────── INFERENCE ─────────────────

    def predict_score(self, X: np.ndarray) -> dict:

        X_scaled = self.scaler.transform(X)

        # XGBoost probability
        xgb_prob = float(self.xgb.predict_proba(X_scaled)[0][1])

        # Isolation Forest anomaly probability
        iso_score_raw = float(self.iso_forest.score_samples(X_scaled)[0])
        iso_prob = float(np.clip(1 - (iso_score_raw + 0.5), 0, 1))

        assert self.autoencoder is not None
        assert self.ae_threshold is not None

        X_tensor = torch.FloatTensor(X_scaled)

        ae_error = float(self.autoencoder.reconstruction_error(X_tensor)[0])

        ae_prob = float(np.clip(ae_error / (self.ae_threshold * 2), 0, 1))

        # Ensemble weighted score
        ensemble_score = (
            self.WEIGHTS["xgboost"] * xgb_prob
            + self.WEIGHTS["isolation_forest"] * iso_prob
            + self.WEIGHTS["autoencoder"] * ae_prob
        )

        risk_score = round(float(ensemble_score * 100), 2)

        return {
            "risk_score": risk_score,
            "risk_tier": self._get_tier(risk_score),
            "sub_scores": {
                "xgboost": round(float(xgb_prob * 100), 2),
                "isolation_forest": round(float(iso_prob * 100), 2),
                "autoencoder": round(float(ae_prob * 100), 2),
            },
        }

    # ───────────────── RISK TIERS ─────────────────

    def _get_tier(self, score: float) -> str:

        if score <= 30:
            return "LOW"

        elif score <= 60:
            return "MEDIUM"

        elif score <= 85:
            return "HIGH"

        else:
            return "CRITICAL"

    # ───────────────── SAVE MODEL ─────────────────

    def save(self, path: str):

        assert self.autoencoder is not None

        torch.save(self.autoencoder.state_dict(), f"{path}/autoencoder.pt")

        joblib.dump(self.xgb, f"{path}/xgboost.pkl")
        joblib.dump(self.iso_forest, f"{path}/isolation_forest.pkl")
        joblib.dump(self.scaler, f"{path}/scaler.pkl")

        joblib.dump(
            {
                "ae_threshold": self.ae_threshold,
                "input_dim": self.input_dim,
            },
            f"{path}/meta.pkl",
        )

        logger.info(f"✅ Model saved to {path}")

    # ───────────────── LOAD MODEL ─────────────────

    def load(self, path: str):

        meta = joblib.load(f"{path}/meta.pkl")

        self.ae_threshold = meta["ae_threshold"]
        self.input_dim = meta["input_dim"]

        self.xgb = joblib.load(f"{path}/xgboost.pkl")
        self.iso_forest = joblib.load(f"{path}/isolation_forest.pkl")
        self.scaler = joblib.load(f"{path}/scaler.pkl")

        assert self.input_dim is not None

        self.autoencoder = FraudAutoencoder(self.input_dim).to(device)

        self.autoencoder.load_state_dict(
            torch.load(f"{path}/autoencoder.pt", map_location=device)
        )

        self.autoencoder.eval()

        logger.info(f"✅ Model loaded from {path}")
