// Background service worker for the Polymarket extension
// Handles communication between content script, popup, and external app

console.log("[Polymarket Extractor] Background service worker started");

// Store the latest extracted data
let latestMarketData = null;

// Configuration for the dashboard app
const DASHBOARD_URL = "http://localhost:5173"; // Update this to match your app's URL

/**
 * Listen for messages from content script and popup
 */
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log("[Background] Received message:", request.type);

  if (request.type === "POLYMARKET_DATA_EXTRACTED") {
    // Store the data
    latestMarketData = request.data;

    // Save to chrome.storage for persistence
    chrome.storage.local.set(
      {
        latestMarketData: latestMarketData,
        lastUpdate: new Date().toISOString(),
      },
      () => {
        console.log("[Background] Data saved to storage");
      }
    );

    // Show notification
    chrome.action.setBadgeText({ text: "1" });
    chrome.action.setBadgeBackgroundColor({ color: "#4CAF50" });

    sendResponse({ success: true, message: "Data received and stored" });
  } else if (request.type === "GET_LATEST_DATA") {
    sendResponse({ success: true, data: latestMarketData });
  } else if (request.type === "SEND_TO_DASHBOARD") {
    // Send data to the dashboard application
    sendToDashboard(latestMarketData)
      .then(() => {
        sendResponse({ success: true, message: "Data sent to dashboard" });
      })
      .catch((error) => {
        sendResponse({ success: false, error: error.message });
      });
    return true; // Keep the message channel open for async response
  } else if (request.type === "CLEAR_BADGE") {
    chrome.action.setBadgeText({ text: "" });
    sendResponse({ success: true });
  } else if (request.type === "GET_CURRENT_TAB_URL") {
    // Get the current active tab's URL
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs && tabs[0] && tabs[0].url) {
        sendResponse({ url: tabs[0].url });
      } else {
        sendResponse({ url: null });
      }
    });
    return true; // Keep channel open for async response
  } else if (request.type === "RUN_ANALYSIS") {
    console.log("[Background] Starting analysis for URL:", request.marketUrl);
    runAnalysisForMarket(request.marketUrl)
      .then((payload) => {
        console.log("[Background] Analysis succeeded:", payload);
        sendResponse({ success: true, ...payload });
      })
      .catch((error) => {
        console.error("[Background] Analysis failed:", error);
        console.error(
          "[Background] Error details:",
          error.message,
          error.stack
        );
        sendResponse({
          success: false,
          error: error.message || "Analysis failed",
        });
      });
    return true;
  } else if (request.type === "INJECT_ANALYSIS") {
    // Forward analytics data to content script for injection
    console.log("[Background] Forwarding INJECT_ANALYSIS to content script");

    // Get the tab ID from the sender (the iframe is in a tab)
    const tabId = sender.tab?.id;

    if (tabId) {
      console.log("[Background] Sending to tab ID:", tabId);
      chrome.tabs.sendMessage(
        tabId,
        {
          type: "INJECT_ANALYSIS",
          analyticsData: request.analyticsData,
        },
        (response) => {
          if (chrome.runtime.lastError) {
            console.error(
              "[Background] Error sending to content script:",
              chrome.runtime.lastError
            );
            sendResponse({
              success: false,
              error: chrome.runtime.lastError.message,
            });
          } else {
            console.log("[Background] Content script responded:", response);
            sendResponse(response || { success: true });
          }
        }
      );
    } else {
      console.error("[Background] No tab ID found in sender:", sender);
      sendResponse({ success: false, error: "No tab ID found" });
    }
    return true; // Keep channel open for async response
  } else if (request.type === "TEST_INJECT_REQUEST") {
    // Test injection - fetch data and send to content script
    console.log("[Background] TEST_INJECT_REQUEST received");

    // Get the tab ID from the sender
    const tabId = sender.tab?.id;

    if (!tabId) {
      console.error("[Background] No tab ID for test inject");
      sendResponse({ success: false, error: "No tab ID found" });
      return true;
    }

    // Fetch the data from Flask
    fetch("http://localhost:5001/api/data")
      .then((response) => response.json())
      .then((analyticsData) => {
        console.log(
          "[Background] Fetched data for test inject, sending to tab:",
          tabId
        );

        // Send to content script
        chrome.tabs.sendMessage(
          tabId,
          {
            type: "INJECT_ANALYSIS",
            analyticsData: analyticsData,
          },
          (response) => {
            if (chrome.runtime.lastError) {
              console.error(
                "[Background] Error in test inject:",
                chrome.runtime.lastError
              );
              sendResponse({
                success: false,
                error: chrome.runtime.lastError.message,
              });
            } else {
              console.log("[Background] Test inject succeeded:", response);
              sendResponse(response || { success: true });
            }
          }
        );
      })
      .catch((error) => {
        console.error(
          "[Background] Error fetching data for test inject:",
          error
        );
        sendResponse({ success: false, error: error.message });
      });

    return true; // Keep channel open for async response
  }

  return true;
});

/**
 * Send data to the dashboard application
 */
async function sendToDashboard(marketData) {
  try {
    // Transform Polymarket data to match your app's AnalyticsData format
    const transformedData = transformPolymarketData(marketData);

    // Send via postMessage to the dashboard if it's open
    const tabs = await chrome.tabs.query({ url: `${DASHBOARD_URL}/*` });

    if (tabs.length > 0) {
      // Send to open dashboard tabs
      for (const tab of tabs) {
        await chrome.tabs.sendMessage(tab.id, {
          type: "POLYMARKET_DATA_UPDATE",
          data: transformedData,
        });
      }
      console.log("[Background] Data sent to dashboard tabs");
    } else {
      // Open dashboard in new tab and send data
      const newTab = await chrome.tabs.create({ url: DASHBOARD_URL });

      // Wait for tab to load, then send data
      chrome.tabs.onUpdated.addListener(function listener(tabId, changeInfo) {
        if (tabId === newTab.id && changeInfo.status === "complete") {
          chrome.tabs.sendMessage(tabId, {
            type: "POLYMARKET_DATA_UPDATE",
            data: transformedData,
          });
          chrome.tabs.onUpdated.removeListener(listener);
        }
      });
      console.log("[Background] Dashboard opened in new tab");
    }

    // Also save to storage for the dashboard to fetch
    await chrome.storage.local.set({
      dashboardData: transformedData,
      lastDashboardUpdate: new Date().toISOString(),
    });
  } catch (error) {
    console.error("[Background] Error sending to dashboard:", error);
    throw error;
  }
}

/**
 * Transform Polymarket data to AnalyticsData format
 */
function transformPolymarketData(polymarketData) {
  if (!polymarketData) return null;

  // Calculate probability from outcomes
  const yesOutcome = polymarketData.outcomes.find(
    (o) => o.name.toLowerCase() === "yes" || o.probability > 50
  );
  const currentProbability = yesOutcome ? yesOutcome.probability : 50;

  // Create the transformed data matching your app's types
  const transformed = {
    event: {
      id: polymarketData.marketId || `pm-${Date.now()}`,
      question: polymarketData.question || "Untitled Market",
      category: polymarketData.category || "Polymarket",
      resolutionDate:
        polymarketData.endDate ||
        new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
      currentProbability: currentProbability,
      probabilityChange24h: 0, // We don't have historical data yet
      volume: polymarketData.volume || 0,
      trend: [currentProbability], // Single data point for now
      lastUpdated: polymarketData.extractedAt,
    },
    entities: [], // Will be populated from description analysis
    timeline: [
      {
        id: `tl-${Date.now()}`,
        timestamp: polymarketData.extractedAt,
        type: "market",
        source: "Polymarket",
        title: "Market Data Imported",
        content:
          polymarketData.description || "Market data imported from Polymarket",
        entityIds: [],
        url: polymarketData.url,
      },
    ],
    summary: {
      eventId: polymarketData.marketId || `pm-${Date.now()}`,
      headline: polymarketData.question || "Polymarket Market",
      marketSnapshot: `Current probability: ${currentProbability.toFixed(
        1
      )}%. Volume: $${(polymarketData.volume || 0).toLocaleString()}.`,
      keyFiguresNarrative:
        "Imported from Polymarket - entity analysis pending.",
      newsNarrative: polymarketData.description || "No description available.",
      inference: `This market is trading at ${currentProbability.toFixed(
        1
      )}% probability.`,
      confidence: "high",
      caveats: [
        "Data imported from Polymarket",
        "Historical trends not yet available",
      ],
      generatedAt: polymarketData.extractedAt,
    },
    polymarketRaw: polymarketData, // Keep raw data for reference
  };

  return transformed;
}

/**
 * Handle extension installation
 */
chrome.runtime.onInstalled.addListener((details) => {
  if (details.reason === "install") {
    console.log("[Background] Extension installed");
    // Open welcome page or instructions
  } else if (details.reason === "update") {
    console.log("[Background] Extension updated");
  }
});

// background.js - simple service worker placeholder for manifest v3
// Currently unused but required by manifest. Keeps the extension alive for potential messaging.
chrome.runtime.onInstalled.addListener(() => {
  console.log("PMA extension installed (minimal listener)");
});

async function runAnalysisForMarket(marketUrl) {
  console.log("[Background] runAnalysisForMarket called with:", marketUrl);

  if (!marketUrl) {
    throw new Error("Missing Polymarket URL");
  }

  const apiUrl = "http://localhost:5001/api/analyze";
  console.log("[Background] Fetching:", apiUrl);

  let response;
  try {
    response = await fetch(apiUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: marketUrl }),
    });
    console.log("[Background] Fetch completed, status:", response.status);
  } catch (fetchError) {
    console.error("[Background] Fetch error:", fetchError);
    throw new Error(`Failed to connect to backend: ${fetchError.message}`);
  }

  console.log("[Background] Response status:", response.status);

  if (!response.ok) {
    let errorMessage = `Backend responded with status ${response.status}`;
    try {
      const payload = await response.json();
      if (payload && payload.error) {
        errorMessage = payload.error;
      }
    } catch (err) {
      // ignore
    }
    throw new Error(errorMessage);
  }

  const payload = await response.json();
  if (payload.error || !payload.success) {
    throw new Error(payload.error || "Analysis failed");
  }

  // Fetch the updated frontend_data.json from the backend
  let dataUpdated = false;
  let fetchedData = null;
  try {
    console.log("[Background] Fetching updated data from /api/data");
    const dataResponse = await fetch("http://localhost:5001/api/data");
    if (dataResponse.ok) {
      const updatedData = await dataResponse.json();
      console.log("[Background] Successfully fetched updated data");
      dataUpdated = true;
      fetchedData = updatedData;

      // Store data in a module-level variable as fallback
      latestMarketData = updatedData;

      // Try to save to chrome storage (may fail in some contexts)
      try {
        if (self.chrome && self.chrome.storage && self.chrome.storage.local) {
          await self.chrome.storage.local.set({
            updatedAnalyticsData: updatedData,
            lastDataUpdate: new Date().toISOString(),
          });
          console.log("[Background] Updated data saved to chrome.storage");
        } else {
          console.warn(
            "[Background] chrome.storage not available, data stored in memory only"
          );
        }
      } catch (storageError) {
        console.warn(
          "[Background] Could not save to chrome.storage:",
          storageError
        );
      }
    } else {
      console.warn(
        "[Background] /api/data returned status:",
        dataResponse.status
      );
    }
  } catch (error) {
    console.warn("[Background] Could not fetch updated data:", error);
  }

  return {
    marketTitle: payload.marketTitle,
    dataUpdated: dataUpdated,
    analyticsData: fetchedData,
    stdout: payload.stdout,
    polymarketData: payload.polymarketData,
    marketUrl,
  };
}
