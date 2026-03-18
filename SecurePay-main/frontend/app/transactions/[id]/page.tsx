"use client";

import useSWR from 'swr';
import { getTransaction } from '../../lib/api';

interface Props {
  params: { id: string };
}

export default function TransactionDetail({ params }: Props) {
  const { id } = params;
  const { data, error } = useSWR(`/transactions/${id}`, () => getTransaction(id).then((r) => r.data));

  if (error) return <div className="text-red-600 bg-red-50 p-4 rounded">Failed to load transaction</div>;
  if (!data) return <div className="text-center py-8 text-gray-500">Loading transaction details...</div>;

  const getRiskColor = (tier: string) => {
    switch (tier) {
      case 'CRITICAL':
        return 'bg-red-100 text-red-800';
      case 'HIGH':
        return 'bg-orange-100 text-orange-800';
      case 'MEDIUM':
        return 'bg-yellow-100 text-yellow-800';
      case 'LOW':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow max-w-3xl">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-3xl font-bold text-gray-900">Transaction Details</h2>
        <span className={`px-4 py-2 text-lg font-semibold rounded-lg ${getRiskColor(data.risk_tier)}`}>
          {data.risk_tier}
        </span>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Transaction ID</p>
          <p className="mt-1 text-lg font-mono text-gray-900">{data.transaction_id}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">User ID</p>
          <p className="mt-1 text-lg font-mono text-gray-900">{data.user_id}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Amount</p>
          <p className="mt-1 text-2xl font-bold text-gray-900">${data.amount.toFixed(2)}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Transaction Type</p>
          <p className="mt-1 text-lg text-gray-900">{data.txn_type}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Risk Score</p>
          <p className="mt-1 text-2xl font-bold text-red-600">{data.risk_score}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Fraud Status</p>
          <p className="mt-1 text-lg font-semibold">
            {data.is_fraud ? (
              <span className="text-red-600">🚨 Fraudulent</span>
            ) : (
              <span className="text-green-600">✓ Clean</span>
            )}
          </p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Timestamp</p>
          <p className="mt-1 text-sm text-gray-900">{new Date(data.transaction_time).toLocaleString()}</p>
        </div>
        <div className="bg-gray-50 p-4 rounded">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">ML Score</p>
          <p className="mt-1 text-lg font-bold text-gray-900">{data.ml_score}</p>
        </div>
      </div>

      <div className="mt-6 pt-6 border-t">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Additional Details</h3>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p className="text-gray-600">Balance Before</p>
            <p className="font-medium text-gray-900">${data.balance_before?.toFixed(2)}</p>
          </div>
          <div>
            <p className="text-gray-600">Balance After</p>
            <p className="font-medium text-gray-900">${data.balance_after?.toFixed(2)}</p>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <a
          href="/transactions"
          className="inline-block px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition"
        >
          ← Back to Transactions
        </a>
      </div>
    </div>
  );
}
