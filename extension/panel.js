// panel.js - runs inside the panel iframe (chrome-extension://.../extension/panel.html)
(function () {
  function getQueryParam(name) {
    const p = new URLSearchParams(location.search);
    return p.get(name);
  }

  const market = getQueryParam("market");
  const marketUrl = getQueryParam("marketUrl");
  const status = document.getElementById("status");
  const marketInfo = document.getElementById("marketInfo");
  const openApp = document.getElementById("openApp");
  const closeBtn = document.getElementById("closeBtn");
  const generateBtn = document.getElementById("generateBtn");
  const generateStatus = document.getElementById("generateStatus");
  const appFrame = document.getElementById("appFrame");

  // Use the bundled app from extension instead of localhost
  const appUrl = chrome.runtime.getURL("app/index.html");

  closeBtn.addEventListener("click", () => {
    // Tell parent page to remove overlay
    try {
      parent.postMessage("pma-close-panel", "*");
    } catch (e) {}
  });

  function refreshAppView() {
    if (appFrame) {
      appFrame.src = appUrl + "?ts=" + Date.now();
    }
  }

  // Load the bundled app in the iframe with cache busting
  if (appFrame) {
    appFrame.src = appUrl + "?ts=" + Date.now();
  }
  if (openApp) {
    openApp.href = appUrl;
    openApp.textContent = "Open in new tab";
  }

  function setGenerateStatus(message, isError = false) {
    if (!generateStatus) return;
    generateStatus.textContent = message || "";
    generateStatus.style.color = isError ? "#b91c1c" : "#374151";
  }

  // Show market info if available
  if (marketInfo && (market || marketUrl)) {
    marketInfo.style.display = "block";
    marketInfo.innerHTML = "";
    if (market) {
      const idLine = document.createElement("div");
      idLine.textContent = "Market: " + market;
      marketInfo.appendChild(idLine);
    }
    if (marketUrl) {
      const urlLine = document.createElement("div");
      urlLine.textContent = marketUrl;
      marketInfo.appendChild(urlLine);
    }
  }

  if (generateBtn) {
    if (!marketUrl) {
      generateBtn.disabled = true;
      setGenerateStatus("No Polymarket URL detected on this page.", true);
    }

    generateBtn.addEventListener("click", () => {
      if (!marketUrl) {
        setGenerateStatus(
          "Unable to determine Polymarket URL for this market.",
          true
        );
        return;
      }

      generateBtn.disabled = true;
      generateBtn.textContent = "Generating...";
      setGenerateStatus(
        "Running full analysis pipeline. This may take up to a minute."
      );

      chrome.runtime.sendMessage(
        { type: "RUN_ANALYSIS", marketUrl },
        (response) => {
          const runtimeError = chrome.runtime.lastError;
          generateBtn.disabled = false;
          generateBtn.textContent = "Generate Analysis";

          if (runtimeError) {
            setGenerateStatus(
              runtimeError.message || "Extension runtime error.",
              true
            );
            return;
          }

          if (!response || !response.success) {
            const message =
              response && response.error
                ? response.error
                : "Failed to run analysis.";
            setGenerateStatus(message, true);
            return;
          }

          const completedTitle = response.marketTitle || "selected market";
          setGenerateStatus(
            `Analysis complete for "${completedTitle}". Refreshing dashboard...`
          );
          if (status) {
            status.textContent = `Last generated at ${new Date().toLocaleTimeString()}`;
          }
          refreshAppView();
        }
      );
    });
  }

  // Listen for messages from parent (not used right now)
  window.addEventListener("message", (ev) => {
    // reserved for future use
  });
})();
