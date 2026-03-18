import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_RAW = os.path.join(BASE_DIR, "data", "raw", "transactions.csv")
    DATA_PROCESSED = os.path.join(BASE_DIR, "data", "processed")
    ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

    # Model
    RANDOM_STATE = 42
    TEST_SIZE = 0.2
    FRAUD_THRESHOLD = 0.5

    # Risk Tiers
    RISK_LOW = 30
    RISK_MEDIUM = 60
    RISK_HIGH = 85

    # FastAPI
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8001))

    # MLflow
    MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    EXPERIMENT_NAME = "fraud_detection_v1"

    # Redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

config = Config()