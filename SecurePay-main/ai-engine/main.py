import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import AliasChoices, BaseModel, ConfigDict, Field
from typing import Optional
from loguru import logger


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from inference.predictor import FraudPredictor

app = FastAPI(
    title="BlockSmiths AI Fraud Detection Engine",
    description="Real-time ML-powered fraud scoring API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ───────────── Input Schema ─────────────

class TransactionInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    transaction_id: str
    user_id: Optional[str] = None

    time: float = Field(default=0.0, validation_alias=AliasChoices("time", "Time"))
    amount: float = Field(..., gt=0, validation_alias=AliasChoices("amount", "Amount"))

    txn_type: Optional[str] = "PAYMENT"
    balance_before: float = 0.0
    balance_after: float = 0.0
    dest_balance_before: float = 0.0
    dest_balance_after: float = 0.0
    hour: Optional[int] = Field(default=None, ge=0, le=23)
    pca_features: Optional[dict[str, float]] = None

    V1: float = 0.0
    V2: float = 0.0
    V3: float = 0.0
    V4: float = 0.0
    V5: float = 0.0
    V6: float = 0.0
    V7: float = 0.0
    V8: float = 0.0
    V9: float = 0.0
    V10: float = 0.0
    V11: float = 0.0
    V12: float = 0.0
    V13: float = 0.0
    V14: float = 0.0
    V15: float = 0.0
    V16: float = 0.0
    V17: float = 0.0
    V18: float = 0.0
    V19: float = 0.0
    V20: float = 0.0
    V21: float = 0.0
    V22: float = 0.0
    V23: float = 0.0
    V24: float = 0.0
    V25: float = 0.0
    V26: float = 0.0
    V27: float = 0.0
    V28: float = 0.0


# ───────────── Output Schema ─────────────

class PredictionResponse(BaseModel):

    transaction_id: str
    risk_score: float
    risk_tier: str
    is_fraud: bool
    ml_score: float
    rule_score_boost: float
    rules_fired: list
    sub_scores: dict
    top_risk_factors: list


# ───────────── Startup ─────────────

predictor = None


@app.on_event("startup")
async def startup():

    global predictor

    logger.info("Loading fraud detection models...")

    predictor = FraudPredictor.get_instance()

    logger.info("✅ AI Engine ready")


# ───────────── Health Check ─────────────

@app.get("/health")
def health():

    return {
        "status": "ok",
        "model_loaded": predictor._loaded if predictor else False
    }


# ───────────── Prediction Endpoint ─────────────

@app.post("/predict", response_model=PredictionResponse)
def predict(transaction: TransactionInput):

    if not predictor or not predictor._loaded:
        raise HTTPException(status_code=503, detail="Model not loaded yet")

    result = predictor.predict(transaction.model_dump())

    return PredictionResponse(
        transaction_id=transaction.transaction_id,
        **result
    )


# ───────────── Metrics Endpoint ─────────────

@app.get("/metrics")
def get_metrics():

    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")

    return predictor.metrics


# ───────────── Feature List Endpoint ─────────────

@app.get("/features")
def get_features():

    from training.feature_engineering import FEATURE_COLUMNS

    return {
        "features": FEATURE_COLUMNS,
        "count": len(FEATURE_COLUMNS)
    }


# ───────────── Run Server ─────────────

if __name__ == "__main__":

    import uvicorn
    from config import config

    uvicorn.run(
        "main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=False
    )
