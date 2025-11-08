import { useState, useEffect } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "./ui/card";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./ui/tabs";
import { Badge } from "./ui/badge";
import {
  fetchPolyMarketEvents,
  getTopMarketsByVolume,
  searchMarkets,
  SimplifiedMarket,
  PolyMarketEvent,
} from "../lib/polymarketApi";

export function PolyMarketIntegration() {
  const [markets, setMarkets] = useState<SimplifiedMarket[]>([]);
  const [rawEvents, setRawEvents] = useState<PolyMarketEvent[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  const loadTopMarkets = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getTopMarketsByVolume(10);
      setMarkets(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load markets");
    } finally {
      setLoading(false);
    }
  };

  const loadAllEvents = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchPolyMarketEvents(20);
      setRawEvents(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load events");
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await searchMarkets(searchQuery, 20);
      setRawEvents(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to search markets");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTopMarkets();
  }, []);

  const formatNumber = (num: number) => {
    if (num >= 1000000) return `$${(num / 1000000).toFixed(2)}M`;
    if (num >= 1000) return `$${(num / 1000).toFixed(1)}K`;
    return `$${num.toFixed(2)}`;
  };

  const formatProbability = (prob: number) => {
    return `${(prob * 100).toFixed(1)}%`;
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle>PolyMarket Live Data</CardTitle>
        <CardDescription>
          Real-time prediction markets from PolyMarket
        </CardDescription>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="top" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="top">Top Markets</TabsTrigger>
            <TabsTrigger value="search">Search</TabsTrigger>
            <TabsTrigger value="all">All Events</TabsTrigger>
          </TabsList>

          <TabsContent value="top" className="space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold">Top Markets by Volume</h3>
              <Button onClick={loadTopMarkets} disabled={loading} size="sm">
                {loading ? "Loading..." : "Refresh"}
              </Button>
            </div>

            {error && (
              <div className="p-4 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded-md">
                {error}
              </div>
            )}

            <div className="space-y-3">
              {markets.map((market) => (
                <Card key={market.id} className="p-4">
                  <div className="space-y-2">
                    <div className="flex justify-between items-start">
                      <h4 className="font-semibold text-sm">{market.title}</h4>
                      <Badge variant={market.active ? "default" : "secondary"}>
                        {market.active ? "Active" : "Closed"}
                      </Badge>
                    </div>
                    <p className="text-xs text-gray-600 dark:text-gray-400 line-clamp-2">
                      {market.description}
                    </p>
                    <div className="grid grid-cols-3 gap-2 text-xs">
                      <div>
                        <span className="text-gray-500">Probability:</span>
                        <div className="font-semibold">
                          {formatProbability(market.probability)}
                        </div>
                      </div>
                      <div>
                        <span className="text-gray-500">Volume:</span>
                        <div className="font-semibold">
                          {formatNumber(market.volume)}
                        </div>
                      </div>
                      <div>
                        <span className="text-gray-500">Liquidity:</span>
                        <div className="font-semibold">
                          {formatNumber(market.liquidity)}
                        </div>
                      </div>
                    </div>
                    {market.category && (
                      <Badge variant="outline" className="text-xs">
                        {market.category}
                      </Badge>
                    )}
                  </div>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="search" className="space-y-4">
            <div className="flex gap-2">
              <Input
                placeholder="Search markets..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
              />
              <Button onClick={handleSearch} disabled={loading}>
                {loading ? "Searching..." : "Search"}
              </Button>
            </div>

            {error && (
              <div className="p-4 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded-md">
                {error}
              </div>
            )}

            <div className="space-y-2">
              {rawEvents.map((event) => (
                <Card key={event.id} className="p-3">
                  <h4 className="font-semibold text-sm">{event.title}</h4>
                  <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                    {event.description}
                  </p>
                  <div className="flex gap-2 mt-2 text-xs">
                    <span>
                      Volume: {formatNumber(parseFloat(event.volume))}
                    </span>
                    <span>•</span>
                    <span>
                      Liquidity: {formatNumber(parseFloat(event.liquidity))}
                    </span>
                  </div>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="all" className="space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold">All Active Events</h3>
              <Button onClick={loadAllEvents} disabled={loading} size="sm">
                {loading ? "Loading..." : "Load Events"}
              </Button>
            </div>

            {error && (
              <div className="p-4 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded-md">
                {error}
              </div>
            )}

            <div className="space-y-2 max-h-96 overflow-y-auto">
              {rawEvents.map((event) => (
                <Card key={event.id} className="p-3">
                  <div className="flex justify-between items-start">
                    <h4 className="font-semibold text-sm flex-1">
                      {event.title}
                    </h4>
                    {event.featured && (
                      <Badge variant="default" className="text-xs ml-2">
                        Featured
                      </Badge>
                    )}
                  </div>
                  <p className="text-xs text-gray-600 dark:text-gray-400 mt-1 line-clamp-2">
                    {event.description}
                  </p>
                  <div className="flex gap-3 mt-2 text-xs text-gray-500">
                    <span>Vol: {formatNumber(parseFloat(event.volume))}</span>
                    <span>
                      Liq: {formatNumber(parseFloat(event.liquidity))}
                    </span>
                    {event.category && (
                      <Badge variant="outline" className="text-xs">
                        {event.category}
                      </Badge>
                    )}
                  </div>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
