"use client";

import useSWR from 'swr';
import { getDashboard } from '../lib/api';
import DashboardStats from '../components/DashboardStats';
import FraudTrendChart from '../components/FraudTrendChart';
import RiskDistributionChart from '../components/RiskDistributionChart';
import RiskFactorsList from '../components/RiskFactorsList';
import AlertTable from '../components/AlertTable';
import type { AlertRecord } from '../lib/api';

export default function DashboardPage() {
  const { data, error, isLoading } = useSWR('/analytics/dashboard', () => getDashboard().then((r) => r.data), {
    revalidateOnFocus: false,
    dedupingInterval: 10000,
  });

  if (error) {
    return (
      <div className="text-red-600 bg-red-50 p-6 rounded-lg">
        <h3 className="font-semibold mb-2">Failed to load dashboard</h3>
        <p className="text-sm">{error.message || 'Check if the backend service is running on port 8000'}</p>
      </div>
    );
  }

  if (isLoading || !data) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  const {
    stats,
    fraud_trend,
    risk_distribution,
    top_risk_factors,
    recent_alerts,
  } = data;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">📊 Fraud Detection Dashboard</h1>
        <p className="text-gray-600">Real-time monitoring of financial transactions</p>
      </div>

      <DashboardStats stats={stats} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <FraudTrendChart data={fraud_trend} />
        <RiskDistributionChart distribution={risk_distribution} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <RiskFactorsList factors={top_risk_factors} />
        
        <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">📈 System Health</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <span className="text-sm font-medium text-gray-700">Model AUC-ROC</span>
              <span className="text-lg font-bold text-blue-600">{stats.model_auc_roc.toFixed(3)}</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <span className="text-sm font-medium text-gray-700">Model F1 Score</span>
              <span className="text-lg font-bold text-green-600">{stats.model_f1_score.toFixed(3)}</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <span className="text-sm font-medium text-gray-700">API Status</span>
              <span className="text-sm font-semibold text-green-600">✓ Connected</span>
            </div>
          </div>
        </div>
      </div>

      <div>
        <h3 className="text-xl font-semibold text-gray-900 mb-4">🚨 Recent Alerts</h3>
        <AlertTable alerts={recent_alerts as AlertRecord[]} />
      </div>
    </div>
  );
}
