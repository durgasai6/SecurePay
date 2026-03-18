"use client";

import { useEffect, useState } from 'react';
import axios from 'axios';
import { APP_CONFIG } from '../config';

export function useAPIStatusCheck() {
  const [status, setStatus] = useState<'connected' | 'error' | 'checking'>('checking');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const checkConnection = async () => {
      try {
        setStatus('checking');
        const response = await axios.get(`${APP_CONFIG.API_BASE_URL}/health`, {
          timeout: 5000,
        });
        if (response.status === 200) {
          setStatus('connected');
          setError(null);
        }
      } catch (err: any) {
        setStatus('error');
        setError(
          err.message ||
          `Unable to connect to API at ${APP_CONFIG.API_BASE_URL}`
        );
      }
    };

    checkConnection();
    const interval = setInterval(checkConnection, 30000); // Check every 30s
    return () => clearInterval(interval);
  }, []);

  return { status, error };
}

export function APIStatusIndicator() {
  const { status, error } = useAPIStatusCheck();

  if (status === 'checking') {
    return (
      <div className="text-xs text-gray-600 flex items-center gap-2">
        <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse" />
        Checking...
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="text-xs text-red-600 flex items-center gap-2">
        <div className="w-2 h-2 bg-red-500 rounded-full" />
        Offline
      </div>
    );
  }

  return (
    <div className="text-xs text-green-600 flex items-center gap-2">
      <div className="w-2 h-2 bg-green-500 rounded-full" />
      Connected
    </div>
  );
}
