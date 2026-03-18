import Link from 'next/link';
import type { TransactionResponse } from '../types';

interface Props {
  transactions: TransactionResponse[];
}

export default function TransactionTable({ transactions }: Props) {
  const getRiskColor = (tier: string) => {
    switch (tier) {
      case 'CRITICAL':
        return 'bg-red-100 text-red-800';
      case 'HIGH':
        return 'bg-yellow-100 text-yellow-800';
      case 'MEDIUM':
        return 'bg-blue-100 text-blue-800';
      case 'LOW':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-100 border-b border-gray-200">
            <tr>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Transaction ID</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">User</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Amount</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Risk Score</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Tier</th>
              <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {transactions.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-6 py-4 text-center text-gray-500">
                  No transactions found
                </td>
              </tr>
            ) : (
              transactions.map((txn) => (
                <tr key={txn.transaction_id} className="hover:bg-gray-50 transition">
                  <td className="px-6 py-4 text-sm font-medium text-blue-600 hover:underline">
                    <Link href={`/transactions/${txn.transaction_id}`}>
                      {txn.transaction_id.substring(0, 12)}...
                    </Link>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-900">{txn.user_id}</td>
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">
                    ${txn.amount.toFixed(2)}
                  </td>
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{txn.risk_score}</td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-block px-3 py-1 text-xs font-semibold rounded-full ${getRiskColor(txn.risk_tier)}`}>
                      {txn.risk_tier}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right text-sm">
                    <Link
                      href={`/transactions/${txn.transaction_id}`}
                      className="text-blue-600 hover:text-blue-900 font-medium"
                    >
                      View
                    </Link>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
