import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { TrendUp, TrendDown, Info } from '@phosphor-icons/react'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import type { MarketEvent } from '@/lib/types'

interface MarketSnapshotProps {
  event: MarketEvent
}

export function MarketSnapshot({ event }: MarketSnapshotProps) {
  const isPositive = event.probabilityChange24h > 0
  const changeColor = isPositive ? 'text-bullish' : 'text-bearish'
  const TrendIcon = isPositive ? TrendUp : TrendDown
  
  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      notation: 'compact',
      maximumFractionDigits: 1
    }).format(value)
  }

  const timeAgo = (isoString: string) => {
    const minutes = Math.floor((Date.now() - new Date(isoString).getTime()) / 60000)
    if (minutes < 60) return `${minutes}m ago`
    const hours = Math.floor(minutes / 60)
    if (hours < 24) return `${hours}h ago`
    return `${Math.floor(hours / 24)}d ago`
  }

  const maxTrend = Math.max(...event.trend)
  const minTrend = Math.min(...event.trend)
  const range = maxTrend - minTrend

  return (
    <Card className="p-6">
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <h2 className="text-xl font-semibold text-foreground font-data">Market Snapshot</h2>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger>
                  <Info className="text-muted-foreground" size={16} />
                </TooltipTrigger>
                <TooltipContent>
                  <p className="text-xs max-w-xs">Current prediction market probability and recent trend. Data refreshed every 15 minutes.</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <h1 className="text-2xl font-bold text-foreground mb-2 font-data leading-tight">{event.question}</h1>
          <div className="flex items-center gap-3 flex-wrap">
            <Badge variant="secondary" className="font-data text-xs">{event.category}</Badge>
            <span className="text-xs text-muted-foreground font-data">Resolves: {new Date(event.resolutionDate).toLocaleDateString()}</span>
            <span className="text-xs text-muted-foreground font-data">Updated {timeAgo(event.lastUpdated)}</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2">
          <div className="flex items-end gap-3 mb-4">
            <div className="text-6xl font-bold text-foreground font-data">{event.currentProbability}%</div>
            <div className={`flex items-center gap-1 mb-2 font-data font-semibold ${changeColor}`}>
              <TrendIcon size={20} weight="bold" />
              <span className="text-lg">{Math.abs(event.probabilityChange24h).toFixed(1)}%</span>
              <span className="text-xs text-muted-foreground ml-1">24h</span>
            </div>
          </div>

          <div className="mb-4">
            <div className="h-3 bg-muted rounded-full overflow-hidden">
              <div 
                className="h-full bg-gradient-to-r from-bearish via-neutral to-bullish rounded-full transition-all duration-500"
                style={{ width: `${event.currentProbability}%` }}
              />
            </div>
          </div>

          <div className="flex items-center gap-2 mb-4">
            <span className="text-sm text-muted-foreground font-data">7-day trend:</span>
            <div className="flex-1 h-12 flex items-end gap-1">
              {event.trend.map((value, index) => {
                const height = range > 0 ? ((value - minTrend) / range) * 100 : 50
                const isLast = index === event.trend.length - 1
                return (
                  <div
                    key={index}
                    className={`flex-1 rounded-t transition-all ${isLast ? 'bg-accent' : 'bg-muted'}`}
                    style={{ height: `${Math.max(height, 10)}%` }}
                  />
                )
              })}
            </div>
          </div>

          <div className="text-sm text-muted-foreground font-data">
            Volume: {formatCurrency(event.volume)}
          </div>
        </div>

        <div className="flex items-center justify-center">
          <div className="relative w-40 h-40">
            <svg viewBox="0 0 100 100" className="transform -rotate-90">
              <circle
                cx="50"
                cy="50"
                r="40"
                fill="none"
                stroke="currentColor"
                strokeWidth="8"
                className="text-muted"
              />
              <circle
                cx="50"
                cy="50"
                r="40"
                fill="none"
                stroke="currentColor"
                strokeWidth="8"
                strokeDasharray={`${event.currentProbability * 2.51} 251`}
                className="text-accent transition-all duration-700"
                strokeLinecap="round"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="text-center">
                <div className="text-3xl font-bold text-foreground font-data">{event.currentProbability}%</div>
                <div className="text-xs text-muted-foreground font-data">Probability</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Card>
  )
}
