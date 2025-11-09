import { useState, type KeyboardEvent } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { MagnifyingGlass, TrendUp, TrendDown, ChartLine, CurrencyDollar } from "@phosphor-icons/react";
import { polymarketApi, type PolymarketMarket } from "@/lib/polymarketApi";

export function PolymarketTester() {
  const [identifier, setIdentifier] = useState("");
  const [loading, setLoading] = useState(false);
  const [market, setMarket] = useState<PolymarketMarket | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [searchResults, setSearchResults] = useState<PolymarketMarket[]>([]);

  const handleSearch = async () => {
    if (!identifier.trim()) {
      setError("Please enter a Polymarket URL");
      return;
    }

    // Validate it's a Polymarket URL
    if (!identifier.startsWith('https://polymarket.com')) {
      setError("Please enter a valid Polymarket URL (e.g., https://polymarket.com/event/...)");
      return;
    }

    setLoading(true);
    setError(null);
    setMarket(null);
    setSearchResults([]);

    try {
      console.log('[PolymarketTester] Scraping URL:', identifier);
      
      // Call the backend scraper (using relative URL so Vite proxy handles it)
      const response = await fetch('/api/polymarket/scrape', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url: identifier }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to scrape market');
      }

      const scrapedData = await response.json();
      console.log('[PolymarketTester] Scraped data:', scrapedData);
      
      // Convert scraped data to PolymarketMarket format
      const market: PolymarketMarket = {
        id: scrapedData.url,
        question: scrapedData.question || 'Unknown Market',
        description: scrapedData.description || '',
        outcomes: scrapedData.outcomes || [],
        endDate: scrapedData.end_date || 'Not specified',
        startDate: scrapedData.scraped_at,
        category: scrapedData.category || 'Uncategorized',
        tags: [],
        volume: parseFloat(scrapedData.volume?.replace(/[^0-9.]/g, '') || '0'),
        liquidity: parseFloat(scrapedData.liquidity?.replace(/[^0-9.]/g, '') || '0'),
        active: scrapedData.status === 'Active',
        closed: scrapedData.status === 'Closed',
        archived: false,
        resolvedOutcome: scrapedData.status === 'Resolved' ? 'Yes' : undefined,
        url: scrapedData.url,
        slug: scrapedData.url.split('/').pop() || '',
        createdAt: scrapedData.scraped_at,
        updatedAt: scrapedData.scraped_at,
        enableOrderBook: true,
        orderPriceMinTickSize: 0.01,
        marketType: 'binary',
        // Add scraped-specific fields
        rules: scrapedData.rules,
        resolutionSource: scrapedData.resolution_source,
        trends: scrapedData.trends,
        relatedMarkets: scrapedData.related_markets,
      };
      
      setMarket(market);
    } catch (err) {
      console.error('[PolymarketTester] Scraping error:', err);
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(`Failed to scrape market: ${errorMessage}`);
    } finally {
      setLoading(false);
    }
  };

  const selectMarket = (selectedMarket: PolymarketMarket) => {
    setMarket(selectedMarket);
    setSearchResults([]);
    setError(null);
  };

  const handleKeyPress = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <div className="space-y-6">
      {/* Search Input */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <MagnifyingGlass size={24} weight="duotone" />
            Polymarket API Tester
          </CardTitle>
          <CardDescription>
            Enter a market URL, slug, ID, or search term to fetch real-time data from Polymarket
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="https://polymarket.com/event/presidential-election-winner-2024"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              onKeyPress={handleKeyPress}
              className="flex-1"
            />
            <Button onClick={handleSearch} disabled={loading}>
              {loading ? "Scraping..." : "Scrape"}
            </Button>
          </div>

          <div className="text-sm text-muted-foreground space-y-1">
            <p><strong>Enter a Polymarket URL:</strong></p>
            <ul className="list-disc list-inside space-y-1 ml-2">
              <li>Example: <code className="text-xs bg-muted px-1 py-0.5 rounded">https://polymarket.com/event/presidential-election-winner-2024</code></li>
              <li>The scraper will extract: Question, Odds, Volume, Rules, Resolution Source, Trends, and more</li>
            </ul>
          </div>
        </CardContent>
      </Card>

      {/* Error/Info Message */}
      {error && (
        <Alert>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Loading State */}
      {loading && (
        <Card>
          <CardHeader>
            <Skeleton className="h-8 w-3/4" />
            <Skeleton className="h-4 w-1/2 mt-2" />
          </CardHeader>
          <CardContent className="space-y-4">
            <Skeleton className="h-20 w-full" />
            <Skeleton className="h-20 w-full" />
          </CardContent>
        </Card>
      )}

      {/* Search Results (when no exact match) */}
      {!loading && searchResults.length > 0 && (
        <div className="space-y-3">
          {searchResults.map((result, index) => (
            <Card 
              key={result.id} 
              className="cursor-pointer hover:border-accent transition-colors"
              onClick={() => selectMarket(result)}
            >
              <CardHeader>
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{index + 1}. {result.question}</CardTitle>
                    <CardDescription className="mt-2">
                      {result.category} • Volume: ${result.volume.toLocaleString()}
                    </CardDescription>
                  </div>
                  <Badge variant="outline" className="shrink-0">
                    Click to view
                  </Badge>
                </div>
              </CardHeader>
              {result.outcomes.length > 0 && (
                <CardContent>
                  <div className="flex gap-4 text-sm">
                    {result.outcomes.map((outcome) => (
                      <div key={outcome.id} className="flex items-center gap-2">
                        <span className="font-medium">{outcome.title}:</span>
                        <span className="text-accent font-bold">{outcome.price.toFixed(1)}%</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              )}
            </Card>
          ))}
        </div>
      )}

      {/* Market Details (when found) */}
      {!loading && market && (
        <div className="space-y-6">
          {/* Main Question Card */}
          <Card className="border-accent">
            <CardHeader>
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <CardTitle className="text-2xl">{market.question}</CardTitle>
                  <CardDescription className="mt-2 text-base">
                    {market.description}
                  </CardDescription>
                </div>
                <Badge 
                  variant={market.active ? "default" : "secondary"}
                  className="shrink-0"
                >
                  {market.active ? "Active" : market.closed ? "Closed" : "Inactive"}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Badge variant="outline">{market.category}</Badge>
                {market.tags.slice(0, 3).map((tag, i) => (
                  <Badge key={i} variant="outline" className="bg-muted">
                    {tag}
                  </Badge>
                ))}
              </div>
              <a 
                href={market.url} 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-sm text-accent hover:underline inline-flex items-center gap-1"
              >
                View on Polymarket →
              </a>
            </CardContent>
          </Card>

          {/* Stats Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Volume */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                  <CurrencyDollar size={16} />
                  Volume
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  ${market.volume.toLocaleString()}
                </div>
              </CardContent>
            </Card>

            {/* Liquidity */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                  <ChartLine size={16} />
                  Liquidity
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  ${market.liquidity.toLocaleString()}
                </div>
              </CardContent>
            </Card>

            {/* Start Date */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Created
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-xl font-bold">
                  {new Date(market.startDate).toLocaleDateString()}
                </div>
              </CardContent>
            </Card>

            {/* End Date */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Ends
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-xl font-bold">
                  {new Date(market.endDate).toLocaleDateString()}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Outcomes */}
          <Card>
            <CardHeader>
              <CardTitle>Current Odds</CardTitle>
              <CardDescription>Real-time market probabilities</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {market.outcomes.map((outcome) => {
                  const isPositive = outcome.price > 50;
                  return (
                    <div key={outcome.id} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="font-semibold text-lg">{outcome.title}</span>
                          {isPositive ? (
                            <TrendUp size={20} className="text-green-500" weight="bold" />
                          ) : (
                            <TrendDown size={20} className="text-red-500" weight="bold" />
                          )}
                        </div>
                        <div className="text-right">
                          <div className="text-2xl font-bold text-accent">
                            {outcome.price.toFixed(1)}%
                          </div>
                          <div className="text-sm text-muted-foreground">
                            {(outcome.price / 100).toFixed(2)}¢
                          </div>
                        </div>
                      </div>
                      
                      {/* Progress Bar */}
                      <div className="w-full bg-muted rounded-full h-2.5 overflow-hidden">
                        <div
                          className={`h-full rounded-full transition-all ${
                            isPositive ? 'bg-green-500' : 'bg-red-500'
                          }`}
                          style={{ width: `${outcome.price}%` }}
                        />
                      </div>

                      {outcome.liquidity && (
                        <div className="text-sm text-muted-foreground">
                          Liquidity: ${outcome.liquidity.toLocaleString()}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          {/* Market Metadata */}
          <Card>
            <CardHeader>
              <CardTitle>Market Details</CardTitle>
            </CardHeader>
            <CardContent>
              <dl className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <dt className="font-medium text-muted-foreground">Market ID</dt>
                  <dd className="font-mono text-xs mt-1 break-all">{market.id}</dd>
                </div>
                <div>
                  <dt className="font-medium text-muted-foreground">Slug</dt>
                  <dd className="font-mono text-xs mt-1">{market.slug}</dd>
                </div>
                <div>
                  <dt className="font-medium text-muted-foreground">Market Type</dt>
                  <dd className="mt-1 capitalize">{market.marketType}</dd>
                </div>
                <div>
                  <dt className="font-medium text-muted-foreground">Last Updated</dt>
                  <dd className="mt-1">{new Date(market.updatedAt).toLocaleString()}</dd>
                </div>
                {market.resolvedOutcome && (
                  <div className="md:col-span-2">
                    <dt className="font-medium text-muted-foreground">Resolved Outcome</dt>
                    <dd className="mt-1">
                      <Badge variant="default">{market.resolvedOutcome}</Badge>
                    </dd>
                  </div>
                )}
              </dl>
            </CardContent>
          </Card>

          {/* Resolution Rules */}
          {market.rules && market.rules !== "Rules not found" && (
            <Card>
              <CardHeader>
                <CardTitle>Resolution Rules</CardTitle>
                <CardDescription>How this market will be resolved</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm leading-relaxed">{market.rules}</p>
                {market.resolutionSource && market.resolutionSource !== "Not specified" && (
                  <div className="mt-4 pt-4 border-t">
                    <dt className="font-medium text-muted-foreground text-sm">Resolution Source</dt>
                    <dd className="mt-1 text-sm">{market.resolutionSource}</dd>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Trends */}
          {market.trends && market.trends.change_24h && (
            <Card>
              <CardHeader>
                <CardTitle>Trends</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-sm space-y-2">
                  {market.trends.change_24h && (
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">24h Change:</span>
                      <span className="font-semibold">{market.trends.change_24h}</span>
                    </div>
                  )}
                  {market.trends.peak_price && (
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Peak Price:</span>
                      <span>{market.trends.peak_price}</span>
                    </div>
                  )}
                  {market.trends.low_price && (
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Low Price:</span>
                      <span>{market.trends.low_price}</span>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Related Markets */}
          {market.relatedMarkets && market.relatedMarkets.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Related Markets</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {market.relatedMarkets.map((related, idx) => (
                    <a
                      key={idx}
                      href={related.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block text-sm text-accent hover:underline"
                    >
                      {related.title} →
                    </a>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
