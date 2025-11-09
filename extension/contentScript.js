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

  ensureStylesInjected();

  // Create and attempt to place the analysis container
  const container = createAnalysisContainer(data);
  console.log("[ContentScript] Container created:", container);

  const placed = tryPlaceContainer(container);
  console.log("[ContentScript] Initial placement success:", placed);

  if (!placed) {
    console.log("[ContentScript] Placement deferred; retrying...");
    schedulePlacementRetry(container, 0);
  }
}

function schedulePlacementRetry(container, attempt) {
  if (!container || container.isConnected) {
    return;
  }

  if (attempt > 8) {
    console.warn("[ContentScript] Placement retries exhausted; using fallback");
    document.body.appendChild(container);
    return;
  }

  setTimeout(() => {
    if (container.isConnected) {
      return;
    }

    const placed = tryPlaceContainer(container);
    console.log(`[ContentScript] Retry #${attempt + 1} placement success:`, placed);

    if (!placed) {
      schedulePlacementRetry(container, attempt + 1);
    }
  }, 400);
}

function createAnalysisContainer(data) {
  const container = document.createElement("div");
  container.id = "polymarket-analysis-container";
  container.className = "pm-ai-analysis";
  container.innerHTML = renderAnalysisData(data);
  return container;
}

function renderAnalysisData(data) {
  const { entities = [], timeline = [], summary = {} } = data;

  const safeEntities = entities.slice(0, 9);
  const safeTimeline = timeline.slice(0, 12);

  const summaryItems = [
    { label: "Market Snapshot", value: summary.marketSnapshot },
    { label: "Key Figures", value: summary.keyFiguresNarrative },
    { label: "News Narrative", value: summary.newsNarrative },
    { label: "Inference", value: summary.inference },
  ].filter((item) => Boolean(item.value));

  const escapeHtml = (value) => {
    if (value == null) {
      return "";
    }
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  };

  const formatDate = (value) => {
    if (!value) {
      return "";
    }
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) {
      return escapeHtml(value);
    }
    return date.toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  return `
    <article class="pm-ai-analysis-card">
      <header class="pm-ai-analysis-header">
        <div>
          <p class="pm-ai-analysis-label">AI-Powered Market Analysis</p>
          <h2 class="pm-ai-analysis-title">${escapeHtml(summary.headline || "Market insights")}</h2>
        </div>
        <div class="pm-ai-analysis-meta">
          ${summary.generatedAt ? `<span>Updated ${escapeHtml(formatDate(summary.generatedAt))}</span>` : ""}
          ${summary.confidence ? `<span class="pm-ai-confidence">Confidence: <strong>${escapeHtml(summary.confidence)}</strong></span>` : ""}
        </div>
      </header>

      <details class="pm-ai-section" open>
        <summary>
          <span>Key Entities (${safeEntities.length})</span>
          <span class="pm-ai-chevron" aria-hidden="true"></span>
        </summary>
        <div class="pm-ai-section-body">
          ${safeEntities.length
            ? `<div class="pm-ai-entity-grid">
                ${safeEntities
                  .map((entity) => {
                    const trend = Number(entity.mentionTrend || 0);
                    const trendText = trend === 0 ? "" : `${trend > 0 ? "↑" : "↓"} ${Math.abs(trend)}`;
                    const sentiment = (entity.sentiment || "neutral").toLowerCase();
                    return `
                      <div class="pm-ai-entity-card">
                        <div class="pm-ai-entity-header">
                          <h3>${escapeHtml(entity.name || "Unknown entity")}</h3>
                          <span class="pm-ai-tag pm-ai-tag-${sentiment}">${escapeHtml(entity.sentiment || "neutral")}</span>
                        </div>
                        ${entity.role ? `<p class="pm-ai-entity-role">${escapeHtml(entity.role)}</p>` : ""}
                        ${entity.recentHighlight ? `<p class="pm-ai-entity-highlight">${escapeHtml(entity.recentHighlight)}</p>` : ""}
                        <div class="pm-ai-entity-footer">
                          <span>${escapeHtml(entity.mentionCount ?? "–")} mentions</span>
                          ${trendText ? `<span class="pm-ai-entity-trend ${trend > 0 ? "pm-ai-trend-up" : "pm-ai-trend-down"}">${escapeHtml(trendText)}</span>` : ""}
                        </div>
                      </div>
                    `;
                  })
                  .join("")}
              </div>`
            : `<p class="pm-ai-empty">No entity insights available yet.</p>`}
        </div>
      </details>

      <details class="pm-ai-section" open>
        <summary>
          <span>Event Timeline (${safeTimeline.length})</span>
          <span class="pm-ai-chevron" aria-hidden="true"></span>
        </summary>
        <div class="pm-ai-section-body">
          ${safeTimeline.length
            ? `<ol class="pm-ai-timeline">
                ${safeTimeline
                  .map((event) => `
                    <li class="pm-ai-timeline-item">
                      <div class="pm-ai-timeline-meta">
                        <span class="pm-ai-timeline-date">${escapeHtml(formatDate(event.timestamp))}</span>
                        ${event.source ? `<span class="pm-ai-tag pm-ai-tag-source">${escapeHtml(event.source)}</span>` : ""}
                      </div>
                      ${event.title ? `<h4>${escapeHtml(event.title)}</h4>` : ""}
                      ${event.content ? `<p>${escapeHtml(event.content)}</p>` : ""}
                      ${event.engagement ? `<p class="pm-ai-engagement">Engagement: ${escapeHtml(Number(event.engagement).toLocaleString())}</p>` : ""}
                      ${event.url ? `<a class="pm-ai-link" href="${escapeHtml(event.url)}" target="_blank" rel="noopener">Open source ↗</a>` : ""}
                    </li>
                  `)
                  .join("")}
              </ol>`
            : `<p class="pm-ai-empty">Timeline events will appear once new coverage is detected.</p>`}
        </div>
      </details>

      <details class="pm-ai-section" open>
        <summary>
          <span>AI Summary</span>
          <span class="pm-ai-chevron" aria-hidden="true"></span>
        </summary>
        <div class="pm-ai-section-body pm-ai-summary">
          ${summaryItems.length
            ? summaryItems
                .map(
                  (item) => `
                    <section class="pm-ai-summary-block">
                      <h3>${escapeHtml(item.label)}</h3>
                      <p>${escapeHtml(item.value)}</p>
                    </section>
                  `
                )
                .join("")
            : `<p class="pm-ai-empty">Fresh summary will appear after analysis completes.</p>`}

          ${summary.caveats && summary.caveats.length
            ? `<section class="pm-ai-summary-block">
                 <h3>Key Caveats</h3>
                 <ul>
                   ${summary.caveats
                     .map((caveat) => `<li>${escapeHtml(caveat)}</li>`)
                     .join("")}
                 </ul>
               </section>`
            : ""}
        </div>
      </details>
    </article>
  `;
}

// Add Summarize button for analysis
function addTestButton() {
  const button = document.createElement("button");
  button.id = "polymarket-test-inject-button";
  button.textContent = "Summarize";
  button.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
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

  document.body.appendChild(button);
  console.log("[ContentScript] Test button added");
}

// Add test button when page loads
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", addTestButton);
} else {
  addTestButton();
}

console.log("[ContentScript] Setup complete");

function ensureStylesInjected() {
  if (document.getElementById("pm-ai-analysis-styles")) {
    return;
  }

  const style = document.createElement("style");
  style.id = "pm-ai-analysis-styles";
  style.textContent = `
    .pm-ai-analysis {
      --pm-ai-surface: #1e2b3b;
      --pm-ai-surface-elevated: #242f42;
      --pm-ai-border: rgba(61, 82, 102, 0.45);
      --pm-ai-border-soft: rgba(61, 82, 102, 0.25);
      --pm-ai-text-primary: #f2f2f2;
      --pm-ai-text-muted: rgba(242, 242, 242, 0.7);
      --pm-ai-text-meta: rgba(242, 242, 242, 0.55);
      --pm-ai-heading: rgba(242, 242, 242, 0.88);
      --pm-ai-accent: #4f8cff;
      --pm-ai-accent-soft: rgba(79, 140, 255, 0.18);
      --pm-ai-positive: #20c997;
      --pm-ai-positive-soft: rgba(32, 201, 151, 0.14);
      --pm-ai-negative: #f87171;
      --pm-ai-negative-soft: rgba(248, 113, 113, 0.18);
      --pm-ai-neutral: #94a3b8;
      --pm-ai-neutral-soft: rgba(148, 163, 184, 0.18);
      --pm-ai-radius: 16px;
      background: var(--pm-ai-surface);
      border: 1px solid var(--pm-ai-border);
      border-radius: var(--pm-ai-radius);
      margin: 24px 0;
      padding: 20px;
      color: var(--pm-ai-text-primary);
      font-family: inherit;
    }

    .pm-ai-analysis-card {
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .pm-ai-analysis-header {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 16px;
      border-bottom: 1px solid var(--pm-ai-border-soft);
      padding-bottom: 16px;
    }

    .pm-ai-analysis-label {
      text-transform: uppercase;
      letter-spacing: 0.08em;
      font-size: 11px;
      color: var(--pm-ai-text-meta);
      margin: 0;
    }

    .pm-ai-analysis-title {
      margin: 4px 0 0;
      font-size: 20px;
      font-weight: 600;
      color: var(--pm-ai-heading);
    }

    .pm-ai-analysis-meta {
      display: flex;
      gap: 12px;
      align-items: center;
      font-size: 12px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-analysis-meta strong {
      color: var(--pm-ai-accent);
      font-weight: 600;
    }

    .pm-ai-section {
      border-radius: calc(var(--pm-ai-radius) - 4px);
      background: var(--pm-ai-surface-elevated);
      border: 1px solid var(--pm-ai-border-soft);
      overflow: hidden;
      transition: border-color 0.2s ease, background 0.2s ease;
    }

    .pm-ai-section + .pm-ai-section {
      margin-top: 12px;
    }

    .pm-ai-section summary {
      cursor: pointer;
      list-style: none;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 16px 20px;
      font-weight: 600;
      font-size: 15px;
      color: var(--pm-ai-heading);
    }

    .pm-ai-section summary::-webkit-details-marker {
      display: none;
    }

    .pm-ai-section[open] {
      border-color: var(--pm-ai-border);
    }

    .pm-ai-section[open] .pm-ai-section-body {
      border-top: 1px solid var(--pm-ai-border-soft);
    }

    .pm-ai-section-body {
      padding: 16px 20px 20px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      color: var(--pm-ai-text-muted);
    }

    .pm-ai-chevron {
      width: 14px;
      height: 14px;
      border-right: 2px solid currentColor;
      border-bottom: 2px solid currentColor;
      transform: rotate(45deg);
      transition: transform 0.2s ease;
    }

    .pm-ai-section[open] .pm-ai-chevron {
      transform: rotate(-135deg);
    }

    .pm-ai-entity-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
      gap: 16px;
    }

    .pm-ai-entity-card {
      background: var(--pm-ai-surface-elevated);
      background: color-mix(in srgb, var(--pm-ai-surface-elevated) 92%, #000 8%);
      border: 1px solid var(--pm-ai-border-soft);
      border-radius: 10px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .pm-ai-entity-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }

    .pm-ai-entity-header h3 {
      margin: 0;
      font-size: 15px;
      font-weight: 600;
      color: var(--pm-ai-heading);
    }

    .pm-ai-tag {
      font-size: 11px;
      font-weight: 600;
      padding: 4px 8px;
      border-radius: 999px;
      text-transform: capitalize;
      background: var(--pm-ai-accent-soft);
      color: var(--pm-ai-accent);
      white-space: nowrap;
    }

    .pm-ai-tag-positive {
      background: var(--pm-ai-positive-soft);
      color: var(--pm-ai-positive);
    }

    .pm-ai-tag-negative {
      background: var(--pm-ai-negative-soft);
      color: var(--pm-ai-negative);
    }

    .pm-ai-tag-neutral {
      background: var(--pm-ai-neutral-soft);
      color: var(--pm-ai-neutral);
    }

    .pm-ai-tag-source {
      background: var(--pm-ai-accent-soft);
      color: var(--pm-ai-accent);
      color: color-mix(in srgb, var(--pm-ai-accent) 75%, white 25%);
    }

    .pm-ai-entity-role {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-entity-highlight {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-muted);
    }

    .pm-ai-entity-footer {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-entity-trend {
      font-weight: 600;
    }

    .pm-ai-trend-up {
      color: var(--pm-ai-positive);
    }

    .pm-ai-trend-down {
      color: var(--pm-ai-negative);
    }

    .pm-ai-timeline {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    .pm-ai-timeline-item {
      border-left: 2px solid var(--pm-ai-accent-soft);
      padding-left: 16px;
      position: relative;
    }

    .pm-ai-timeline-item::before {
      content: "";
      position: absolute;
      left: -7px;
      top: 6px;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--pm-ai-accent);
      box-shadow: 0 0 0 3px var(--pm-ai-accent-soft);
    }

    .pm-ai-timeline-meta {
      display: flex;
      gap: 12px;
      align-items: center;
      font-size: 12px;
      color: var(--pm-ai-text-meta);
      margin-bottom: 6px;
    }

    .pm-ai-timeline-item h4 {
      margin: 0 0 6px;
      font-size: 14px;
      font-weight: 600;
      color: var(--pm-ai-heading);
    }

    .pm-ai-timeline-item p {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-muted);
    }

    .pm-ai-engagement {
      font-size: 12px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-link {
      display: inline-flex;
      gap: 6px;
      align-items: center;
      font-size: 12px;
      color: var(--pm-ai-accent);
      color: color-mix(in srgb, var(--pm-ai-accent) 70%, white 30%);
      text-decoration: none;
      margin-top: 8px;
    }

    .pm-ai-link:hover {
      text-decoration: underline;
    }

    .pm-ai-summary {
      gap: 20px;
    }

    .pm-ai-summary-block {
      display: flex;
      flex-direction: column;
      gap: 6px;
      background: var(--pm-ai-surface-elevated);
      background: color-mix(in srgb, var(--pm-ai-surface-elevated) 90%, #000 10%);
      border-radius: 10px;
      padding: 14px;
      border: 1px solid var(--pm-ai-border-soft);
    }

    .pm-ai-summary-block h3 {
      margin: 0;
      font-size: 14px;
      color: var(--pm-ai-text-meta);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    .pm-ai-summary-block p,
    .pm-ai-summary-block li {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-muted);
      line-height: 1.55;
    }

    .pm-ai-summary-block ul {
      padding-left: 18px;
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .pm-ai-empty {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-meta);
    }

    @media (max-width: 768px) {
      .pm-ai-analysis {
        margin: 20px 0;
        padding: 16px;
      }

      .pm-ai-analysis-header {
        flex-direction: column;
        align-items: flex-start;
      }

      .pm-ai-entity-grid {
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      }
    }
  `;

  document.head.appendChild(style);
}

function matchWrapperStyles(container, referenceElement) {
  if (!container || !referenceElement) {
    return;
  }

  try {
    const computed = window.getComputedStyle(referenceElement);
    const supportsColorMix =
      typeof CSS !== "undefined" && typeof CSS.supports === "function" &&
      CSS.supports("color-mix(in srgb, red 50%, blue 50%)");

    const background = computed.backgroundColor;
    if (background && background !== "rgba(0, 0, 0, 0)" && background !== "transparent") {
      container.style.setProperty("--pm-ai-surface", background);
      container.style.setProperty("--pm-ai-surface-elevated", background);
      if (supportsColorMix) {
        container.style.setProperty(
          "--pm-ai-surface-elevated",
          `color-mix(in srgb, ${background} 92%, #000 8%)`
        );
      }
    }

    const color = computed.color;
    if (color) {
      container.style.setProperty("--pm-ai-text-primary", color);
      container.style.setProperty("--pm-ai-text-muted", color);
      container.style.setProperty("--pm-ai-text-meta", color);
      container.style.setProperty("--pm-ai-heading", color);
      if (supportsColorMix) {
        container.style.setProperty(
          "--pm-ai-text-muted",
          `color-mix(in srgb, ${color} 70%, #000 30%)`
        );
        container.style.setProperty(
          "--pm-ai-text-meta",
          `color-mix(in srgb, ${color} 55%, #000 45%)`
        );
        container.style.setProperty(
          "--pm-ai-heading",
          `color-mix(in srgb, ${color} 85%, #fff 15%)`
        );
      }
    }

    const borderColor = computed.borderTopColor;
    if (borderColor && borderColor !== "rgba(0, 0, 0, 0)" && borderColor !== "transparent") {
      container.style.setProperty("--pm-ai-border", borderColor);
      container.style.setProperty("--pm-ai-border-soft", borderColor);
    }

    const fontFamily = computed.fontFamily;
    if (fontFamily) {
      container.style.fontFamily = fontFamily;
    }

    const borderRadius = computed.borderRadius;
    if (borderRadius && borderRadius !== "0px") {
      container.style.setProperty("--pm-ai-radius", borderRadius);
    }
  } catch (error) {
    console.warn("[ContentScript] Unable to mirror host styles:", error);
  }
}

function tryPlaceContainer(container) {
  const rulesInfo = findRulesSection();
  const commentsSection = findCommentsSection();

  if (rulesInfo) {
    const { heading, wrapper } = rulesInfo;
    const candidateParent = wrapper?.parentElement || heading?.parentElement || null;
    const styleSource = wrapper || heading;

    if (styleSource) {
      matchWrapperStyles(container, styleSource);
    }

    if (commentsSection && candidateParent && candidateParent.contains(commentsSection)) {
      candidateParent.insertBefore(container, commentsSection);
      return true;
    }

    if (wrapper && wrapper.parentElement) {
      wrapper.parentElement.insertBefore(container, wrapper);
      return true;
    }

    if (heading && heading.parentElement) {
      heading.parentElement.insertBefore(container, heading);
      return true;
    }
  }

  const mainContent = document.querySelector("main");
  if (mainContent && mainContent.parentNode) {
    matchWrapperStyles(container, mainContent);
    mainContent.parentNode.insertBefore(container, mainContent.nextSibling);
    return true;
  }

  if (document.body.contains(container)) {
    return true;
  }

  return false;
}

function findRulesSection() {
  const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
  const rulesHeading = headings.find((el) => el.textContent?.trim().toLowerCase() === "rules");

  if (!rulesHeading) {
    return null;
  }

  const wrapperCandidate = rulesHeading.closest('[data-testid="event-rules"], section, article, div');
  const wrapper = wrapperCandidate && wrapperCandidate !== rulesHeading ? wrapperCandidate : rulesHeading.parentElement;

  return { heading: rulesHeading, wrapper };
}

function findCommentsSection() {
  const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
  const commentsHeading = headings.find((el) =>
    el.textContent?.trim().toLowerCase().startsWith("comments")
  );

  if (commentsHeading) {
    return commentsHeading.closest('section, article, div') || commentsHeading.parentElement;
  }

  const commentTextarea = document.querySelector('textarea[placeholder*="comment" i]');
  if (commentTextarea) {
    return commentTextarea.closest('section, article, div');
  }

  return null;
}
