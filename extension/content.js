// Content script that runs on Polymarket pages
// Extracts market data and sends it to the background script

console.log("[Polymarket Extractor] Content script loaded");

/**
 * Extract market data from the Polymarket page
 */
function extractPolymarketData() {
  const marketData = {
    extractedAt: new Date().toISOString(),
    url: window.location.href,
    marketId: null,
    question: null,
    description: null,
    category: null,
    endDate: null,
    outcomes: [],
    volume: null,
    liquidity: null,
    metadata: {},
  };

  try {
    // Extract market ID from URL
    const urlMatch = window.location.pathname.match(/\/event\/([^\/]+)/);
    if (urlMatch) {
      marketData.marketId = urlMatch[1];
    }

    // Extract question/title - try multiple selectors
    const questionSelectors = [
      'h1[class*="title"]',
      'h1[class*="question"]',
      "h1",
      '[data-testid="event-title"]',
      '[class*="EventTitle"]',
    ];

    for (const selector of questionSelectors) {
      const element = document.querySelector(selector);
      if (element && element.textContent.trim()) {
        marketData.question = element.textContent.trim();
        break;
      }
    }

    // Extract description
    const descriptionSelectors = [
      '[class*="description"]',
      '[class*="Description"]',
      'p[class*="event"]',
      '[data-testid="event-description"]',
    ];

    for (const selector of descriptionSelectors) {
      const element = document.querySelector(selector);
      if (
        element &&
        element.textContent.trim() &&
        element.textContent.length > 50
      ) {
        marketData.description = element.textContent.trim();
        break;
      }
    }

    // Extract category/tags
    const categoryElements = document.querySelectorAll(
      '[class*="tag"], [class*="category"], [class*="Topic"]'
    );
    if (categoryElements.length > 0) {
      marketData.category = Array.from(categoryElements)
        .map((el) => el.textContent.trim())
        .filter((text) => text.length > 0)
        .join(", ");
    }

    // Extract outcomes (Yes/No probabilities)
    const outcomeElements = document.querySelectorAll(
      '[class*="outcome"], [class*="Outcome"], [class*="option"]'
    );
    outcomeElements.forEach((element) => {
      const outcomeText = element.textContent;
      const probabilityMatch = outcomeText.match(/(\d+(?:\.\d+)?)[¢%]/);
      const nameElement = element.querySelector(
        '[class*="name"], [class*="label"]'
      );

      if (probabilityMatch) {
        const outcome = {
          name: nameElement
            ? nameElement.textContent.trim()
            : outcomeText.split(/[¢%]/)[0].trim(),
          probability: parseFloat(probabilityMatch[1]),
          price: null,
        };

        // Try to extract price if available
        const priceMatch = outcomeText.match(/(\d+(?:\.\d+)?)[¢]/);
        if (priceMatch) {
          outcome.price = parseFloat(priceMatch[1]) / 100; // Convert cents to dollars
        }

        marketData.outcomes.push(outcome);
      }
    });

    // If we didn't find outcomes, try alternative approach
    if (marketData.outcomes.length === 0) {
      // Look for probability displays
      const probElements = document.querySelectorAll(
        '[class*="probability"], [class*="Probability"], [class*="percent"]'
      );
      probElements.forEach((element, index) => {
        const text = element.textContent;
        const match = text.match(/(\d+(?:\.\d+)?)/);
        if (match) {
          marketData.outcomes.push({
            name: index === 0 ? "Yes" : "No",
            probability: parseFloat(match[1]),
            price: null,
          });
        }
      });
    }

    // Extract volume
    const volumeSelectors = [
      '[class*="volume"]',
      '[class*="Volume"]',
      '[data-testid="market-volume"]',
    ];

    for (const selector of volumeSelectors) {
      const element = document.querySelector(selector);
      if (element) {
        const volumeText = element.textContent;
        const volumeMatch = volumeText.match(/\$?([\d,]+(?:\.\d+)?)[KMB]?/i);
        if (volumeMatch) {
          let volume = parseFloat(volumeMatch[1].replace(/,/g, ""));
          const suffix = volumeText.match(/[KMB]/i);
          if (suffix) {
            const multipliers = { K: 1000, M: 1000000, B: 1000000000 };
            volume *= multipliers[suffix[0].toUpperCase()] || 1;
          }
          marketData.volume = volume;
          break;
        }
      }
    }

    // Extract end date
    const dateSelectors = [
      '[class*="endDate"]',
      '[class*="deadline"]',
      '[class*="closes"]',
      "time[datetime]",
      '[data-testid="end-date"]',
    ];

    for (const selector of dateSelectors) {
      const element = document.querySelector(selector);
      if (element) {
        const datetime =
          element.getAttribute("datetime") || element.textContent;
        if (datetime) {
          marketData.endDate = datetime.trim();
          break;
        }
      }
    }

    // Extract liquidity
    const liquiditySelectors = [
      '[class*="liquidity"]',
      '[class*="Liquidity"]',
      '[data-testid="liquidity"]',
    ];

    for (const selector of liquiditySelectors) {
      const element = document.querySelector(selector);
      if (element) {
        const liquidityText = element.textContent;
        const liquidityMatch = liquidityText.match(
          /\$?([\d,]+(?:\.\d+)?)[KMB]?/i
        );
        if (liquidityMatch) {
          let liquidity = parseFloat(liquidityMatch[1].replace(/,/g, ""));
          const suffix = liquidityText.match(/[KMB]/i);
          if (suffix) {
            const multipliers = { K: 1000, M: 1000000, B: 1000000000 };
            liquidity *= multipliers[suffix[0].toUpperCase()] || 1;
          }
          marketData.liquidity = liquidity;
          break;
        }
      }
    }

    // Try to extract any additional metadata from meta tags
    const metaTags = document.querySelectorAll(
      'meta[property^="og:"], meta[name^="twitter:"]'
    );
    metaTags.forEach((tag) => {
      const property = tag.getAttribute("property") || tag.getAttribute("name");
      const content = tag.getAttribute("content");
      if (property && content) {
        marketData.metadata[property] = content;
      }
    });

    console.log("[Polymarket Extractor] Extracted data:", marketData);
    return marketData;
  } catch (error) {
    console.error("[Polymarket Extractor] Error extracting data:", error);
    marketData.error = error.message;
    return marketData;
  }
}

/**
 * Send extracted data to the background script
 */
function sendMarketData() {
  const data = extractPolymarketData();

  chrome.runtime.sendMessage(
    {
      type: "POLYMARKET_DATA_EXTRACTED",
      data: data,
    },
    (response) => {
      if (chrome.runtime.lastError) {
        console.error(
          "[Polymarket Extractor] Error sending message:",
          chrome.runtime.lastError
        );
      } else {
        console.log("[Polymarket Extractor] Data sent successfully:", response);
      }
    }
  );
}

// Extract data when page loads
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => {
    setTimeout(sendMarketData, 2000); // Wait 2 seconds for dynamic content
  });
} else {
  setTimeout(sendMarketData, 2000);
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "EXTRACT_DATA") {
    const data = extractPolymarketData();
    sendResponse({ success: true, data: data });
  }
  if (request.type === "GET_PAGE_URL") {
    sendResponse({ url: window.location.href });
  }
  return true;
});

// Monitor for URL changes (for SPAs)
let lastUrl = location.href;
new MutationObserver(() => {
  const currentUrl = location.href;
  if (currentUrl !== lastUrl) {
    lastUrl = currentUrl;
    if (currentUrl.includes("/event/")) {
      console.log("[Polymarket Extractor] URL changed, re-extracting data");
      setTimeout(sendMarketData, 2000);
    }
  }
}).observe(document, { subtree: true, childList: true });
