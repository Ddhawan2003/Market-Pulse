export default function FeedPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Move Feed</h1>
      <p className="text-sm text-gray-500 mb-8">Significant moves detected across your watchlist</p>

      <div className="rounded-lg border border-gray-200 bg-white p-8 text-center text-gray-400">
        No significant moves detected yet. Add tickers to your{' '}
        <a href="/watchlist" className="text-blue-500 hover:underline">watchlist</a>{' '}
        to get started.
      </div>
    </div>
  )
}
