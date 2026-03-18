"use client";

import { useState } from 'react';
import { AlertStatusUpdate, updateAlertStatus, type AlertRecord } from '../lib/api';

interface Props {
  alerts: AlertRecord[];
  onChange?: () => void;
}

export default function AlertTable({ alerts, onChange }: Props) {
  const [pendingId, setPendingId] = useState<string | null>(null);

  const changeStatus = async (id: string, status: string) => {
    setPendingId(id);
    const payload: AlertStatusUpdate = {
      status: status as any,
      actor: 'frontend',
    };
    await updateAlertStatus(id, payload);
    setPendingId(null);
    onChange && onChange();
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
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
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-100 border-b border-gray-200">
            <tr>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Alert Message</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Severity</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Risk Score</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Status</th>
              <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {alerts.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-6 py-4 text-center text-gray-500">
                  No alerts found
                </td>
              </tr>
            ) : (
              alerts.map((a) => (
                <tr key={a.alert_id} className="hover:bg-gray-50 transition">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">
                    {a.message}
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-block px-3 py-1 text-xs font-semibold rounded-full ${getSeverityColor(a.severity)}`}>
                      {a.severity}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{a.risk_score.toFixed(2)}</td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-block px-2 py-1 text-xs font-semibold rounded ${
                      a.status === 'OPEN'
                        ? 'bg-blue-100 text-blue-800'
                        : a.status === 'ACKNOWLEDGED'
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-green-100 text-green-800'
                    }`}>
                      {a.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right text-sm">
                    {a.status === 'OPEN' && (
                      <button
                        disabled={pendingId === a.alert_id}
                        onClick={() => changeStatus(a.alert_id, 'ACKNOWLEDGED')}
                        className="text-green-600 hover:text-green-900 font-medium disabled:opacity-50"
                      >
                        {pendingId === a.alert_id ? 'Loading...' : 'Acknowledge'}
                      </button>
                    )}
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
