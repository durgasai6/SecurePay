"use client";

import { useEffect } from 'react';
import useSWR from 'swr';
import { getAlerts } from '../lib/api';
import AlertTable from '../components/AlertTable';
import type { AlertRecord } from '../lib/api';

export default function AlertsPage() {
  const { data, error, mutate } = useSWR('/alerts', () => getAlerts().then((r) => r.data), {
    refreshInterval: 5000, // poll every 5 seconds for real-time alerts
  });

  useEffect(() => {
    if (!data) return;
    // simple browser notification for high/critical
    const highAlerts = (data as AlertRecord[]).filter(
      (a) => a.severity === 'HIGH' || a.severity === 'CRITICAL',
    );
    if (highAlerts.length) {
      console.log('high severity alerts', highAlerts);
      // browser alert; in a real app you'd use a toast component
      window.alert(`New high-severity alert: ${highAlerts[0].message}`);
    }
  }, [data]);

  if (error) return <div className="text-red-600 bg-red-50 p-4 rounded">Failed to load alerts</div>;
  if (!data) return <div className="text-center py-8 text-gray-500">Loading alerts...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">🚨 Active Alerts</h2>
        <p className="text-sm text-gray-600">Auto-refreshing every 5 seconds</p>
      </div>
      <AlertTable alerts={data as AlertRecord[]} onChange={() => mutate()} />
    </div>
  );
}
