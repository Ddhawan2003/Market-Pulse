import { createServerClient } from '@/lib/supabase-server'
import type { MoveEventWithCauses, Cause } from '@/lib/types'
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

export default async function FeedPage() {
  const supabase = createServerClient()

  const { data } = await supabase
    .from('move_events')
    .select('*, causes(*)')
    .order('date', { ascending: false })
    .order('created_at', { ascending: false })
    .limit(20)

  const events = (data as MoveEventWithCauses[] | null) ?? []

  if (events.length === 0) {
    return (
      <div>
        <h1 className="text-2xl font-bold mb-1">Move Feed</h1>
        <p className="text-sm text-gray-500 mb-8">Significant moves across your watchlist, with AI-attributed causes</p>
        <div className="rounded-lg border border-gray-200 bg-white p-10 text-center text-gray-400">
          No significant moves yet.{' '}
          <Link href="/watchlist" className="text-blue-500 hover:underline">
            Add tickers to your watchlist
          </Link>{' '}
          and run the pipeline to see results.
        </div>
      </div>
    )
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Move Feed</h1>
      <p className="text-sm text-gray-500 mb-8">Significant moves across your watchlist, with AI-attributed causes</p>

      <div className="flex flex-col gap-4">
        {events.map((event) => {
          const isUp = event.price_change_pct > 0
          const sortedCauses: Cause[] = [...(event.causes ?? [])].sort((a, b) => a.rank - b.rank)
          const primary = sortedCauses[0]

          return (
            <div
              key={event.id}
              className="rounded-lg border border-gray-200 bg-white p-5 hover:border-gray-300 transition-colors"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <Link
                    href={`/ticker/${event.ticker}`}
                    className="text-xl font-bold hover:text-blue-600 transition-colors"
                  >
                    {event.ticker}
                  </Link>
                  <span className={`text-lg font-semibold ${isUp ? 'text-green-600' : 'text-red-600'}`}>
                    {fmtPct(event.price_change_pct)}
                  </span>
                </div>
                <span className="text-sm text-gray-400">{fmtDate(event.date)}</span>
              </div>

              {primary && (
                <div className="mb-3">
                  <div className="flex items-center gap-2 mb-1.5">
                    <span
                      className={`text-xs font-medium px-2 py-0.5 rounded-full ${CATEGORY_COLORS[primary.category] ?? 'bg-gray-100 text-gray-700'}`}
                    >
                      {primary.category.replace(/_/g, ' ')}
                    </span>
                    {primary.confidence != null && (
                      <span className="text-xs text-gray-400">
                        {Math.round(primary.confidence * 100)}% confidence
                      </span>
                    )}
                    {primary.attribution_pct != null && (
                      <span className="text-xs text-gray-400">
                        {primary.attribution_pct.toFixed(0)}% attributed
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-700">{primary.headline}</p>
                </div>
              )}

              <div className="flex flex-wrap gap-4 text-xs text-gray-400 mt-3 pt-3 border-t border-gray-100">
                {event.spy_change_pct != null && <span>SPY {fmtPct(event.spy_change_pct)}</span>}
                {event.sector_change_pct != null && <span>Sector {fmtPct(event.sector_change_pct)}</span>}
                {event.vix_level != null && <span>VIX {event.vix_level.toFixed(1)}</span>}
                {event.yield_delta_bps != null && (
                  <span>10Y Yield {event.yield_delta_bps > 0 ? '+' : ''}{event.yield_delta_bps.toFixed(0)}bps</span>
                )}
                {sortedCauses.length > 1 && (
                  <Link
                    href={`/ticker/${event.ticker}`}
                    className="ml-auto text-blue-400 hover:text-blue-600 transition-colors"
                  >
                    +{sortedCauses.length - 1} more causes →
                  </Link>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
