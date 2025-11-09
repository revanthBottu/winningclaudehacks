// contentScript.js
// Listens for clicks on Polymarket market elements and injects an overlay iframe
(function () {
  const OVERLAY_ID = "__pma_extension_overlay__";

  function extractMarketIdFromUrl(rawUrl) {
    if (!rawUrl) return null;
    try {
      const url = new URL(rawUrl, location.href);
      const segments = url.pathname.split("/").filter(Boolean);
      if (!segments.length) return null;

      const keywords = ["markets", "market", "event"];
      const keywordIdx = segments.findIndex((segment) =>
        keywords.includes(segment)
      );
      if (keywordIdx >= 0 && segments.length > keywordIdx + 1) {
        return segments[keywordIdx + 1];
      }

      return segments[segments.length - 1];
    } catch (error) {
      console.warn(
        "[PMA ext] Failed to parse market id from url",
        rawUrl,
        error
      );
      return null;
    }
  }

  function findMarketMetadata(el) {
    let marketUrl;
    let marketId = null;

    const anchor = el.closest && el.closest("a");
    if (anchor && anchor.href) {
      marketUrl = anchor.href;
      marketId = extractMarketIdFromUrl(marketUrl);
    }

    if (!marketUrl) {
      marketUrl = window.location.href;
      marketId = extractMarketIdFromUrl(marketUrl);
    }

    // Try data attributes for id if we still do not have one
    if (!marketId) {
      for (let node = el; node; node = node.parentElement) {
        if (!node || node === document.body) break;
        if (node.dataset && (node.dataset.marketId || node.dataset.id)) {
          marketId = node.dataset.marketId || node.dataset.id;
          break;
        }
      }
    }

    if (!marketUrl) return null;

    return { marketId, marketUrl };
  }

  function removeOverlay() {
    const existing = document.getElementById(OVERLAY_ID);
    if (existing) existing.remove();
  }

  function createOverlay(metadata) {
    const { marketId, marketUrl } = metadata;
    removeOverlay();

    const iframe = document.createElement("iframe");
    iframe.id = OVERLAY_ID;
    const params = new URLSearchParams();
    if (marketId) params.set("market", marketId);
    if (marketUrl) params.set("marketUrl", marketUrl);
    iframe.src = chrome.runtime.getURL("panel.html") + "?" + params.toString();
    iframe.style.position = "fixed";
    iframe.style.right = "20px";
    iframe.style.bottom = "20px";
    iframe.style.width = "420px";
    iframe.style.height = "640px";
    iframe.style.zIndex = 2147483647; // very top
    iframe.style.border = "1px solid rgba(0,0,0,0.12)";
    iframe.style.borderRadius = "8px";
    iframe.style.boxShadow = "0 10px 30px rgba(0,0,0,0.25)";
    iframe.style.background = "white";

    // Small close handler via postMessage
    window.addEventListener("message", (ev) => {
      if (ev && ev.data === "pma-close-panel") removeOverlay();
    });

    document.body.appendChild(iframe);
  }

  document.addEventListener(
    "click",
    function (ev) {
      try {
        const target = ev.target;
        console.debug("[PMA ext] click detected on page", target);
        const metadata = findMarketMetadata(target);
        console.debug("[PMA ext] market metadata:", metadata);
        if (metadata && metadata.marketUrl) {
          ev.preventDefault();
          ev.stopPropagation();
          createOverlay(metadata);
        }
      } catch (e) {
        // ignore
        console.error("contentScript error", e);
      }
    },
    true
  );

  // Remove overlay when navigating SPA-style and on route changes
  window.addEventListener("popstate", removeOverlay);
  window.addEventListener("hashchange", removeOverlay);

  // Listen for messages from iframe to get page URL
  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type === "GET_PAGE_URL") {
      sendResponse({ url: window.location.href });
    }
  });
})();
