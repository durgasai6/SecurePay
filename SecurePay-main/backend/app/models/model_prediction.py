import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Float, Integer, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.session import Base


class ModelPrediction(Base):
    """Full audit log of every ML prediction made."""
    __tablename__ = "model_predictions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transaction_id = Column(String(100), nullable=False, index=True)
    user_id = Column(String(100), nullable=False, index=True)

    # Scores
    final_risk_score = Column(Float, nullable=False)
    ml_score = Column(Float, nullable=False)
    xgboost_score = Column(Float, nullable=False)
    isolation_forest_score = Column(Float, nullable=False)
    autoencoder_score = Column(Float, nullable=False)
    rule_boost = Column(Float, default=0.0)

    # Decision
    risk_tier = Column(String(20), nullable=False)
    is_fraud_predicted = Column(Boolean, nullable=False)

    # Explainability
    rules_fired = Column(JSON, default=list)
    shap_explanations = Column(JSON, default=list)

    # Features used
    feature_values = Column(JSON, default=dict)

    # Timing
    inference_time_ms = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)