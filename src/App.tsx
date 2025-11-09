import { useState, useEffect } from "react";
import { Toaster } from "@/components/ui/sonner";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ArrowClockwise, ChartLine, PlugsConnected } from "@phosphor-icons/react";
import { MarketSnapshot } from "@/components/MarketSnapshot";
import { EntityMonitor } from "@/components/EntityMonitor";
import { NarrativeTimeline } from "@/components/NarrativeTimeline";
import { AISummary } from "@/components/AISummary";
import { AnalyticsChatbot } from "@/components/AnalyticsChatbot";
import { PolymarketTester } from "@/components/PolymarketTester";
import { demoData, alternativeEvents } from "@/lib/mockData";
import type { AnalyticsData } from "@/lib/types";
import { toast } from "sonner";
import { usePolymarketExtension, transformToAnalyticsData } from "@/hooks/usePolymarketExtension";

function App() {
  const [selectedEventIndex, setSelectedEventIndex] = useState(0);
  const [selectedTab, setSelectedTab] = useState("polymarket-tester"); // Start with API tester
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [importedEvents, setImportedEvents] = useState<AnalyticsData[]>([]);
  
  // Polymarket extension integration
  const { isExtensionAvailable, hasNewData, latestData, clearNewDataFlag } = usePolymarketExtension();

  // Handle new data from extension
  useEffect(() => {
    if (hasNewData && latestData) {
      const analyticsData = transformToAnalyticsData(latestData);
      
      // Check if this event already exists
      const existingIndex = importedEvents.findIndex(
        e => e.event.id === analyticsData.event.id
      );
      
      if (existingIndex >= 0) {
        // Update existing event
        setImportedEvents(prev => {
          const updated = [...prev];
          updated[existingIndex] = analyticsData;
          return updated;
        });
        toast.success("Market data updated from Polymarket");
      } else {
        // Add new event
        setImportedEvents(prev => [...prev, analyticsData]);
        toast.success("New market imported from Polymarket");
        // Switch to the new market
        setSelectedEventIndex(importedEvents.length);
      }
      
      clearNewDataFlag();
    }
  }, [hasNewData, latestData, importedEvents.length, clearNewDataFlag]);

  const allEvents = [...importedEvents, demoData, ...alternativeEvents];
  const currentData: AnalyticsData = allEvents[selectedEventIndex];

  const handleRefresh = () => {
    setIsRefreshing(true);
    toast.info("Refreshing data...");

    setTimeout(() => {
      setIsRefreshing(false);
      toast.success("Data updated");
    }, 1500);
  };

  return (
    <div className="min-h-screen bg-background">
      <Toaster position="top-right" />

      <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <ChartLine size={32} weight="duotone" className="text-accent" />
              <div>
                <h1 className="text-2xl font-bold text-foreground font-data">
                  Prediction Market Analytics
                </h1>
                <p className="text-sm text-muted-foreground">
                  Market Intelligence Dashboard
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              {isExtensionAvailable && (
                <Badge
                  variant="outline"
                  className="bg-green-500/10 text-green-500 border-green-500/20 font-data"
                >
                  <PlugsConnected size={14} className="mr-1" />
                  Extension Connected
                </Badge>
              )}
              {importedEvents.length > 0 && (
                <Badge
                  variant="outline"
                  className="bg-blue-500/10 text-blue-500 border-blue-500/20 font-data"
                >
                  {importedEvents.length} Imported
                </Badge>
              )}
              <Badge
                variant="outline"
                className="bg-accent/10 text-accent border-accent/20 font-data"
              >
                Demo Mode
              </Badge>
              <Button
                variant="ghost"
                size="sm"
                onClick={handleRefresh}
                disabled={isRefreshing}
                className="gap-2"
              >
                <ArrowClockwise
                  size={16}
                  className={isRefreshing ? "animate-spin" : ""}
                />
                Refresh
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-6 py-8">
        <Tabs
          value={selectedTab}
          onValueChange={(v) => {
            setSelectedTab(v);
            if (v !== "polymarket-tester") {
              setSelectedEventIndex(parseInt(v));
            }
          }}
        >
          <TabsList className="mb-6">
            <TabsTrigger
              value="polymarket-tester"
              className="font-data"
            >
              🔍 API Tester
            </TabsTrigger>
            {allEvents.map((event, index) => (
              <TabsTrigger
                key={event.event.id}
                value={index.toString()}
                className="font-data"
              >
                {index < importedEvents.length && (
                  <span className="mr-1">📊</span>
                )}
                {event.event.category}
              </TabsTrigger>
            ))}
          </TabsList>

          <TabsContent value="polymarket-tester" className="space-y-6">
            <PolymarketTester />
          </TabsContent>

          {allEvents.map((data, index) => (
            <TabsContent
              key={data.event.id}
              value={index.toString()}
              className="space-y-6"
            >
              <MarketSnapshot event={data.event} />

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <EntityMonitor entities={data.entities} />
                <NarrativeTimeline timeline={data.timeline} />
              </div>

              <AISummary summary={data.summary} />
            </TabsContent>
          ))}
        </Tabs>
      </main>

      <footer className="border-t border-border mt-12 py-6">
        <div className="container mx-auto px-6">
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <p>Prediction Market Analytics Dashboard - Demo Application</p>
            <p className="font-data">Data updates every 15 minutes</p>
          </div>
        </div>
      </footer>

      <AnalyticsChatbot data={currentData} />
    </div>
  );
}

export default App;
