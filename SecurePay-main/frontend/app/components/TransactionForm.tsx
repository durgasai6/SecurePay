"use client";

import { useState } from 'react';
import { createTransaction, type TransactionCreatePayload } from '../lib/api';

export default function TransactionForm({ onSuccess }: { onSuccess?: () => void }) {
  const [form, setForm] = useState<TransactionCreatePayload>({
    transaction_id: '',
    user_id: '',
    amount: 0,
    txn_type: 'PAYMENT',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: name === 'amount' ? parseFloat(value) : value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await createTransaction(form);
      setForm({ transaction_id: '', user_id: '', amount: 0, txn_type: 'PAYMENT' });
      onSuccess && onSuccess();
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || 'Request failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">💳 New Transaction</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Transaction ID *</label>
          <input
            name="transaction_id"
            value={form.transaction_id}
            onChange={handleChange}
            required
            placeholder="TXN-001"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">User ID *</label>
          <input
            name="user_id"
            value={form.user_id}
            onChange={handleChange}
            required
            placeholder="USER-001"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Amount ($) *</label>
          <input
            name="amount"
            type="number"
            step="0.01"
            value={form.amount}
            onChange={handleChange}
            required
            placeholder="1000.00"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
          <select
            name="txn_type"
            value={form.txn_type}
            onChange={handleChange}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition bg-white"
          >
            <option>PAYMENT</option>
            <option>CASH_OUT</option>
            <option>CASH_IN</option>
            <option>TRANSFER</option>
          </select>
        </div>
      </div>
      {error && <p className="text-red-600 text-sm mt-4 p-2 bg-red-50 rounded">{error}</p>}
      <button
        type="submit"
        disabled={loading}
        className="mt-6 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? 'Submitting...' : 'Submit Transaction'}
      </button>
    </form>
  );
}
