export default function WatchlistPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Watchlist</h1>
      <p className="text-sm text-gray-500 mb-8">Tickers you are tracking for significant moves</p>

      <div className="rounded-lg border border-dashed border-gray-300 bg-white p-8 text-center text-gray-400">
        Your watchlist is empty. Add a ticker to start tracking.
      </div>
    </div>
  )
}
