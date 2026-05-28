'use client'

import { useState } from 'react'
import type { WatchlistItem } from '@/lib/types'

const SECTOR_ETFS = ['XLK', 'XLF', 'XLV', 'XLE', 'XLI', 'XLY', 'XLP', 'XLU', 'XLB', 'XLRE', 'XLC', 'SPY']

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'

interface Props {
  initialItems: WatchlistItem[]
  userId: string
}

export default function WatchlistClient({ initialItems, userId }: Props) {
  const [items, setItems] = useState<WatchlistItem[]>(initialItems)
  const [ticker, setTicker] = useState('')
  const [sectorEtf, setSectorEtf] = useState('XLK')
  const [threshold, setThreshold] = useState('2.0')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_URL}/watchlist/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          ticker: ticker.toUpperCase().trim(),
          sector_etf: sectorEtf,
          move_threshold: parseFloat(threshold),
        }),
      })
      if (!res.ok) {
        const text = await res.text()
        throw new Error(text)
      }
      const newItem: WatchlistItem = await res.json()
      setItems(prev => [newItem, ...prev])
      setTicker('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add ticker')
    } finally {
      setLoading(false)
    }
  }

  async function handleRemove(id: string) {
    try {
      await fetch(`${API_URL}/watchlist/${id}`, { method: 'DELETE' })
      setItems(prev => prev.filter(item => item.id !== id))
    } catch {
      setError('Failed to remove ticker')
    }
  }

  return (
    <div className="space-y-8">
      <div className="rounded-lg border border-gray-200 bg-white p-5">
        <h2 className="text-base font-semibold mb-4">Add Ticker</h2>
        <form onSubmit={handleAdd} className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs text-gray-500 mb-1">Ticker</label>
            <input
              value={ticker}
              onChange={e => setTicker(e.target.value)}
              placeholder="AAPL"
              required
              maxLength={10}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm w-24 uppercase focus:outline-none focus:border-blue-400"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">Sector ETF</label>
            <select
              value={sectorEtf}
              onChange={e => setSectorEtf(e.target.value)}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:border-blue-400"
            >
              {SECTOR_ETFS.map(etf => (
                <option key={etf} value={etf}>{etf}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">Move threshold %</label>
            <input
              type="number"
              step="0.5"
              min="0.5"
              max="20"
              value={threshold}
              onChange={e => setThreshold(e.target.value)}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm w-20 focus:outline-none focus:border-blue-400"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !ticker.trim()}
            className="bg-blue-600 text-white text-sm px-4 py-1.5 rounded hover:bg-blue-700 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Adding…' : 'Add ticker'}
          </button>
        </form>
        {error && <p className="mt-3 text-sm text-red-500">{error}</p>}
      </div>

      {items.length === 0 ? (
        <div className="rounded-lg border border-dashed border-gray-300 bg-white p-10 text-center text-gray-400">
          Your watchlist is empty. Add a ticker above to start tracking.
        </div>
      ) : (
        <div className="rounded-lg border border-gray-200 bg-white overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100 bg-gray-50">
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Ticker</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Sector ETF</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Threshold</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Added</th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {items.map((item, i) => (
                <tr
                  key={item.id}
                  className={i !== items.length - 1 ? 'border-b border-gray-100' : ''}
                >
                  <td className="px-4 py-3 font-semibold">{item.ticker}</td>
                  <td className="px-4 py-3 text-gray-500">{item.sector_etf}</td>
                  <td className="px-4 py-3 text-gray-500">±{item.move_threshold}%</td>
                  <td className="px-4 py-3 text-gray-400 text-xs">
                    {new Date(item.added_at).toLocaleDateString('en-US', {
                      month: 'short', day: 'numeric', year: 'numeric',
                    })}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      onClick={() => handleRemove(item.id)}
                      className="text-xs text-red-400 hover:text-red-600 transition-colors"
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
