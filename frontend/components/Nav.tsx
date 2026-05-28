import Link from 'next/link'

export default function Nav() {
  return (
    <nav className="border-b border-gray-200 bg-white">
      <div className="max-w-5xl mx-auto px-4 h-14 flex items-center gap-6">
        <span className="font-bold text-lg tracking-tight">Market Pulse</span>
        <div className="flex items-center gap-4 ml-4">
          <Link href="/" className="text-sm text-gray-600 hover:text-gray-900 transition-colors">
            Feed
          </Link>
          <Link href="/watchlist" className="text-sm text-gray-600 hover:text-gray-900 transition-colors">
            Watchlist
          </Link>
        </div>
      </div>
    </nav>
  )
}
