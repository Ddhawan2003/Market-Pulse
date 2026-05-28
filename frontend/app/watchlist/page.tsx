import { createServerClient } from '@/lib/supabase-server'
import WatchlistClient from './WatchlistClient'

export const dynamic = 'force-dynamic'

const USER_ID = process.env.NEXT_PUBLIC_USER_ID ?? '00000000-0000-0000-0000-000000000001'

export default async function WatchlistPage() {
  const supabase = createServerClient()

  const { data: items, error } = await supabase
    .from('watchlist')
    .select('*')
    .eq('user_id', USER_ID)
    .order('added_at', { ascending: false })

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Watchlist</h1>
      <p className="text-sm text-gray-500 mb-8">Tickers you are tracking for significant moves</p>
      {error && (
        <div className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          Supabase error: {error.message}
        </div>
      )}
      <WatchlistClient initialItems={items ?? []} userId={USER_ID} />
    </div>
  )
}
