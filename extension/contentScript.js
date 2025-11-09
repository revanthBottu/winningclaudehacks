console.log("[ContentScript] Loaded on Polymarket page");

// Listen for messages from background script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log("[ContentScript] Received message:", request);

  if (request.action === "INJECT_ANALYSIS") {
    console.log("[ContentScript] Injecting analysis data...");
    injectAnalysis(request.data);
    sendResponse({ success: true });
  }

  return true;
});

function injectAnalysis(data) {
  console.log("[ContentScript] Starting injection with data:", data);

  // Remove existing container if present
  const existing = document.getElementById("polymarket-analysis-container");
  if (existing) {
    console.log("[ContentScript] Removing existing container");
    existing.remove();
  }

  // Create and inject the analysis container
  const container = createAnalysisContainer(data);
  console.log("[ContentScript] Container created:", container);
  console.log(
    "[ContentScript] Container innerHTML length:",
    container.innerHTML.length
  );

  // Find the main content area and insert AFTER it (not inside it)
  const mainContent = document.querySelector("main");

  console.log("[ContentScript] Target element:", mainContent);
  console.log("[ContentScript] Target element tag:", mainContent?.tagName);

  if (mainContent && mainContent.parentNode) {
    // Insert after the main element as a sibling
    mainContent.parentNode.insertBefore(container, mainContent.nextSibling);
    console.log("[ContentScript] Container inserted after main element");
  } else {
    // Fallback: append to body
    document.body.appendChild(container);
    console.log("[ContentScript] Container appended to body (fallback)");
  }

  console.log("[ContentScript] Container appended. Checking if in DOM...");
  const checkInDom = document.getElementById("polymarket-analysis-container");
  console.log("[ContentScript] Container in DOM:", !!checkInDom);
  if (checkInDom) {
    console.log(
      "[ContentScript] Container offsetHeight:",
      checkInDom.offsetHeight
    );
    console.log(
      "[ContentScript] Container offsetWidth:",
      checkInDom.offsetWidth
    );
  }
}

function createAnalysisContainer(data) {
  const container = document.createElement("div");
  container.id = "polymarket-analysis-container";
  container.style.cssText = `
    background: #1a1b1f !important;
    color: #ffffff !important;
    padding: 24px !important;
    margin: 24px 0 !important;
    border-radius: 12px !important;
    border: 1px solid #2d2e33 !important;
    max-width: 100% !important;
    position: relative !important;
    z-index: 1 !important;
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  `;

  container.innerHTML = renderAnalysisData(data);
  return container;
}

function renderAnalysisData(data) {
  const { entities = [], timeline = [], summary = {} } = data;

  return `
    <div style="max-width: 1200px; margin: 0 auto;">
      <h2 style="font-size: 24px; font-weight: 700; margin-bottom: 24px; color: #ffffff;">
        AI-Powered Market Analysis
      </h2>
      
      <!-- Entities Section -->
      <div style="margin-bottom: 32px;">
        <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 16px; color: #ffffff;">
          Key Entities (${entities.length})
        </h3>
        <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px;">
          ${entities
            .map(
              (entity) => `
            <div style="background: #24252a; border: 1px solid #2d2e33; border-radius: 8px; padding: 16px;">
              <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                <div style="font-weight: 600; font-size: 16px; color: #ffffff;">
                  ${entity.name}
                </div>
                <span style="background: ${
                  entity.sentiment === "positive"
                    ? "#064e3b"
                    : entity.sentiment === "negative"
                    ? "#7f1d1d"
                    : "#374151"
                }; color: ${
                entity.sentiment === "positive"
                  ? "#6ee7b7"
                  : entity.sentiment === "negative"
                  ? "#fca5a5"
                  : "#9ca3af"
              }; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 500;">
                  ${entity.sentiment}
                </span>
              </div>
              <div style="font-size: 13px; color: #9ca3af; margin-bottom: 10px;">
                ${entity.role}
              </div>
              <div style="font-size: 14px; color: #c7c8cc; margin-bottom: 12px;">
                ${entity.recentHighlight}
              </div>
              <div style="font-size: 13px; color: #6b7280;">
                ${entity.mentionCount} mentions
                ${
                  entity.mentionTrend !== 0
                    ? `
                  <span style="color: ${
                    entity.mentionTrend > 0 ? "#22c55e" : "#ef4444"
                  };">
                    ${entity.mentionTrend > 0 ? "↑" : "↓"} ${Math.abs(
                        entity.mentionTrend
                      )}
                  </span>
                `
                    : ""
                }
              </div>
            </div>
          `
            )
            .join("")}
        </div>
      </div>
      
      <!-- Timeline Section -->
      <div style="margin-bottom: 32px;">
        <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 16px; color: #ffffff;">
          Event Timeline (${timeline.length} events)
        </h3>
        <div style="position: relative; padding-left: 32px;">
          <div style="position: absolute; left: 7px; top: 0; bottom: 0; width: 2px; background: #2d2e33;"></div>
          ${timeline
            .map(
              (event, index) => `
            <div style="position: relative; margin-bottom: 24px; ${
              index === timeline.length - 1 ? "margin-bottom: 0;" : ""
            }">
              <div style="position: absolute; left: -28px; top: 4px; width: 12px; height: 12px; border-radius: 50%; background: #3b82f6; border: 2px solid #1a1b1f;"></div>
              <div style="background: #24252a; border: 1px solid #2d2e33; border-radius: 8px; padding: 16px;">
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                  <div style="font-size: 14px; color: #c7c8cc;">
                    ${new Date(event.timestamp).toLocaleDateString("en-US", {
                      month: "short",
                      day: "numeric",
                      year: "numeric",
                    })}
                  </div>
                  <span style="background: #3b82f6; color: #ffffff; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 500;">
                    ${event.source}
                  </span>
                </div>
                <div style="font-size: 14px; color: #ffffff; line-height: 1.5; margin-bottom: 8px;">
                  <strong>${event.title || ""}</strong>
                </div>
                <div style="font-size: 14px; color: #c7c8cc; line-height: 1.5;">
                  ${event.content}
                </div>
                ${
                  event.engagement
                    ? `
                  <div style="font-size: 13px; color: #6b7280; margin-top: 10px;">
                    💬 ${event.engagement.toLocaleString()} engagements
                  </div>
                `
                    : ""
                }
              </div>
            </div>
          `
            )
            .join("")}
        </div>
      </div>
      
      <!-- AI Summary Section -->
      <div style="background: #24252a; border: 1px solid #2d2e33; border-radius: 8px; padding: 20px;">
        <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 16px; color: #ffffff;">
          AI Summary
        </h3>
        <div style="font-size: 14px; color: #ffffff; line-height: 1.6; margin-bottom: 16px;">
          ${summary.inference || summary.headline || "No summary available"}
        </div>
        ${
          summary.caveats && summary.caveats.length > 0
            ? `
          <div style="margin-bottom: 16px;">
            <div style="font-weight: 600; font-size: 14px; margin-bottom: 8px; color: #ffffff;">
              Important Caveats:
            </div>
            <ul style="margin: 0; padding-left: 24px; font-size: 14px; color: #c7c8cc;">
              ${summary.caveats
                .map(
                  (caveat) => `
                <li style="margin-bottom: 4px;">${caveat}</li>
              `
                )
                .join("")}
            </ul>
          </div>
        `
            : ""
        }
        <div style="margin-top: 16px; padding-top: 16px; border-top: 1px solid #2d2e33; display: flex; gap: 12px; align-items: center;">
          <span style="font-size: 14px; color: #c7c8cc;">
            Confidence: <span style="font-weight: 600; color: #3b82f6;">${
              summary.confidence || "Unknown"
            }</span>
          </span>
        </div>
      </div>
    </div>
  `;
}

// Add Summarize button for analysis
function addTestButton() {
  const button = document.createElement("button");
  button.id = "polymarket-test-inject-button";
  button.textContent = "Summarize";
  button.style.cssText = `
    z-index: 10000;
    background: #3b82f6;
    color: white;
    border: none;
    padding: 12px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    margin-top: 2rem;
  `;

  button.addEventListener("mouseover", () => {
    button.style.background = "#2563eb";
  });

  button.addEventListener("mouseout", () => {
    button.style.background = "#3b82f6";
  });

  button.addEventListener("click", async () => {
    console.log("[Summarize Button] Starting analysis...");
    button.textContent = "Analyzing market...";
    button.disabled = true;

    try {
      // Get current page URL
      const marketUrl = window.location.href;
      console.log("[Summarize Button] Market URL:", marketUrl);
      
      // Update button to show progress
      button.textContent = "Fetching data sources...";

      // Call Flask /api/analyze endpoint to generate fresh analysis
      const analyzeResponse = await fetch("http://localhost:5001/api/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: marketUrl }),
      });

      if (!analyzeResponse.ok) {
        throw new Error(`Analysis failed: ${analyzeResponse.status}`);
      }

      const analyzeResult = await analyzeResponse.json();
      console.log("[Summarize Button] Analysis complete:", analyzeResult);
      
      // Update button to show we're processing
      button.textContent = "Processing insights...";

      // Fetch the generated data
      const dataResponse = await fetch("http://localhost:5001/api/data");
      const data = await dataResponse.json();
      console.log("[Summarize Button] Data received:", data);

      injectAnalysis(data);
      button.textContent = "✓ Analysis Complete!";

      setTimeout(() => {
        button.textContent = "Summarize";
        button.disabled = false;
      }, 3000);
    } catch (error) {
      console.error("[Summarize Button] Error:", error);
      button.textContent = `✗ Error: ${error.message}`;
      button.style.background = "#ef4444";

      setTimeout(() => {
        button.textContent = "Summarize";
        button.style.background = "#3b82f6";
        button.disabled = false;
      }, 4000);
    }
  });

  // document.body.appendChild(button);
  document.querySelector("#trade-widget > div").insertBefore(button, document.querySelector("#trade-widget > div").childNodes[document.querySelector("#trade-widget > div").childNodes.length - 2]);
  console.log("[ContentScript] Test button added to ", document.querySelector("#trade-widget > div"));
}

// Add test button when page loads
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", addTestButton);
} else {
  addTestButton();
}

console.log("[ContentScript] Setup complete");
