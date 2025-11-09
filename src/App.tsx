import { useState, useEffect } from "react";
// import { Toaster } from "@/components/ui/sonner";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  ArrowClockwise,
  ChartLine,
  PlugsConnected,
} from "@phosphor-icons/react";
import { MarketSnapshot } from "@/components/MarketSnapshot";
import { EntityMonitor } from "@/components/EntityMonitor";
import { NarrativeTimeline } from "@/components/NarrativeTimeline";
import { AISummary } from "@/components/AISummary";
import { AnalyticsChatbot } from "@/components/AnalyticsChatbot";
import type { AnalyticsData } from "@/lib/types";
import { useAnalyticsData } from "@/hooks/useAnalyticsData";
// import { toast } from "sonner";
import {
  usePolymarketExtension,
  transformToAnalyticsData,
} from "@/hooks/usePolymarketExtension";

// Chrome extension API types
declare const chrome: any;

async function getPageUrlFromIframe(): Promise<string | null> {
  return new Promise((resolve) => {
    try {
      // 1. Check if URL is passed via query params (from panel.js)
      const params = new URLSearchParams(window.location.search);
      const marketUrl = params.get("marketUrl");
      if (marketUrl && marketUrl.includes("polymarket.com")) {
        console.log("[App] Using URL from query params:", marketUrl);
        return resolve(marketUrl);
      }

      // 2. Try to get from background script (works in extension context)
      if (typeof chrome !== "undefined" && chrome.runtime?.sendMessage) {
        console.log("[App] Requesting page URL from background script...");

        const timeout = setTimeout(() => {
          console.warn("[App] Background script timeout, using fallback");
          resolve(window.location.href);
        }, 2000);

        chrome.runtime.sendMessage(
          { type: "GET_CURRENT_TAB_URL" },
          (response: any) => {
            clearTimeout(timeout);
            console.log("[App] Background script response:", response);
            if (response?.url && response.url.includes("polymarket.com")) {
              resolve(response.url);
            } else {
              console.warn("[App] No valid URL in response");
              resolve(window.location.href);
            }
          }
        );
        return;
      }

      // Fallback
      console.log("[App] Using direct window.location.href");
      resolve(window.location.href);
    } catch (err) {
      console.error("Failed to get page URL:", err);
      resolve(null);
    }
  });
}

function App() {
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [importedEvents, setImportedEvents] = useState<AnalyticsData[]>([]);

  const { events, primaryEvent, isLoading, isLive, refresh } =
    useAnalyticsData();

  // Polymarket extension integration
  const { isExtensionAvailable, hasNewData, latestData, clearNewDataFlag } =
    usePolymarketExtension();

  // Determine if we should show the real data or demo
  const hasRealData =
    events.length > 0 && events[0].event.id !== "demo-fed-rate";
  const shouldShowDemo = !hasRealData && importedEvents.length === 0;

  // Handle new data from extension (functional update avoids stale closures)
  useEffect(() => {
    if (!hasNewData || !latestData) return;

    const analyticsData = transformToAnalyticsData(latestData);

    setImportedEvents((prev) => {
      const existingIndex = prev.findIndex(
        (e) => e.event.id === analyticsData.event.id
      );

      if (existingIndex >= 0) {
        const updated = [...prev];
        updated[existingIndex] = analyticsData;
        // toast.success("Market data updated from Polymarket");
        return updated;
      }

      // append new
      // toast.success("New market imported from Polymarket");
      return [...prev, analyticsData];
    });

    clearNewDataFlag();
  }, [hasNewData, latestData, clearNewDataFlag]);

  const allEvents = [...importedEvents, ...events];
  const currentData: AnalyticsData = allEvents[0] ?? primaryEvent;

  const handleRefresh = async () => {
    setIsRefreshing(true);
    // toast.info("Refreshing data...");

    try {
      await refresh();
      // toast.success("Live data updated");
    } catch (error) {
      // Toast already handled by hook
      console.error(error);
    } finally {
      setIsRefreshing(false);
    }
  };

  const handleGenerateAnalysis = async () => {
    setIsRefreshing(true);

    try {
      console.log("[App] Getting page URL from iframe...");
      const marketUrl = await getPageUrlFromIframe();
      console.log("[App] Detected URL:", marketUrl);

      if (!marketUrl) {
        // toast.error("Could not detect market URL", {
        //   description:
        //     "Make sure the extension is running on a Polymarket page.",
        // });
        console.error("Could not detect market URL");
        setIsRefreshing(false);
        return;
      }

      if (!marketUrl.includes("polymarket.com")) {
        // toast.error("Not on Polymarket", {
        //   description:
        //     "Please navigate to a Polymarket market page to generate analysis",
        // });
        console.error("Not on Polymarket");
        setIsRefreshing(false);
        return;
      }

      // toast.info("Running full analysis...", {
      //   description: "This may take up to a minute",
      // });
      console.log("Running full analysis...");

      console.log("[App] Sending analysis request via background script");
      console.log("[App] Request body:", { url: marketUrl });

      // Use background script to make the request (avoids CORS/mixed content issues)
      const result = await new Promise<any>((resolve, reject) => {
        chrome.runtime.sendMessage(
          { type: "RUN_ANALYSIS", marketUrl },
          (response: any) => {
            if (chrome.runtime.lastError) {
              reject(new Error(chrome.runtime.lastError.message));
            } else if (response?.success) {
              resolve(response);
            } else {
              reject(new Error(response?.error || "Analysis failed"));
            }
          }
        );
      });

      console.log("[App] Analysis result:", result);

      // If we got analytics data directly, use it
      if (result.analyticsData) {
        console.log(
          "[App] Received analytics data directly from background script"
        );

        // Send data to background script to inject into Polymarket page
        chrome.runtime.sendMessage(
          {
            type: "INJECT_ANALYSIS",
            analyticsData: result.analyticsData,
          },
          (response) => {
            console.log("[App] Content script injection response:", response);
          }
        );

        // Import the data into the app
        setImportedEvents((prev) => {
          const analyticsData = result.analyticsData;
          const existingIndex = prev.findIndex(
            (e) => e.event.id === analyticsData.event.id
          );

          if (existingIndex >= 0) {
            const updated = [...prev];
            updated[existingIndex] = analyticsData;
            return updated;
          }

          return [analyticsData, ...prev];
        });
      }

      // toast.success("Analysis complete!", {
      //   description: `Generated for: ${result.marketTitle || "market"}`,
      // });
      console.log("Analysis complete!", result.marketTitle || "market");

      // Small delay before refresh
      await new Promise((resolve) => setTimeout(resolve, 300));

      // Refresh to load the new data
      await refresh();
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown error";
      console.error("[App] Analysis error:", error);
      // toast.error("Analysis failed", { description: message });
    } finally {
      setIsRefreshing(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* <Toaster position="top-right" /> */}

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
                className={`font-data ${
                  isLive
                    ? "bg-green-500/10 text-green-500 border-green-500/20"
                    : "bg-yellow-500/10 text-yellow-500 border-yellow-500/20"
                }`}
              >
                {isLoading ? "Loading..." : isLive ? "Live Data" : "Demo Mode"}
              </Badge>
              <Button
                variant="default"
                size="sm"
                onClick={handleGenerateAnalysis}
                disabled={isRefreshing}
                className="gap-2 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800"
              >
                <ArrowClockwise
                  size={16}
                  className={isRefreshing ? "animate-spin" : ""}
                />
                Generate Analysis
              </Button>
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
        {/* Show instructions if showing demo/fallback data */}
        {!isLive && !isLoading && (
          <div className="mb-6 p-6 border-2 border-dashed border-blue-500/30 rounded-lg bg-blue-500/5">
            <h2 className="text-lg font-bold text-blue-600 mb-3 flex items-center gap-2">
              <ChartLine size={24} weight="duotone" />
              No Live Data - Showing Demo
            </h2>
            <div className="text-sm text-muted-foreground space-y-2">
              <p>To see real Polymarket analysis data:</p>
              <ol className="list-decimal list-inside space-y-1 ml-2">
                <li>
                  Go to <strong>polymarket.com</strong> and click on any market
                </li>
                <li>
                  The extension panel will appear - click{" "}
                  <strong>"Generate Analysis"</strong>
                </li>
                <li>Wait ~30-60 seconds for the analysis to complete</li>
                <li>
                  Click the <strong>Refresh button</strong> above
                </li>
              </ol>
            </div>
          </div>
        )}

        {/* Main Analysis Content */}
        <div className="space-y-6">
          {/* <MarketSnapshot event={currentData.event} /> */}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <EntityMonitor entities={currentData.entities} />
                <NarrativeTimeline timeline={currentData.timeline} />
              </div>
              <AISummary summary={currentData.summary} />
            </div>
            <div className="lg:col-span-1">
              <AnalyticsChatbot data={currentData} inline />
            </div>
          </div>
        </div>
      </main>

      <footer className="border-t border-border mt-12 py-6">
        <div className="container mx-auto px-6">
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <p>Prediction Market Analytics Dashboard - Demo Application</p>
            <p className="font-data">Data updates every 15 minutes</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
