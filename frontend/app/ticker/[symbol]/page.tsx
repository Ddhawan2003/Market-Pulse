interface Props {
  params: { symbol: string }
}

export default function TickerPage({ params }: Props) {
  const symbol = params.symbol.toUpperCase()

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">{symbol}</h1>
      <p className="text-sm text-gray-500 mb-8">Move history and causal attribution</p>

      <div className="rounded-lg border border-gray-200 bg-white p-8 text-center text-gray-400">
        No move events recorded for {symbol} yet.
      </div>
    </div>
  )
}
