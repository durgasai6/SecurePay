import os
import sys
import numpy as np
import joblib
from typing import Optional, Dict, Any
from loguru import logger

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from models.ensemble import FraudEnsemble
from models.rule_engine import RuleEngine
from inference.explainer import FraudExplainer
from training.feature_engineering import FEATURE_COLUMNS


class FraudPredictor:
    """
    Singleton fraud predictor used by API.

    Combines:
    - ML ensemble (XGBoost + IsolationForest + Autoencoder)
    - Rule engine
    - SHAP explainability
    """

    _instance = None

    def __init__(self):

        self.ensemble = FraudEnsemble()
        self.rule_engine = RuleEngine()

        self.explainer: Optional[FraudExplainer] = None
        self.metrics: Dict[str, Any] = {}

        self._loaded = False

    # ───────────────── Singleton Loader ─────────────────

    @classmethod
    def get_instance(cls):

        if cls._instance is None:
            cls._instance = cls()
            cls._instance.load()

        return cls._instance

    # ───────────────── Load Artifacts ─────────────────

    def load(self):

        logger.info("Loading fraud detection models...")

        self.ensemble.load(config.ARTIFACTS_DIR)

        explainer_path = f"{config.ARTIFACTS_DIR}/explainer.pkl"
        if os.path.exists(explainer_path):
            self.explainer = joblib.load(explainer_path)

        metrics_path = f"{config.ARTIFACTS_DIR}/metrics.pkl"
        if os.path.exists(metrics_path):
            self.metrics = joblib.load(metrics_path)

        self._loaded = True

        logger.info("✅ Fraud predictor ready")

    # ───────────────── Prediction ─────────────────

    def predict(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict fraud risk for a single transaction.
        """

        features = self._extract_features(transaction)

        # Ensure correct order of features
        X = np.array([[features.get(col, 0.0) for col in FEATURE_COLUMNS]], dtype=np.float32)

        # ML prediction
        ml_result = self.ensemble.predict_score(X)

        # Rule engine
        rule_result = self.rule_engine.evaluate(features)

        # Combine scores
        final_score = min(
            ml_result["risk_score"] + rule_result.rule_score_boost,
            100.0
        )

        final_tier = self.ensemble._get_tier(final_score)

        # SHAP explanation
        explanations = []
        if self.explainer:
            explanations = self.explainer.explain(X)

        return {
            "risk_score": round(final_score, 2),
            "risk_tier": final_tier,
            "is_fraud": final_score >= 50,
            "ml_score": ml_result["risk_score"],
            "rule_score_boost": rule_result.rule_score_boost,
            "rules_fired": rule_result.rules_fired,
            "sub_scores": ml_result["sub_scores"],
            "top_risk_factors": explanations,
        }

    # ───────────────── Feature Extraction ─────────────────

    def _extract_features(self, t: Dict[str, Any]) -> Dict[str, float]:

        import math

        features: Dict[str, float] = {}
        pca_features = t.get("pca_features") or {}

        # Basic fields
        raw_time = t.get("time", t.get("Time", 0))
        hour = int(t.get("hour") or 0)
        time_val = float(raw_time or hour)
        amount = float(t.get("amount", t.get("Amount", 0)))

        features["Time"] = time_val
        features["Amount"] = amount

        # Engineered features
        features["Amount_log"] = math.log1p(amount)

        amount_mean = float(t.get("Amount_mean", t.get("amount_mean", 0)))
        amount_std = float(t.get("Amount_std", t.get("amount_std", 1)))

        features["Amount_zscore"] = (
            (amount - amount_mean) / (amount_std + 1e-6)
        )

        balance_before = float(t.get("balance_before", 0))
        balance_after = float(t.get("balance_after", 0))
        dest_balance_before = float(t.get("dest_balance_before", 0))
        txn_type = str(t.get("txn_type", "PAYMENT")).upper()

        txn_type_map = {
            "CASH_OUT": 0,
            "PAYMENT": 1,
            "CASH_IN": 2,
            "TRANSFER": 3,
        }

        expected_balance_after = balance_before - amount

        features["amount"] = amount
        features["txn_type_encoded"] = float(txn_type_map.get(txn_type, -1))
        features["account_drained"] = float(balance_before > 0 and balance_after <= 0)
        features["balance_discrepancy"] = abs(balance_after - expected_balance_after)
        features["is_night"] = float(hour < 6 or hour >= 22)
        features["dest_was_empty"] = float(dest_balance_before <= 0)

        # PCA Features V1..V28
        for i in range(1, 29):

            key = f"V{i}"
            features[key] = float(t.get(key, pca_features.get(key, 0)))

        return features
