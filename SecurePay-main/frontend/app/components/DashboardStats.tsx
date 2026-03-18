import React from 'react';

interface Stats {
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

export default function DashboardStats({ stats }: { stats: Stats }) {
  const cards = [
    { label: 'Total Txns Today', value: stats.total_transactions_today },
    { label: 'Fraud Detected Today', value: stats.fraud_detected_today },
    { label: 'Fraud Rate', value: `${(stats.fraud_rate_today * 100).toFixed(2)}%` },
    { label: 'Open Alerts', value: stats.total_alerts_open },
    { label: 'Critical Alerts', value: stats.critical_alerts },
    { label: 'Avg Risk Score', value: stats.avg_risk_score },
    { label: 'Amount at Risk', value: `$${stats.total_amount_at_risk.toFixed(2)}` },
    { label: 'Model AUC', value: stats.model_auc_roc.toFixed(3) },
    { label: 'Model F1', value: stats.model_f1_score.toFixed(3) },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
      {cards.map((c) => (
        <div key={c.label} className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow border-l-4 border-blue-500">
          <p className="text-sm font-medium text-gray-500 uppercase tracking-wide">{c.label}</p>
          <p className="mt-2 text-3xl font-bold text-gray-900">{c.value}</p>
        </div>
      ))}
    </div>
  );
}
