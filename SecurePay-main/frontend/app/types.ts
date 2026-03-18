export interface TransactionResponse {
  transaction_id: string;
  user_id: string;
  amount: number;
  txn_type: string;
  merchant?: string;
  location?: string;
  device_id?: string;
  balance_before?: number;
  balance_after?: number;
  dest_id?: string;
  dest_balance_before?: number;
  dest_balance_after?: number;
  risk_score: number;
  risk_tier: string;
  is_fraud: boolean;
  ml_score: number;
  rule_score_boost: number;
  rules_fired: any[];
  sub_scores: Record<string, number>;
  top_risk_factors: any[];
  hour?: number;
  transaction_time: string;
}

// Analytics types
export interface DashboardStats {
  total_transactions_today: number;
  fraud_detected_today: number;
  fraud_rate_today: number;
  total_alerts_open: number;
  critical_alerts: number;
  avg_risk_score: number;
  total_amount_at_risk: number;
  model_auc_roc: number;
  model_f1_score: number;
}

export interface FraudTrendPoint {
  timestamp: string;
  total: number;
  fraud: number;
  fraud_rate: number;
}

export interface RiskDistribution {
  LOW: number;
  MEDIUM: number;
  HIGH: number;
  CRITICAL: number;
}

export interface RiskFactor {
  feature: string;
  impact: number;
  direction: string;
}

export interface RecentAlert {
  alert_id: string;
  transaction_id: string;
  user_id: string;
  severity: string;
  risk_score: number;
  message: string;
  created_at: string;
}
