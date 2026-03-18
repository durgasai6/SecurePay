import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({ baseURL: API_BASE });

export interface TransactionCreatePayload {
  transaction_id: string;
  user_id: string;
  amount: number;
  txn_type?: string;
  merchant?: string;
  location?: string;
  device_id?: string;
  balance_before?: number;
  balance_after?: number;
  dest_id?: string;
  dest_balance_before?: number;
  dest_balance_after?: number;
  hour?: number;
  pca_features?: Record<string, number>;
}

export function getTransactions(page = 1, pageSize = 20) {
  return api.get('/transactions', { params: { page, page_size: pageSize } });
}

export function getTransaction(id: string) {
  return api.get(`/transactions/${id}`);
}

export function createTransaction(data: TransactionCreatePayload) {
  return api.post('/transactions', data);
}

export function getAlerts() {
  return api.get('/alerts');
}

export interface AlertStatusUpdate {
  status: 'ACKNOWLEDGED' | 'RESOLVED' | 'DISMISSED';
  actor: string;
  resolution_notes?: string;
}

export interface AlertRecord {
  alert_id: string;
  transaction_id: string;
  user_id: string;
  severity: string;
  risk_score: number;
  message: string;
  status: string;
  created_at: string;
}

export function updateAlertStatus(id: string, payload: AlertStatusUpdate) {
  return api.patch(`/alerts/${id}`, payload);
}

export function getDashboard() {
  return api.get('/analytics/dashboard');
}
