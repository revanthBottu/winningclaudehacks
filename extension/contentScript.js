// contentScript.js
// Listens for clicks on Polymarket market elements and injects an overlay iframe
(function () {
  const OVERLAY_ID = '__pma_extension_overlay__';

  function findMarketIdFromElement(el) {
    // Look for an anchor with /markets/ in the href
    let a = el.closest && el.closest('a');
    if (a && a.href) {
      try {
        const url = new URL(a.href);
        // Polymarket market URL patterns often include /markets/<id> or /market/
        const segments = url.pathname.split('/').filter(Boolean);
        const idx = segments.findIndex((s) => s === 'markets' || s === 'market');
        if (idx >= 0 && segments.length > idx + 1) {
          return segments[idx + 1];
        }
      } catch (e) {
        // ignore
      }
    }

    // Try data attributes commonly used for IDs
    for (let node = el; node; node = node.parentElement) {
      if (!node || node === document.body) break;
      if (node.dataset && (node.dataset.marketId || node.dataset.id)) {
        return node.dataset.marketId || node.dataset.id;
      }
    }

    return null;
  }

  function removeOverlay() {
    const existing = document.getElementById(OVERLAY_ID);
    if (existing) existing.remove();
  }

  function createOverlay(marketId, sourceRect) {
    removeOverlay();

    const iframe = document.createElement('iframe');
    iframe.id = OVERLAY_ID;
    iframe.src = chrome.runtime.getURL('extension/panel.html') + '?market=' + encodeURIComponent(marketId);
    iframe.style.position = 'fixed';
    iframe.style.right = '20px';
    iframe.style.bottom = '20px';
    iframe.style.width = '420px';
    iframe.style.height = '640px';
    iframe.style.zIndex = 2147483647; // very top
    iframe.style.border = '1px solid rgba(0,0,0,0.12)';
    iframe.style.borderRadius = '8px';
    iframe.style.boxShadow = '0 10px 30px rgba(0,0,0,0.25)';
    iframe.style.background = 'white';

    // Small close handler via postMessage
    window.addEventListener('message', (ev) => {
      if (ev && ev.data === 'pma-close-panel') removeOverlay();
    });

    document.body.appendChild(iframe);
  }

  document.addEventListener('click', function (ev) {
    try {
      const target = ev.target;
      console.debug('[PMA ext] click detected on page', target);
      const marketId = findMarketIdFromElement(target);
      console.debug('[PMA ext] found market id:', marketId);
      if (marketId) {
        ev.preventDefault();
        ev.stopPropagation();
        createOverlay(marketId);
      }
    } catch (e) {
      // ignore
      console.error('contentScript error', e);
    }
  }, true);

  // Remove overlay when navigating SPA-style and on route changes
  window.addEventListener('popstate', removeOverlay);
  window.addEventListener('hashchange', removeOverlay);

})();
