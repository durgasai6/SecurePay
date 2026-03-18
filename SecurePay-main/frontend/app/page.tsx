export default function Home() {
  return (
    <div className="flex items-center justify-center min-h-[70vh]">
      <div className="text-center">
        <h1 className="text-5xl font-bold text-gray-900 mb-4">Welcome to SecurePay</h1>
        <p className="text-xl text-gray-600 mb-8">Real-time AI-powered Fraud Detection</p>
        <div className="flex gap-4 justify-center">
          <a
            href="/dashboard"
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-8 rounded-lg transition"
          >
            View Dashboard
          </a>
          <a
            href="/transactions"
            className="bg-gray-600 hover:bg-gray-700 text-white font-semibold py-3 px-8 rounded-lg transition"
          >
            Transactions
          </a>
        </div>
      </div>
    </div>
  );
}