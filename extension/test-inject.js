// Test script to inject analysis directly into Polymarket page
// This script should be run in the Polymarket page console, not the extension

(async function testInject() {
  console.log("[Test] Starting direct injection test...");

  try {
    // Fetch the existing analysis data from the Flask server
    console.log("[Test] Fetching data from http://localhost:5001/api/data");
    const response = await fetch("http://localhost:5001/api/data");

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const analyticsData = await response.json();

    console.log("[Test] Fetched analytics data:", analyticsData);
    console.log("[Test] Entities:", analyticsData.entities.length);
    console.log("[Test] Timeline events:", analyticsData.timeline.length);

    // Get the content script to inject by sending a message
    // Find the extension ID from the page (it should be in the iframe src)
    const iframe = document.querySelector('iframe[src*="chrome-extension"]');
    if (!iframe) {
      console.error(
        "[Test] Could not find extension iframe. Extension may not be loaded."
      );
      return;
    }

    const extensionId = iframe.src.split("/")[2];
    console.log("[Test] Found extension ID:", extensionId);

    // Instead, let's just directly call the renderAnalysisData function
    // First, check if there's a container already
    const containerId = "__pma_analysis_container__";
    let container = document.getElementById(containerId);

    if (!container) {
      container = document.createElement("div");
      container.id = containerId;
      container.style.cssText = `
        margin-top: 24px;
        padding: 24px;
        background: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      `;
      document.body.appendChild(container);
    }

    // Render the analysis
    container.innerHTML = `
      <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <h2 style="font-size: 24px; font-weight: 700; margin-bottom: 24px; color: #111827;">
          Market Analysis: ${analyticsData.event.question}
        </h2>

        <!-- AI Summary -->
        <div style="background: #f9fafb; border-radius: 8px; padding: 20px; margin-bottom: 24px;">
          <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 12px; color: #374151;">
            AI Summary
          </h3>
          <p style="font-size: 14px; line-height: 1.6; color: #6b7280; margin-bottom: 12px;">
            ${analyticsData.summary.headline}
          </p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap;">
            <span style="background: #dbeafe; color: #1e40af; padding: 4px 12px; border-radius: 6px; font-size: 12px; font-weight: 500;">
              Confidence: ${analyticsData.summary.confidence}
            </span>
            ${analyticsData.summary.caveats
              .map(
                (caveat) => `
              <span style="background: #fef3c7; color: #92400e; padding: 4px 12px; border-radius: 6px; font-size: 12px;">
                ${caveat}
              </span>
            `
              )
              .join("")}
          </div>
        </div>

        <!-- Entities -->
        <div style="margin-bottom: 24px;">
          <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 16px; color: #374151;">
            Key Entities (${analyticsData.entities.length})
          </h3>
          <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px;">
            ${analyticsData.entities
              .map(
                (entity) => `
              <div style="background: #ffffff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px;">
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                  <h4 style="font-size: 14px; font-weight: 600; color: #111827; flex: 1;">${
                    entity.name
                  }</h4>
                  <span style="background: ${
                    entity.sentiment === "positive"
                      ? "#dcfce7"
                      : entity.sentiment === "negative"
                      ? "#fee2e2"
                      : "#f3f4f6"
                  }; 
                               color: ${
                                 entity.sentiment === "positive"
                                   ? "#166534"
                                   : entity.sentiment === "negative"
                                   ? "#991b1b"
                                   : "#6b7280"
                               }; 
                               padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 500;">
                    ${entity.sentiment}
                  </span>
                </div>
                <p style="font-size: 12px; color: #6b7280; margin-bottom: 8px;">${
                  entity.role
                }</p>
                <p style="font-size: 13px; color: #374151;">${
                  entity.recentHighlight
                }</p>
                <div style="margin-top: 8px; font-size: 12px; color: #9ca3af;">
                  ${entity.mentionCount} mentions
                  <span style="color: ${
                    entity.mentionTrend > 0
                      ? "#16a34a"
                      : entity.mentionTrend < 0
                      ? "#dc2626"
                      : "#6b7280"
                  };">
                    ${
                      entity.mentionTrend > 0
                        ? "↑"
                        : entity.mentionTrend < 0
                        ? "↓"
                        : "→"
                    } ${Math.abs(entity.mentionTrend)}
                  </span>
                </div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>

        <!-- Timeline -->
        <div>
          <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 16px; color: #374151;">
            Narrative Timeline (${analyticsData.timeline.length} events)
          </h3>
          <div style="border-left: 2px solid #e5e7eb; padding-left: 20px;">
            ${analyticsData.timeline
              .map(
                (event, idx) => `
              <div style="position: relative; margin-bottom: 20px; padding-bottom: 20px; ${
                idx < analyticsData.timeline.length - 1
                  ? "border-bottom: 1px solid #f3f4f6;"
                  : ""
              }">
                <div style="position: absolute; left: -27px; width: 12px; height: 12px; background: #3b82f6; border-radius: 50%; border: 3px solid white;"></div>
                <div style="background: #f9fafb; border-radius: 6px; padding: 12px;">
                  <div style="font-size: 12px; font-weight: 600; color: #6b7280; margin-bottom: 4px;">
                    ${event.source}${
                  event.timestamp
                    ? ` • ${new Date(event.timestamp).toLocaleDateString()}`
                    : ""
                }
                  </div>
                  <p style="font-size: 14px; line-height: 1.5; color: #374151;">
                    ${event.content}
                  </p>
                  ${
                    event.engagement
                      ? `<div style="font-size: 12px; color: #9ca3af; margin-top: 8px;">💬 ${event.engagement.toLocaleString()} engagements</div>`
                      : ""
                  }
                </div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      </div>
    `;

    console.log("[Test] ✅ Analysis injected successfully!");
  } catch (error) {
    console.error("[Test] ❌ Error:", error);
  }
})();
