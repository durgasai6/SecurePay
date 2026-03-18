// Application configuration
export const APP_CONFIG = {
  API_BASE_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  APP_NAME: 'SecurePay',
  APP_DESCRIPTION: 'AI-Powered Financial Fraud Detection System',
  
  // API Timeouts
  API_TIMEOUT: 30000, // 30 seconds
  
  // Polling intervals
  ALERTS_POLL_INTERVAL: 5000, // 5 seconds
  DASHBOARD_POLL_INTERVAL: 10000, // 10 seconds
  
  // Risk tier thresholds
  RISK_THRESHOLDS: {
    LOW: { min: 0, max: 30, label: 'Low Risk', color: 'green' },
    MEDIUM: { min: 30, max: 60, label: 'Medium Risk', color: 'yellow' },
    HIGH: { min: 60, max: 85, label: 'High Risk', color: 'orange' },
    CRITICAL: { min: 85, max: 100, label: 'Critical Risk', color: 'red' },
  },
};

// Environment detection
export const ENV = {
  isDevelopment: process.env.NODE_ENV === 'development',
  isProduction: process.env.NODE_ENV === 'production',
};
