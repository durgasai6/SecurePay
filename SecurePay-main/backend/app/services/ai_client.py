import httpx
from loguru import logger
from app.core.config import settings


class AIClient:

    def __init__(self):

        self.base_url = settings.AI_ENGINE_URL

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(30.0),
        )

    async def predict(self, payload: dict) -> dict:

        try:

            logger.info(f"Sending transaction to AI engine")

            response = await self.client.post(
                "/predict",
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            # Validate expected fields
            required = [
                "risk_score",
                "risk_tier",
                "is_fraud",
                "ml_score",
                "rule_score_boost",
                "rules_fired",
                "sub_scores",
                "top_risk_factors",
            ]

            for key in required:
                if key not in result:
                    raise ValueError(f"AI response missing field: {key}")

            return result

        except httpx.HTTPError as e:
            logger.error(f"AI Engine HTTP error: {e}")
            raise

        except Exception as e:
            logger.error(f"AI Engine error: {e}")
            raise

    async def get_metrics(self) -> dict:

        try:
            response = await self.client.get("/metrics")
            response.raise_for_status()

            result = response.json()
            if not isinstance(result, dict):
                raise ValueError("AI metrics response is not an object")

            return result

        except httpx.HTTPError as e:
            logger.error(f"AI Engine metrics HTTP error: {e}")
            raise

        except Exception as e:
            logger.error(f"AI Engine metrics error: {e}")
            raise


ai_client = AIClient()
