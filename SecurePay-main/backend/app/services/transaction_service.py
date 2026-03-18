import uuid
from datetime import datetime
from time import perf_counter

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert, ModelPrediction, Transaction, User
from app.services.ai_client import ai_client


class TransactionService:

    async def process_transaction(self, db: AsyncSession, data):

        existing = await db.execute(
            select(Transaction).where(Transaction.transaction_id == data.transaction_id)
        )
        existing_txn = existing.scalar_one_or_none()
        if existing_txn:
            return existing_txn

        user_result = await db.execute(
            select(User).where(User.user_id == data.user_id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            user = User(
                user_id=data.user_id,
                email=None,
                full_name=None,
            )
            db.add(user)
            await db.flush()

        ai_payload = {
            "transaction_id": data.transaction_id,
            "user_id": data.user_id,
            "amount": data.amount,
            "txn_type": data.txn_type,
            "balance_before": data.balance_before,
            "balance_after": data.balance_after,
            "dest_balance_before": data.dest_balance_before,
            "dest_balance_after": data.dest_balance_after,
            "hour": data.hour,
            "pca_features": data.pca_features or {},
        }

        try:
            started = perf_counter()
            prediction = await ai_client.predict(ai_payload)
            inference_time_ms = round((perf_counter() - started) * 1000, 2)
        except Exception as e:
            logger.error(f"AI Engine failed: {e}")
            raise RuntimeError("AI fraud engine unavailable")

        txn = Transaction(
            transaction_id=data.transaction_id,
            user_id=data.user_id,
            amount=data.amount,
            txn_type=data.txn_type,
            merchant=data.merchant,
            location=data.location,
            device_id=data.device_id,
            pca_features=data.pca_features,
            balance_before=data.balance_before,
            balance_after=data.balance_after,
            dest_id=data.dest_id,
            dest_balance_before=data.dest_balance_before,
            dest_balance_after=data.dest_balance_after,
            risk_score=prediction["risk_score"],
            risk_tier=prediction["risk_tier"],
            is_fraud=prediction["is_fraud"],
            ml_score=prediction["ml_score"],
            rule_score_boost=prediction["rule_score_boost"],
            rules_fired=prediction["rules_fired"],
            sub_scores=prediction["sub_scores"],
            top_risk_factors=prediction["top_risk_factors"],
            hour=data.hour,
            transaction_time=datetime.utcnow(),
        )
        db.add(txn)

        db.add(
            ModelPrediction(
                transaction_id=data.transaction_id,
                user_id=data.user_id,
                final_risk_score=prediction["risk_score"],
                ml_score=prediction["ml_score"],
                xgboost_score=prediction["sub_scores"].get("xgboost", 0.0),
                isolation_forest_score=prediction["sub_scores"].get("isolation_forest", 0.0),
                autoencoder_score=prediction["sub_scores"].get("autoencoder", 0.0),
                rule_boost=prediction["rule_score_boost"],
                risk_tier=prediction["risk_tier"],
                is_fraud_predicted=prediction["is_fraud"],
                rules_fired=prediction["rules_fired"],
                shap_explanations=prediction["top_risk_factors"],
                feature_values=ai_payload,
                inference_time_ms=inference_time_ms,
            )
        )

        if prediction["risk_tier"] in ["HIGH", "CRITICAL"]:
            db.add(
                Alert(
                    alert_id=str(uuid.uuid4()),
                    transaction_id=data.transaction_id,
                    user_id=data.user_id,
                    alert_type="ML_FRAUD_DETECTED",
                    severity=prediction["risk_tier"],
                    risk_score=prediction["risk_score"],
                    message=f"Suspicious {data.txn_type} of ${data.amount} detected",
                    rules_fired=prediction["rules_fired"],
                    top_risk_factors=prediction["top_risk_factors"],
                )
            )

        self._update_user_profile(user, data, prediction)

        await db.flush()

        logger.info(
            f"Transaction processed | "
            f"txn={data.transaction_id} "
            f"risk={prediction['risk_score']} "
            f"tier={prediction['risk_tier']}"
        )

        return txn

    def _update_user_profile(self, user, data, prediction: dict) -> None:

        previous_total = user.total_transactions or 0
        previous_avg = user.avg_transaction_amount or 0.0
        previous_risk_avg = user.risk_score_avg or 0.0
        new_total = previous_total + 1

        user.total_transactions = new_total
        user.avg_transaction_amount = (
            ((previous_avg * previous_total) + data.amount) / new_total
        )
        user.max_transaction_amount = max(user.max_transaction_amount or 0.0, data.amount)
        user.risk_score_avg = (
            ((previous_risk_avg * previous_total) + prediction["risk_score"]) / new_total
        )
        user.fraud_count = (user.fraud_count or 0) + (1 if prediction["is_fraud"] else 0)
        user.last_transaction_amount = data.amount
        user.last_transaction_time = datetime.utcnow()
        user.last_location = data.location
        user.last_device = data.device_id

        known_locations = list(user.known_locations or [])
        if data.location and data.location not in known_locations:
            known_locations.append(data.location)
        user.known_locations = known_locations

        known_devices = list(user.known_devices or [])
        if data.device_id and data.device_id not in known_devices:
            known_devices.append(data.device_id)
        user.known_devices = known_devices


transaction_service = TransactionService()
