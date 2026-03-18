import joblib
import numpy as np

from training.feature_engineering import FEATURE_COLUMNS
from models.ensemble import FraudEnsemble

ARTIFACT_DIR = "artifacts"

# load model
ensemble = FraudEnsemble()
ensemble.load(ARTIFACT_DIR)

# load explainer
explainer = joblib.load(f"{ARTIFACT_DIR}/explainer.pkl")

# example transaction (random test sample)
sample = np.random.rand(1, len(FEATURE_COLUMNS))

# explanation
result = explainer.explain(sample)

print("Top risk factors:")
for r in result:
    print(r)