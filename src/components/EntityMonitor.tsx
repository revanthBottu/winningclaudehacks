import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { TrendUp, TrendDown, Minus, Users } from '@phosphor-icons/react'
import { ScrollArea } from '@/components/ui/scroll-area'
import type { Entity } from '@/lib/types'

interface EntityMonitorProps {
  entities: Entity[]
}

export function EntityMonitor({ entities }: EntityMonitorProps) {
  const getSentimentColor = (sentiment: Entity['sentiment']) => {
    switch (sentiment) {
      case 'positive':
        return 'bg-bullish/10 text-bullish border-bullish/20'
      case 'negative':
        return 'bg-bearish/10 text-bearish border-bearish/20'
      case 'mixed':
        return 'bg-neutral/10 text-neutral border-neutral/20'
      default:
        return 'bg-muted text-muted-foreground border-border'
    }
  }

  const getSentimentLabel = (sentiment: Entity['sentiment']) => {
    return sentiment.charAt(0).toUpperCase() + sentiment.slice(1)
  }

  const formatNumber = (num: number) => {
    if (num >= 1000) {
      return `${(num / 1000).toFixed(1)}k`
    }
    return num.toString()
  }

  const getTrendIcon = (trend: number) => {
    if (trend > 0) return <TrendUp size={16} weight="bold" className="text-bullish" />
    if (trend < 0) return <TrendDown size={16} weight="bold" className="text-bearish" />
    return <Minus size={16} weight="bold" className="text-muted-foreground" />
  }

  return (
    <Card className="p-6">
      <div className="flex items-center gap-2 mb-6">
        <Users className="text-primary" size={24} weight="duotone" />
        <h2 className="text-xl font-semibold text-foreground font-data">Key Entities</h2>
      </div>

      <ScrollArea className="h-[500px] pr-4">
        <div className="space-y-4">
          {entities.map((entity, index) => (
            <div
              key={entity.id}
              className="p-4 rounded-lg border border-border bg-background hover:bg-accent/5 transition-colors cursor-pointer"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-semibold text-foreground font-data">{entity.name}</h3>
                    {index === 0 && (
                      <Badge variant="secondary" className="text-xs font-data">Top</Badge>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground">{entity.role}</p>
                </div>
                <Badge variant="outline" className={`${getSentimentColor(entity.sentiment)} font-data text-xs`}>
                  {getSentimentLabel(entity.sentiment)}
                </Badge>
              </div>

              <div className="grid grid-cols-2 gap-3 mb-3">
                <div>
                  <div className="text-xs text-muted-foreground mb-1 font-data">Mentions</div>
                  <div className="flex items-center gap-2">
                    <span className="text-lg font-semibold text-foreground font-data">
                      {formatNumber(entity.mentionCount)}
                    </span>
                    <div className="flex items-center gap-1">
                      {getTrendIcon(entity.mentionTrend)}
                      <span className={`text-xs font-semibold font-data ${
                        entity.mentionTrend > 0 ? 'text-bullish' : 
                        entity.mentionTrend < 0 ? 'text-bearish' : 
                        'text-muted-foreground'
                      }`}>
                        {entity.mentionTrend > 0 ? '+' : ''}{entity.mentionTrend}%
                      </span>
                    </div>
                  </div>
                </div>

                <div>
                  <div className="text-xs text-muted-foreground mb-1 font-data">Sentiment Score</div>
                  <div className="text-lg font-semibold text-foreground font-data">
                    {entity.sentimentScore > 0 ? '+' : ''}{entity.sentimentScore.toFixed(2)}
                  </div>
                </div>
              </div>

              <div className="pt-3 border-t border-border">
                <p className="text-sm text-foreground">{entity.recentHighlight}</p>
              </div>
            </div>
          ))}
        </div>
      </ScrollArea>
    </Card>
  )
}
