import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'
import { Lightbulb, Warning, Export, Sparkle } from '@phosphor-icons/react'
import type { AnalysisSummary } from '@/lib/types'
import { toast } from 'sonner'

interface AISummaryProps {
  summary: AnalysisSummary
}

export function AISummary({ summary }: AISummaryProps) {
  const getConfidenceBadge = () => {
    const variants: Record<AnalysisSummary['confidence'], { bg: string; text: string; label: string }> = {
      high: { bg: 'bg-bullish/10', text: 'text-bullish', label: 'High Confidence' },
      medium: { bg: 'bg-neutral/10', text: 'text-neutral', label: 'Medium Confidence' },
      low: { bg: 'bg-bearish/10', text: 'text-bearish', label: 'Low Confidence' }
    }
    const variant = variants[summary.confidence]
    return (
      <Badge variant="outline" className={`${variant.bg} ${variant.text} border-0 font-data text-xs`}>
        {variant.label}
      </Badge>
    )
  }

  const handleExportJSON = () => {
    const json = JSON.stringify(summary, null, 2)
    navigator.clipboard.writeText(json)
    toast.success('Summary JSON copied to clipboard')
  }

  return (
    <Card className="p-6">
      <div className="flex items-start justify-between mb-6">
        <div className="flex items-center gap-2">
          <Sparkle className="text-accent" size={24} weight="duotone" />
          <h2 className="text-xl font-semibold text-foreground font-data">AI-Generated Summary</h2>
        </div>
        <div className="flex items-center gap-2">
          {getConfidenceBadge()}
          <Button variant="ghost" size="sm" onClick={handleExportJSON} className="gap-2">
            <Export size={16} />
            Export JSON
          </Button>
        </div>
      </div>

      <div className="space-y-6">
        <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg">
          <div className="flex items-start gap-3">
            <Lightbulb size={20} weight="duotone" className="text-accent flex-shrink-0 mt-0.5" />
            <p className="text-sm font-semibold text-foreground leading-relaxed">{summary.headline}</p>
          </div>
        </div>

        <div>
          <h3 className="text-sm font-semibold text-foreground mb-2 font-data">Market Snapshot</h3>
          <p className="text-sm text-foreground leading-relaxed">{summary.marketSnapshot}</p>
        </div>

        <Separator />

        <div>
          <h3 className="text-sm font-semibold text-foreground mb-2 font-data">Key Figures</h3>
          <p className="text-sm text-foreground leading-relaxed">{summary.keyFiguresNarrative}</p>
        </div>

        <Separator />

        <div>
          <h3 className="text-sm font-semibold text-foreground mb-2 font-data">News & Social Narrative</h3>
          <p className="text-sm text-foreground leading-relaxed">{summary.newsNarrative}</p>
        </div>

        <Separator />

        <div>
          <h3 className="text-sm font-semibold text-foreground mb-2 font-data">Market Intelligence & Outlook</h3>
          <p className="text-sm text-foreground leading-relaxed">{summary.inference}</p>
        </div>

        {summary.caveats.length > 0 && (
          <>
            <Separator />
            <Alert>
              <Warning size={16} className="text-destructive" />
              <AlertDescription>
                <div className="mb-2 font-semibold text-sm font-data">Important Caveats</div>
                <ul className="space-y-1.5 text-xs text-muted-foreground">
                  {summary.caveats.map((caveat, index) => (
                    <li key={index} className="flex items-start gap-2">
                      <span className="text-destructive flex-shrink-0 mt-0.5">•</span>
                      <span>{caveat}</span>
                    </li>
                  ))}
                </ul>
              </AlertDescription>
            </Alert>
          </>
        )}

        <div className="text-xs text-muted-foreground font-data">
          Generated {new Date(summary.generatedAt).toLocaleString()}
        </div>
      </div>
    </Card>
  )
}
