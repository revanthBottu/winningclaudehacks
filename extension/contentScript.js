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
  } else {
    // Initialize chatbot after container is in DOM
    setTimeout(() => {
      initializeChatbot(data);
    }, 100);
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
    } else {
      // Initialize chatbot after successful placement
      setTimeout(() => {
        initializeChatbot(window.polymarketAnalysisData || {});
      }, 100);
    }
  }, 400);
}

function createAnalysisContainer(data) {
  const container = document.createElement("div");
  container.id = "polymarket-analysis-container";
  container.className = "pm-ai-analysis";
  container.innerHTML = renderAnalysisData(data);
  
  // Store data globally for chatbot
  window.polymarketAnalysisData = data;
  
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
    <div class="pm-ai-analysis-inner">
      <!-- Header Section -->
      <div class="pm-ai-header">
        <div class="pm-ai-header-left">
          <span class="pm-ai-header-label">AI-Powered Market Analysis</span>
        </div>
        <div class="pm-ai-header-right">
          ${summary.generatedAt ? `<span class="pm-ai-header-meta">Updated ${escapeHtml(formatDate(summary.generatedAt))}</span>` : ""}
          ${summary.confidence ? `<span class="pm-ai-header-meta">Confidence: <strong>${escapeHtml(summary.confidence)}</strong></span>` : ""}
        </div>
      </div>

      <!-- Key Entities Section -->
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

      <!-- Event Timeline Section -->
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

      <!-- AI Summary Section -->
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

      <!-- Analytics Assistant Section -->
      <details class="pm-ai-section" open>
        <summary>
          <span>Analytics Assistant</span>
          <span class="pm-ai-chevron" aria-hidden="true"></span>
        </summary>
        <div class="pm-ai-section-body">
          <div id="analytics-chatbot-container" class="pm-ai-chatbot">
            <div id="chatbot-messages" class="pm-ai-chatbot-messages">
              <div class="pm-ai-message pm-ai-message-assistant">
                <p>Hi! I'm your analytics assistant. I can help you understand the market data, summaries, and insights. Ask me anything about the predictions, entities, timeline, or market trends!</p>
              </div>
            </div>

            <div class="pm-ai-chatbot-input-area">
              <div class="pm-ai-suggested-questions" id="suggested-questions">
                <button class="pm-ai-suggested-btn" data-question="What's the main takeaway from this analysis?">
                  What's the main takeaway?
                </button>
                <button class="pm-ai-suggested-btn" data-question="Explain the current market trend">
                  Explain market trend
                </button>
                <button class="pm-ai-suggested-btn" data-question="Who are the key figures?">
                  Who are key figures?
                </button>
                <button class="pm-ai-suggested-btn" data-question="What are the risks or caveats?">
                  What are the risks?
                </button>
              </div>
              <div class="pm-ai-chatbot-controls">
                <input 
                  type="text" 
                  id="chatbot-input" 
                  placeholder="Ask about the market data..." 
                  class="pm-ai-chatbot-input"
                />
                <button id="chatbot-send" class="pm-ai-chatbot-send">
                  Send
                </button>
              </div>
            </div>
          </div>
        </div>
      </details>
    </div>
  `;
}

function ensureStylesInjected() {
  if (document.getElementById("pm-ai-analysis-styles")) {
    return;
  }

  const style = document.createElement("style");
  style.id = "pm-ai-analysis-styles";
  style.textContent = `
    .pm-ai-analysis {
      --pm-ai-surface: #1d2b3a;
      --pm-ai-surface-elevated: #243447;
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
      --pm-ai-radius: 12px;
      
      background: var(--pm-ai-surface);
      border: 1px solid var(--pm-ai-border);
      border-radius: var(--pm-ai-radius);
      margin: 24px 0;
      padding: 0;
      color: var(--pm-ai-text-primary);
      font-family: "Open Sauce One", sans-serif;
    }

    .pm-ai-analysis-inner {
      display: flex;
      flex-direction: column;
      gap: 0;
    }

    .pm-ai-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      padding: 20px 24px;
      border-bottom: 1px solid var(--pm-ai-border-soft);
      gap: 16px;
      flex-wrap: wrap;
    }

    .pm-ai-header-left {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .pm-ai-header-label {
      font-size: 13px;
      font-weight: 600;
      color: var(--pm-ai-heading);
    }

    .pm-ai-header-right {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 4px;
      font-size: 12px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-header-meta {
      font-size: 12px;
      color: var(--pm-ai-text-meta);
    }

    .pm-ai-header-meta strong {
      color: var(--pm-ai-accent);
      text-transform: capitalize;
      font-weight: 600;
    }

    .pm-ai-section {
      border-radius: 0;
      background: transparent;
      border: none;
      border-bottom: 1px solid var(--pm-ai-border-soft);
      overflow: hidden;
      transition: background 0.2s ease;
      margin: 8px 0;
    }

    .pm-ai-section:last-child {
      border-bottom: none;
      margin-bottom: 0;
    }

    .pm-ai-section:first-of-type {
      margin-top: 0;
    }

    .pm-ai-section summary {
      cursor: pointer;
      list-style: none;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 20px 24px;
      font-weight: 600;
      font-size: 15px;
      color: var(--pm-ai-heading);
      transition: background 0.15s ease;
    }

    .pm-ai-section summary:hover {
      background: rgba(255, 255, 255, 0.02);
    }

    .pm-ai-section summary::-webkit-details-marker {
      display: none;
    }

    .pm-ai-section[open] .pm-ai-section-body {
      border-top: 1px solid var(--pm-ai-border-soft);
    }

    .pm-ai-section-body {
      padding: 20px 24px 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      color: var(--pm-ai-text-muted);
    }

    .pm-ai-chevron {
      width: 12px;
      height: 12px;
      border-right: 2px solid currentColor;
      border-bottom: 2px solid currentColor;
      transform: rotate(45deg);
      transition: transform 0.2s ease;
      opacity: 0.6;
    }

    .pm-ai-section[open] .pm-ai-chevron {
      transform: rotate(-135deg);
    }

    .pm-ai-entity-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }

    .pm-ai-entity-card {
      background: var(--pm-ai-surface-elevated);
      background: var(--pm-ai-surface-elevated);
      border: 1px solid var(--pm-ai-border-soft);
      border-radius: 10px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: border-color 0.2s ease;
    }

    .pm-ai-entity-card:hover {
      border-color: var(--pm-ai-border);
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
      padding-top: 8px;
      border-top: 1px solid var(--pm-ai-border-soft);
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
      line-height: 1.5;
    }

    .pm-ai-engagement {
      font-size: 12px;
      color: var(--pm-ai-text-meta);
      margin-top: 6px !important;
    }

    .pm-ai-link {
      display: inline-flex;
      gap: 6px;
      align-items: center;
      font-size: 12px;
      color: var(--pm-ai-accent);
      text-decoration: none;
      margin-top: 8px;
    }

    .pm-ai-link:hover {
      text-decoration: underline;
    }

    .pm-ai-summary {
      gap: 16px;
    }

    .pm-ai-summary-block {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .pm-ai-summary-block h3 {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-meta);
      text-transform: uppercase;
      letter-spacing: 0.04em;
      font-weight: 600;
    }

    .pm-ai-summary-block p,
    .pm-ai-summary-block li {
      margin: 0;
      font-size: 14px;
      color: var(--pm-ai-text-muted);
      line-height: 1.6;
    }

    .pm-ai-summary-block ul {
      padding-left: 18px;
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .pm-ai-confidence-badge {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid var(--pm-ai-border-soft);
      font-size: 13px;
      color: var(--pm-ai-text-meta);
      display: none; /* Hidden since confidence is in header now */
    }

    .pm-ai-confidence-badge strong {
      color: var(--pm-ai-accent);
      text-transform: capitalize;
    }

    .pm-ai-empty {
      margin: 0;
      font-size: 13px;
      color: var(--pm-ai-text-meta);
      font-style: italic;
    }

    /* Chatbot Styles */
    .pm-ai-chatbot {
      display: flex;
      flex-direction: column;
      background: var(--pm-ai-surface-elevated);
      border-radius: 8px;
      border: 1px solid var(--pm-ai-border-soft);
      overflow: hidden;
    }

    .pm-ai-chatbot-messages {
      max-height: 400px;
      min-height: 200px;
      overflow-y: auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .pm-ai-message {
      border-radius: 8px;
      padding: 12px;
      max-width: 85%;
    }

    .pm-ai-message-assistant {
      background: rgba(255, 255, 255, 0.03);
      align-self: flex-start;
    }

    .pm-ai-message-user {
      background: var(--pm-ai-accent);
      color: #ffffff;
      align-self: flex-end;
      margin-left: auto;
    }

    .pm-ai-message p {
      margin: 0;
      font-size: 14px;
      line-height: 1.5;
      white-space: pre-wrap;
    }

    .pm-ai-chatbot-input-area {
      padding: 16px;
      border-top: 1px solid var(--pm-ai-border-soft);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .pm-ai-suggested-questions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    .pm-ai-suggested-btn {
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--pm-ai-border-soft);
      color: var(--pm-ai-text-muted);
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.2s;
      font-family: inherit;
    }

    .pm-ai-suggested-btn:hover {
      background: rgba(255, 255, 255, 0.08);
      border-color: var(--pm-ai-border);
    }

    .pm-ai-chatbot-controls {
      display: flex;
      gap: 8px;
    }

    .pm-ai-chatbot-input {
      flex: 1;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid var(--pm-ai-border-soft);
      color: var(--pm-ai-text-primary);
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 14px;
      outline: none;
      font-family: inherit;
      transition: border-color 0.2s ease;
    }

    .pm-ai-chatbot-input:focus {
      border-color: var(--pm-ai-accent);
    }

    .pm-ai-chatbot-send {
      background: var(--pm-ai-accent);
      color: white;
      border: none;
      padding: 10px 16px;
      border-radius: 6px;
      font-size: 14px;
      cursor: pointer;
      font-weight: 600;
      font-family: inherit;
      transition: opacity 0.2s ease;
    }

    .pm-ai-chatbot-send:hover {
      opacity: 0.9;
    }

    .pm-ai-chatbot-send:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }

    @keyframes bounce {
      0%, 80%, 100% { transform: scale(0); }
      40% { transform: scale(1); }
    }

    .pm-ai-loading-dot {
      width: 8px;
      height: 8px;
      background: var(--pm-ai-text-meta);
      border-radius: 50%;
      animation: bounce 1.4s infinite ease-in-out;
    }

    .pm-ai-loading-dot:nth-child(2) {
      animation-delay: 0.16s;
    }

    .pm-ai-loading-dot:nth-child(3) {
      animation-delay: 0.32s;
    }

    @media (max-width: 768px) {
      .pm-ai-analysis {
        margin: 20px 0;
      }

      .pm-ai-header {
        flex-direction: column;
        align-items: flex-start;
      }

      .pm-ai-header-right {
        align-items: flex-start;
      }

      .pm-ai-section summary,
      .pm-ai-section-body {
        padding: 16px 20px;
      }

      .pm-ai-entity-grid {
        grid-template-columns: 1fr;
      }
    }
  `;

  document.head.appendChild(style);
}

function tryPlaceContainer(container) {
  // Find Market Context section
  const marketContextSection = findMarketContextSection();
  const rulesSection = findRulesSection();

  if (marketContextSection && rulesSection) {
    const parent = marketContextSection.parentElement;
    
    if (parent && parent.contains(rulesSection)) {
      parent.insertBefore(container, rulesSection);
      console.log("[ContentScript] Placed between Market Context and Rules");
      return true;
    }
  }

  // Fallback to placing before Rules if Market Context not found
  if (rulesSection && rulesSection.parentElement) {
    rulesSection.parentElement.insertBefore(container, rulesSection);
    console.log("[ContentScript] Placed before Rules");
    return true;
  }

  // Final fallback
  const mainContent = document.querySelector("main");
  if (mainContent && mainContent.parentNode) {
    mainContent.parentNode.insertBefore(container, mainContent.nextSibling);
    console.log("[ContentScript] Placed after main");
    return true;
  }

  return false;
}

function findMarketContextSection() {
  const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
  const contextHeading = headings.find((el) => 
    el.textContent?.trim().toLowerCase() === "market context"
  );

  if (!contextHeading) {
    return null;
  }

  return contextHeading.closest('section, article, div') || contextHeading.parentElement;
}

function findRulesSection() {
  const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
  const rulesHeading = headings.find((el) => 
    el.textContent?.trim().toLowerCase() === "rules"
  );

  if (!rulesHeading) {
    return null;
  }

  return rulesHeading.closest('section, article, div') || rulesHeading.parentElement;
}

// Initialize chatbot functionality
function initializeChatbot(data) {
  console.log("[Chatbot] Initializing with data:", data);
  
  const sendButton = document.getElementById("chatbot-send");
  const inputField = document.getElementById("chatbot-input");
  const messagesContainer = document.getElementById("chatbot-messages");
  const suggestedQuestions = document.querySelectorAll(".pm-ai-suggested-btn");

  console.log("[Chatbot] Found elements:", {
    sendButton: !!sendButton,
    inputField: !!inputField,
    messagesContainer: !!messagesContainer,
    suggestedQuestions: suggestedQuestions.length
  });

  if (!sendButton || !inputField || !messagesContainer) {
    console.error("[Chatbot] Missing required elements!");
    return;
  }

  // Handle suggested questions
  suggestedQuestions.forEach(btn => {
    btn.addEventListener("click", () => {
      const question = btn.getAttribute("data-question");
      inputField.value = question;
      sendMessage();
    });
  });

  // Handle send button
  sendButton.addEventListener("click", sendMessage);
  
  // Handle Enter key
  inputField.addEventListener("keypress", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  async function sendMessage() {
    const message = inputField.value.trim();
    if (!message) return;

    // Add user message to chat
    addMessageToChat(message, "user");
    inputField.value = "";
    
    // Hide suggested questions after first message
    const suggestedQuestionsContainer = document.getElementById("suggested-questions");
    if (suggestedQuestionsContainer) {
      suggestedQuestionsContainer.style.display = "none";
    }

    // Disable send button
    sendButton.disabled = true;

    // Show loading indicator
    const loadingId = addLoadingMessage();

    try {
      // Prepare context data
      const contextData = {
        entities: data.entities?.map(e => ({
          name: e.name,
          role: e.role,
          mentionCount: e.mentionCount,
          sentiment: e.sentiment,
          highlight: e.recentHighlight
        })) || [],
        summary: data.summary || {},
        timeline: data.timeline?.slice(0, 5) || []
      };

      // Call backend Claude API
      const response = await fetch("http://localhost:5001/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: message,
          context: contextData
        }),
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status}`);
      }

      const result = await response.json();
      
      // Remove loading indicator
      removeLoadingMessage(loadingId);
      
      // Add assistant response
      addMessageToChat(result.response, "assistant");

    } catch (error) {
      console.error("[Chatbot] Error:", error);
      removeLoadingMessage(loadingId);
      addMessageToChat("Sorry, I encountered an error processing your question. Please try again.", "assistant");
    } finally {
      sendButton.disabled = false;
    }
  }

  function addMessageToChat(content, role) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `pm-ai-message pm-ai-message-${role}`;
    
    const textElement = document.createElement("p");
    textElement.textContent = content;
    
    messageDiv.appendChild(textElement);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  function addLoadingMessage() {
    const loadingId = "loading-" + Date.now();
    const messageDiv = document.createElement("div");
    messageDiv.id = loadingId;
    messageDiv.className = "pm-ai-message pm-ai-message-assistant";
    
    messageDiv.innerHTML = `
      <div style="display: flex; gap: 4px; align-items: center;">
        <span class="pm-ai-loading-dot"></span>
        <span class="pm-ai-loading-dot"></span>
        <span class="pm-ai-loading-dot"></span>
      </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    return loadingId;
  }

  function removeLoadingMessage(loadingId) {
    const loadingElement = document.getElementById(loadingId);
    if (loadingElement) {
      loadingElement.remove();
    }
  }
}

// Add Summarize button for analysis
function addTestButton() {
  const button = document.createElement("button");
  button.id = "polymarket-test-inject-button";
  button.textContent = "Summarize with PolySight";
  button.style.cssText = `
    z-index: 10000;
    background: #2c9cdb;
    color: white;
    border: none;
    padding: 12px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    font-family: "Open Sauce One", sans-serif;
    margin-top: 16px;
    width: 100%;
  `;

  button.addEventListener("mouseover", () => {
    button.style.background = "#2563eb";
  });

  button.addEventListener("mouseout", () => {
    button.style.background = "#2c9cdb";
  });

  button.addEventListener("click", async () => {
    console.log("[Summarize Button] Starting analysis...");
    button.textContent = "Analyzing market...";
    button.disabled = true;

    try {
      const marketUrl = window.location.href;
      console.log("[Summarize Button] Market URL:", marketUrl);

      button.textContent = "Fetching data sources...";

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

      button.textContent = "Processing insights...";

      const dataResponse = await fetch("http://localhost:5001/api/data");
      const data = await dataResponse.json();
      console.log("[Summarize Button] Data received:", data);

      injectAnalysis(data);
      button.textContent = "✓ Analysis Complete!";

      setTimeout(() => {
        button.textContent = "Summarize with PolySight";
        button.disabled = false;
      }, 3000);
    } catch (error) {
      console.error("[Summarize Button] Error:", error);
      button.textContent = `✗ Error: ${error.message}`;
      button.style.background = "#2c9cdb";

      setTimeout(() => {
        button.textContent = "Summarize with PolySight";
        button.style.background = "#2c9cdb";
        button.disabled = false;
      }, 4000);
    }
  });

  const tradeWidget = document.querySelector("#trade-widget > div");
  if (tradeWidget) {
    tradeWidget.insertBefore(button, tradeWidget.childNodes[tradeWidget.childNodes.length - 2]);
    console.log("[ContentScript] Test button added to trade widget");
  }
}

// Add test button when page loads
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", addTestButton);
} else {
  addTestButton();
}

console.log("[ContentScript] Setup complete");
