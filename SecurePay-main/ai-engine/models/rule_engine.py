from dataclasses import dataclass
from typing import List


@dataclass
class RuleResult:
    triggered: bool
    rules_fired: List[str]
    rule_score_boost: float  # Additional score boost if rules fire


class RuleEngine:
    """
    Hard-coded business rules layered ON TOP of ML scores.
    These catch obvious fraud patterns that ML might miss early on.
    """

    RULES = [
        {
            "name": "LARGE_CASH_OUT",
            "description": "Cash out > $200,000",
            "boost": 20.0,
        },
        {
            "name": "ACCOUNT_DRAINED",
            "description": "Balance went from non-zero to zero",
            "boost": 25.0,
        },
        {
            "name": "BALANCE_DISCREPANCY",
            "description": "Balance after doesn't match expected",
            "boost": 30.0,
        },
        {
            "name": "NIGHT_LARGE_TRANSFER",
            "description": "Large transfer during off-hours",
            "boost": 15.0,
        },
        {
            "name": "NEW_DEST_LARGE_AMOUNT",
            "description": "Destination account was empty, large amount sent",
            "boost": 20.0,
        },
    ]

    def evaluate(self, features: dict) -> RuleResult:
        rules_fired = []
        total_boost = 0.0

        amount = features.get("amount", 0)
        account_drained = features.get("account_drained", 0)
        balance_discrepancy = features.get("balance_discrepancy", 0)
        is_night = features.get("is_night", 0)
        txn_type_encoded = features.get("txn_type_encoded", -1)
        dest_was_empty = features.get("dest_was_empty", 0)

        # Rule 1
        if txn_type_encoded == 0 and amount > 200_000:
            rules_fired.append("LARGE_CASH_OUT")
            total_boost += 20.0

        # Rule 2
        if account_drained == 1:
            rules_fired.append("ACCOUNT_DRAINED")
            total_boost += 25.0

        # Rule 3
        if balance_discrepancy > 100:
            rules_fired.append("BALANCE_DISCREPANCY")
            total_boost += 30.0

        # Rule 4
        if is_night == 1 and txn_type_encoded == 3 and amount > 50_000:
            rules_fired.append("NIGHT_LARGE_TRANSFER")
            total_boost += 15.0

        # Rule 5
        if dest_was_empty == 1 and amount > 100_000:
            rules_fired.append("NEW_DEST_LARGE_AMOUNT")
            total_boost += 20.0

        return RuleResult(
            triggered=len(rules_fired) > 0,
            rules_fired=rules_fired,
            rule_score_boost=min(total_boost, 40.0),  # Cap boost at 40
        )