interface Factor {
  feature: string;
  impact: number;
  direction: string;
}

export default function RiskFactorsList({ factors }: { factors: Factor[] }) {
  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">⚠️ Top Risk Factors</h3>
      <div className="space-y-3">
        {factors.length === 0 ? (
          <p className="text-gray-500">No risk factors identified</p>
        ) : (
          factors.map((f, idx) => (
            <div key={f.feature} className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <div>
                <p className="font-medium text-gray-900">#{idx + 1} {f.feature}</p>
                <p className="text-sm text-gray-600">{f.direction}</p>
              </div>
              <div className="text-right">
                <p className="font-bold text-lg text-red-600">{f.impact.toFixed(2)}</p>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
