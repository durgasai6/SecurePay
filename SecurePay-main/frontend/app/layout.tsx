import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SecurePay - AI Fraud Detection",
  description: "Real-time financial fraud detection powered by machine learning",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased bg-gray-50 text-gray-900">
        <header>
          <nav className="bg-gradient-to-r from-blue-600 to-blue-800 text-white px-6 py-4 shadow-lg flex justify-between items-center">
            <a href="/" className="text-2xl font-bold tracking-wider">
              🔒 SecurePay
            </a>
            <div className="flex gap-6">
              <a href="/dashboard" className="hover:text-blue-100 transition">
                Dashboard
              </a>
              <a href="/transactions" className="hover:text-blue-100 transition">
                Transactions
              </a>
              <a href="/alerts" className="hover:text-blue-100 transition">
                Alerts
              </a>
            </div>
          </nav>
        </header>
        <main className="min-h-screen bg-gray-50">
          <div className="max-w-7xl mx-auto p-6">
            {children}
          </div>
        </main>
      </body>
    </html>
  );
}
