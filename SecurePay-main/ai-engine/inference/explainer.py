import shap
import numpy as np
from typing import List, Dict
from loguru import logger

from training.feature_engineering import FEATURE_COLUMNS


class FraudExplainer:
    """
    SHAP-based explainability for XGBoost model.
    Returns top reasons why a transaction was flagged.
    """

    def __init__(self, xgb_model, scaler):
        self.xgb_model = xgb_model
        self.scaler = scaler
        self.explainer = None

    # ───────────────── Build Explainer ─────────────────

    def build(self, X_background: np.ndarray):

        logger.info("Building SHAP explainer (this takes ~30s)...")

        # Use small background dataset for faster SHAP
        background = X_background[:500]

        X_scaled = self.scaler.transform(background)

        # Use booster instead of sklearn wrapper (fixes SHAP bug)
        booster = self.xgb_model.get_booster()

        self.explainer = shap.TreeExplainer(
            booster,
            X_scaled
        )

        logger.info("✅ SHAP explainer ready")

    # ───────────────── Explain Prediction ─────────────────

    def explain(self, X: np.ndarray) -> List[Dict]:
        """
        Returns top 5 features contributing to the fraud score.
        """

        if self.explainer is None:
            return []

        X_scaled = self.scaler.transform(X)

        # New SHAP API
        shap_values = self.explainer(X_scaled)

        values = shap_values.values[0]

        feature_impacts = []

        for i in range(len(FEATURE_COLUMNS)):

            impact = float(values[i])

            feature_impacts.append(
                {
                    "feature": FEATURE_COLUMNS[i],
                    "impact": round(impact, 4),
                    "direction": "increases_risk" if impact > 0 else "decreases_risk"
                }
            )

        # Sort by strongest impact
        feature_impacts.sort(
            key=lambda x: abs(x["impact"]),
            reverse=True
        )

        return feature_impacts[:5]