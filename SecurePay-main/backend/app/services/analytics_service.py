from datetime import datetime, timedelta

from sqlalchemy import case, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert, Transaction
from app.schemas.analytics import (
    AnalyticsDashboard,
    DashboardStats,
    FraudTrendPoint,
    RecentAlert,
    RiskDistribution,
    RiskFactor,
)
from app.services.ai_client import ai_client


class AnalyticsService:

    async def get_dashboard(self, db: AsyncSession) -> AnalyticsDashboard:

        now = datetime.utcnow()
        today_start = datetime(now.year, now.month, now.day)
        trend_start = now - timedelta(hours=24)

        stats_row = await db.execute(
            select(
                func.count(Transaction.id),
                func.coalesce(
                    func.sum(case((Transaction.is_fraud == True, 1), else_=0)),
                    0,
                ),
                func.coalesce(func.avg(Transaction.risk_score), 0.0),
                func.coalesce(
                    func.sum(
                        case(
                            (Transaction.risk_tier.in_(["HIGH", "CRITICAL"]), Transaction.amount),
                            else_=0.0,
                        )
                    ),
                    0.0,
                ),
            ).where(Transaction.transaction_time >= today_start)
        )
        total_today, fraud_today, avg_risk_score, total_amount_at_risk = stats_row.one()

        alert_row = await db.execute(
            select(
                func.count(Alert.id),
                func.coalesce(
                    func.sum(case((Alert.severity == "CRITICAL", 1), else_=0)),
                    0,
                ),
            ).where(Alert.status.in_(["OPEN", "ACKNOWLEDGED"]))
        )
        total_alerts_open, critical_alerts = alert_row.one()

        metrics = await self._load_model_metrics()

        trend_rows = await db.execute(
            select(
                func.date_trunc("hour", Transaction.transaction_time).label("bucket"),
                func.count(Transaction.id).label("total"),
                func.coalesce(
                    func.sum(case((Transaction.is_fraud == True, 1), else_=0)),
                    0,
                ).label("fraud"),
            )
            .where(Transaction.transaction_time >= trend_start)
            .group_by("bucket")
            .order_by("bucket")
        )

        fraud_trend = [
            FraudTrendPoint(
                timestamp=bucket,
                total=total,
                fraud=fraud,
                fraud_rate=round((fraud / total) if total else 0.0, 4),
            )
            for bucket, total, fraud in trend_rows
        ]

        distribution_rows = await db.execute(
            select(Transaction.risk_tier, func.count(Transaction.id))
            .group_by(Transaction.risk_tier)
        )
        distribution_map = {tier: count for tier, count in distribution_rows}

        recent_alert_rows = await db.execute(
            select(Alert)
            .order_by(desc(Alert.created_at))
            .limit(10)
        )
        recent_alerts = [
            RecentAlert(
                alert_id=alert.alert_id,
                transaction_id=alert.transaction_id,
                user_id=alert.user_id,
                severity=alert.severity,
                risk_score=alert.risk_score,
                message=alert.message,
                created_at=alert.created_at,
            )
            for alert in recent_alert_rows.scalars().all()
        ]

        risk_factor_rows = await db.execute(
            select(Transaction.top_risk_factors)
            .where(Transaction.top_risk_factors.is_not(None))
            .order_by(desc(Transaction.transaction_time))
            .limit(200)
        )

        factor_accumulator: dict[str, dict[str, float | str]] = {}
        for row in risk_factor_rows:
            for factor in row[0] or []:
                feature = factor.get("feature")
                if not feature:
                    continue

                impact = abs(float(factor.get("impact", 0.0)))
                direction = str(factor.get("direction", "increases_risk"))

                if feature not in factor_accumulator:
                    factor_accumulator[feature] = {"impact": 0.0, "direction": direction}

                factor_accumulator[feature]["impact"] = float(
                    factor_accumulator[feature]["impact"]
                ) + impact

        top_risk_factors = [
            RiskFactor(
                feature=feature,
                impact=round(values["impact"], 4),
                direction=str(values["direction"]),
            )
            for feature, values in sorted(
                factor_accumulator.items(),
                key=lambda item: item[1]["impact"],
                reverse=True,
            )[:5]
        ]

        stats = DashboardStats(
            total_transactions_today=total_today or 0,
            fraud_detected_today=fraud_today or 0,
            fraud_rate_today=round((fraud_today / total_today) if total_today else 0.0, 4),
            total_alerts_open=total_alerts_open or 0,
            critical_alerts=critical_alerts or 0,
            avg_risk_score=round(float(avg_risk_score or 0.0), 2),
            total_amount_at_risk=round(float(total_amount_at_risk or 0.0), 2),
            model_auc_roc=float(metrics.get("auc_roc", 0.0)),
            model_f1_score=float(metrics.get("f1_score", 0.0)),
        )

        return AnalyticsDashboard(
            stats=stats,
            fraud_trend=fraud_trend,
            risk_distribution=RiskDistribution(
                LOW=int(distribution_map.get("LOW", 0)),
                MEDIUM=int(distribution_map.get("MEDIUM", 0)),
                HIGH=int(distribution_map.get("HIGH", 0)),
                CRITICAL=int(distribution_map.get("CRITICAL", 0)),
            ),
            top_risk_factors=top_risk_factors,
            recent_alerts=recent_alerts,
        )

    async def _load_model_metrics(self) -> dict:

        try:
            return await ai_client.get_metrics()
        except Exception:
            return {
                "auc_roc": 0.0,
                "f1_score": 0.0,
            }


analytics_service = AnalyticsService()
