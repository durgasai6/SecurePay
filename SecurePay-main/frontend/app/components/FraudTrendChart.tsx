import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface Point {
  timestamp: string;
  total: number;
  fraud: number;
  fraud_rate: number;
}

export default function FraudTrendChart({ data }: { data: Point[] }) {
  // convert timestamp to local time label
  const formatted = data.map((d) => ({
    ...d,
    timeLabel: new Date(d.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  }));

  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">📈 Fraud Trend (Last 24h)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis dataKey="timeLabel" stroke="#6b7280" />
          <YAxis stroke="#6b7280" />
          <Tooltip 
            contentStyle={{ backgroundColor: '#f3f4f6', border: '1px solid #d1d5db' }}
            formatter={(value: any) => typeof value === 'number' ? value.toFixed(2) : value}
          />
          <Line 
            type="monotone" 
            dataKey="fraud_rate" 
            stroke="#dc2626" 
            strokeWidth={2}
            name="Fraud Rate" 
            dot={{ fill: '#dc2626', r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
