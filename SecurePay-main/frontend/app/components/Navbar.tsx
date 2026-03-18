import Link from 'next/link';

export default function Navbar() {
  return (
    <nav className="bg-blue-600 text-white px-6 py-4 flex justify-between items-center">
      <Link href="/" className="text-2xl font-bold">
        SecurePay
      </Link>
      <div className="space-x-4">
        <Link href="/dashboard" className="hover:underline">
          Dashboard
        </Link>
        <Link href="/transactions" className="hover:underline">
          Transactions
        </Link>
        <Link href="/alerts" className="hover:underline">
          Alerts
        </Link>
      </div>
    </nav>
  );
}
