import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';

interface Props {
  distribution: {
    LOW: number;
    MEDIUM: number;
    HIGH: number;
    CRITICAL: number;
  };
}

export default function RiskDistributionChart({ distribution }: Props) {
  const data = [
    { name: 'LOW', value: distribution.LOW, color: '#10b981' },
    { name: 'MEDIUM', value: distribution.MEDIUM, color: '#3b82f6' },
    { name: 'HIGH', value: distribution.HIGH, color: '#fbbf24' },
    { name: 'CRITICAL', value: distribution.CRITICAL, color: '#ef4444' },
  ];

  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">🎯 Risk Tier Distribution</h3>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            dataKey="value"
            data={data}
            cx="50%"
            cy="50%"
            outerRadius={80}
            label
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip formatter={(value) => `${value} transactions`} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
