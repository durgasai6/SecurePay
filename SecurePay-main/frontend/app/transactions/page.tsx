"use client";

import { useState } from 'react';
import useSWR from 'swr';
import { getTransactions } from '../lib/api';
import TransactionTable from '../components/TransactionTable';
import TransactionForm from '../components/TransactionForm';
import type { TransactionResponse } from '../types';

export default function TransactionsPage() {
  const [page, setPage] = useState(1);
  const { data, error, mutate } = useSWR(
    ['/transactions', page],
    () => getTransactions(page, 20).then((r) => r.data),
  );

  const transactions: TransactionResponse[] = data?.transactions || [];

  return (
    <div className="space-y-6">
      <TransactionForm onSuccess={() => mutate()} />
      <section>
        <h2 className="text-2xl font-bold text-gray-900 mb-6">📊 Transactions History</h2>
        {error && <p className="text-red-600 bg-red-50 p-4 rounded">Unable to load transactions</p>}
        {!data && <p className="text-center py-8 text-gray-500">Loading transactions...</p>}
        {data && <TransactionTable transactions={transactions} />}
        {data && (
          <div className="flex flex-col sm:flex-row justify-between items-center gap-4 mt-4 p-4 bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow">
            <button
              disabled={page === 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              className="px-4 py-2 bg-gray-300 hover:bg-gray-400 text-gray-800 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              ← Previous
            </button>
            <span className="text-sm font-medium text-gray-700">
              Page <span className="font-bold">{data.page}</span> of <span className="font-bold">{Math.ceil(data.total / data.page_size)}</span> | Total: <span className="font-bold">{data.total}</span> transactions
            </span>
            <button
              disabled={page === Math.ceil(data.total / data.page_size)}
              onClick={() => setPage((p) => p + 1)}
              className="px-4 py-2 bg-gray-300 hover:bg-gray-400 text-gray-800 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Next →
            </button>
          </div>
        )}
      </section>
    </div>
  );
}
