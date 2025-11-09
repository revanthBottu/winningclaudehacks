// panel.js - runs inside the panel iframe (chrome-extension://.../extension/panel.html)
(function () {
  function getQueryParam(name) {
    const p = new URLSearchParams(location.search);
    return p.get(name);
  }

  const market = getQueryParam('market');
  const status = document.getElementById('status');
  const marketInfo = document.getElementById('marketInfo');
  const openApp = document.getElementById('openApp');
  const closeBtn = document.getElementById('closeBtn');

  closeBtn.addEventListener('click', () => {
    // Tell parent page to remove overlay
    try { parent.postMessage('pma-close-panel', '*'); } catch (e) {}
  });

  if (!market) {
    status.textContent = 'No market id found.';
  } else {
    status.textContent = 'Market: ' + market;
    marketInfo.style.display = 'block';
    marketInfo.textContent = 'Showing summary for market id: ' + market;

    // Prefer a production build inside the extension (extension/app/index.html) so the popup works
    // without a running dev server. If not present, fall back to the local dev server at 5000.
    const prodUrl = chrome.runtime.getURL('extension/app/index.html') + '?market=' + encodeURIComponent(market);
    const devUrl = 'http://localhost:5000/?market=' + encodeURIComponent(market);
    const appFrame = document.getElementById('appFrame');

    // Try to load the local production build first. If it doesn't load within a short timeout,
    // fall back to the dev server. This allows development with the dev server and a packaged
    // extension for distribution.
    let used = 'none';

    function loadDev() {
      if (used === 'dev') return;
      used = 'dev';
      appFrame.src = devUrl;
      openApp.href = devUrl;
      openApp.textContent = 'Open analytics (dev server)';
    }

    function loadProd() {
      if (used === 'prod') return;
      used = 'prod';
      appFrame.src = prodUrl;
      openApp.href = prodUrl;
      openApp.textContent = 'Open analytics (extension build)';
    }

    // First attempt to load production build inside extension
    loadProd();

    // If production build does not load within 1500ms, fall back to dev server
    const fallbackTimer = setTimeout(() => {
      if (used !== 'prod') loadDev();
    }, 1500);

    // If iframe successfully loads production build, clear fallback
    appFrame.addEventListener('load', () => {
      // When loaded, check whether the src starts with chrome-extension:// (prod)
      if (appFrame.src && appFrame.src.startsWith('chrome-extension://')) {
        clearTimeout(fallbackTimer);
        used = 'prod';
        // keep prod
      }
    });
  }

  // Listen for messages from parent (not used right now)
  window.addEventListener('message', (ev) => {
    // reserved for future use
  });

})();
