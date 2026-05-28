import { createServerClient } from '@/lib/supabase-server'
import type { MoveEventWithCauses, Cause, TickerHistory } from '@/lib/types'
import Link from 'next/link'

export const dynamic = 'force-dynamic'

const CATEGORY_COLORS: Record<string, string> = {
  MACRO: 'bg-purple-100 text-purple-700',
  SECTOR: 'bg-blue-100 text-blue-700',
  COMPANY_SPECIFIC: 'bg-green-100 text-green-700',
  SYMPATHY: 'bg-yellow-100 text-yellow-700',
  NARRATIVE: 'bg-gray-100 text-gray-700',
}

function fmtPct(n: number): string {
  return `${n > 0 ? '+' : ''}${n.toFixed(2)}%`
}

function fmtDate(d: string): string {
  return new Date(`${d}T00:00:00`).toLocaleDateString('en-US', {
    month: 'short', day: 'numeric', year: 'numeric',
  })
}

export default async function TickerPage({ params }: { params: { symbol: string } }) {
  const symbol = params.symbol.toUpperCase()
  const supabase = createServerClient()

  const [{ data: eventData }, { data: historyData }] = await Promise.all([
    supabase
      .from('move_events')
      .select('*, causes(*)')
      .eq('ticker', symbol)
      .order('date', { ascending: false })
      .limit(20),
    supabase
      .from('ticker_history')
      .select('date, close')
      .eq('ticker', symbol)
      .order('date', { ascending: false })
      .limit(30),
  ])

  const events = (eventData as MoveEventWithCauses[] | null) ?? []
  const history = (historyData as Pick<TickerHistory, 'date' | 'close'>[] | null) ?? []

  const prices = history.map(r => r.close)
  const minPrice = prices.length ? Math.min(...prices) : 0
  const maxPrice = prices.length ? Math.max(...prices) : 0
  const priceRange = maxPrice - minPrice || 1

  return (
    <div>
      <Link href="/" className="text-sm text-gray-400 hover:text-gray-600 mb-4 inline-block">
        ← Feed
      </Link>
      <h1 className="text-2xl font-bold mb-1">{symbol}</h1>
      <p className="text-sm text-gray-500 mb-8">Move history with causal attribution</p>

      {history.length > 0 && (
        <div className="rounded-lg border border-gray-200 bg-white p-5 mb-6">
          <p className="text-xs font-medium text-gray-400 mb-3">
            PRICE HISTORY — last {history.length} sessions
          </p>
          <div className="flex items-end gap-0.5 h-20">
            {[...history].reverse().map((row, i) => {
              const heightPct = ((row.close - minPrice) / priceRange) * 100
              return (
                <div
                  key={i}
                  className="flex-1 flex flex-col justify-end"
                  title={`${row.date}: $${row.close.toFixed(2)}`}
                >
                  <div
                    className="bg-blue-400 rounded-sm"
                    style={{ height: `${Math.max(heightPct, 3)}%` }}
                  />
                </div>
              )
            })}
          </div>
          <div className="flex justify-between mt-2 text-xs text-gray-400">
            <span>{history[history.length - 1]?.date}</span>
            <span className="font-semibold text-gray-700">
              ${history[0]?.close.toFixed(2)}
            </span>
          </div>
        </div>
      )}

      {events.length === 0 ? (
        <div className="rounded-lg border border-gray-200 bg-white p-10 text-center text-gray-400">
          No significant moves recorded for {symbol} yet.
        </div>
      ) : (
        <div className="flex flex-col gap-4">
          {events.map(event => {
            const isUp = event.price_change_pct > 0
            const sortedCauses: Cause[] = [...(event.causes ?? [])].sort((a, b) => a.rank - b.rank)

            return (
              <div key={event.id} className="rounded-lg border border-gray-200 bg-white p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className={`text-xl font-bold ${isUp ? 'text-green-600' : 'text-red-600'}`}>
                    {fmtPct(event.price_change_pct)}
                  </span>
                  <span className="text-sm text-gray-400">{fmtDate(event.date)}</span>
                </div>

                <div className="flex flex-wrap gap-4 text-xs text-gray-400 pb-4 mb-4 border-b border-gray-100">
                  {event.spy_change_pct != null && <span>SPY {fmtPct(event.spy_change_pct)}</span>}
                  {event.sector_change_pct != null && <span>Sector {fmtPct(event.sector_change_pct)}</span>}
                  {event.vix_level != null && <span>VIX {event.vix_level.toFixed(1)}</span>}
                  {event.yield_delta_bps != null && (
                    <span>10Y {event.yield_delta_bps > 0 ? '+' : ''}{event.yield_delta_bps.toFixed(0)}bps</span>
                  )}
                </div>

                <div className="space-y-4">
                  {sortedCauses.map(cause => (
                    <div key={cause.id} className="flex gap-3">
                      <div className="flex-shrink-0 w-5 h-5 rounded-full bg-gray-100 flex items-center justify-center text-xs font-bold text-gray-500 mt-0.5">
                        {cause.rank}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span
                            className={`text-xs font-medium px-1.5 py-0.5 rounded ${CATEGORY_COLORS[cause.category] ?? 'bg-gray-100 text-gray-700'}`}
                          >
                            {cause.category.replace(/_/g, ' ')}
                          </span>
                          {cause.attribution_pct != null && (
                            <span className="text-xs text-gray-400">{cause.attribution_pct.toFixed(0)}%</span>
                          )}
                          {cause.confidence != null && (
                            <span className="text-xs text-gray-400">
                              {Math.round(cause.confidence * 100)}% conf.
                            </span>
                          )}
                        </div>
                        <p className="text-sm text-gray-700 mb-1">{cause.headline}</p>
                        {cause.evidence?.length > 0 && (
                          <ul className="space-y-0.5">
                            {cause.evidence.map((e, i) => (
                              <li key={i} className="text-xs text-gray-400">• {e}</li>
                            ))}
                          </ul>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
