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

  // Initialize chatbot after container is in DOM
  setTimeout(() => {
    initializeChatbot(data);
  }, 100);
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
      <div style="margin-bottom: 24px;">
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

      <!-- Analytics Chatbot Section -->
      <div style="margin-bottom: 24px;">
        <div id="analytics-chatbot-container" style="background: #24252a !important; border: 2px solid #3b82f6 !important; border-radius: 8px; display: flex !important; flex-direction: column; height: 600px; max-width: 100%; visibility: visible !important; opacity: 1 !important;">
          <div style="padding: 16px; border-bottom: 1px solid #2d2e33; display: flex; align-items: center; gap: 8px; background: #1e3a8a;">
            <span style="font-size: 20px;">✨</span>
            <h3 style="font-size: 16px; font-weight: 600; margin: 0; color: #ffffff;">
              Analytics Assistant
            </h3>
          </div>
          
          <div id="chatbot-messages" style="flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px;">
            <div style="background: #1a1b1f; border-radius: 8px; padding: 12px; max-width: 85%;">
              <p style="margin: 0; font-size: 14px; color: #c7c8cc; line-height: 1.5;">
                Hi! I'm your analytics assistant. I can help you understand the market data, summaries, and insights. Ask me anything about the predictions, entities, timeline, or market trends!
              </p>
            </div>
          </div>

          <div style="padding: 16px; border-top: 1px solid #2d2e33;">
            <div style="display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap;" id="suggested-questions">
              <button class="suggested-question-btn" style="background: #2d2e33; border: 1px solid #3d3e43; color: #c7c8cc; padding: 6px 12px; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.2s;" data-question="What's the main takeaway from this analysis?">
                What's the main takeaway?
              </button>
              <button class="suggested-question-btn" style="background: #2d2e33; border: 1px solid #3d3e43; color: #c7c8cc; padding: 6px 12px; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.2s;" data-question="Explain the current market trend">
                Explain market trend
              </button>
              <button class="suggested-question-btn" style="background: #2d2e33; border: 1px solid #3d3e43; color: #c7c8cc; padding: 6px 12px; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.2s;" data-question="Who are the key figures?">
                Who are key figures?
              </button>
              <button class="suggested-question-btn" style="background: #2d2e33; border: 1px solid #3d3e43; color: #c7c8cc; padding: 6px 12px; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.2s;" data-question="What are the risks or caveats?">
                What are the risks?
              </button>
            </div>
            <div style="display: flex; gap: 8px;">
              <input 
                type="text" 
                id="chatbot-input" 
                placeholder="Ask about the market data..." 
                style="flex: 1; background: #1a1b1f; border: 1px solid #2d2e33; color: #ffffff; padding: 10px 12px; border-radius: 6px; font-size: 14px; outline: none;"
              />
              <button 
                id="chatbot-send" 
                style="background: #3b82f6; color: white; border: none; padding: 10px 16px; border-radius: 6px; font-size: 14px; cursor: pointer; font-weight: 600;"
              >
                Send
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

// Initialize chatbot functionality
function initializeChatbot(data) {
  console.log("[Chatbot] Initializing with data:", data);
  
  const sendButton = document.getElementById("chatbot-send");
  const inputField = document.getElementById("chatbot-input");
  const messagesContainer = document.getElementById("chatbot-messages");
  const suggestedQuestions = document.querySelectorAll(".suggested-question-btn");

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

  // Store data for context
  window.polymarketAnalysisData = data;

  // Handle suggested questions
  suggestedQuestions.forEach(btn => {
    btn.addEventListener("mouseover", () => {
      btn.style.background = "#3d3e43";
      btn.style.borderColor = "#4d4e53";
    });
    btn.addEventListener("mouseout", () => {
      btn.style.background = "#2d2e33";
      btn.style.borderColor = "#3d3e43";
    });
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
    }
  }

  function addMessageToChat(content, role) {
    const messageDiv = document.createElement("div");
    messageDiv.style.cssText = `
      background: ${role === "user" ? "#3b82f6" : "#1a1b1f"};
      color: ${role === "user" ? "#ffffff" : "#c7c8cc"};
      border-radius: 8px;
      padding: 12px;
      max-width: 85%;
      align-self: ${role === "user" ? "flex-end" : "flex-start"};
      margin-left: ${role === "user" ? "auto" : "0"};
    `;
    
    const textElement = document.createElement("p");
    textElement.style.cssText = "margin: 0; font-size: 14px; line-height: 1.5; white-space: pre-wrap;";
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
    messageDiv.style.cssText = `
      background: #1a1b1f;
      border-radius: 8px;
      padding: 12px;
      max-width: 85%;
      align-self: flex-start;
    `;
    
    messageDiv.innerHTML = `
      <div style="display: flex; gap: 4px; align-items: center;">
        <span style="width: 8px; height: 8px; background: #6b7280; border-radius: 50%; animation: bounce 1.4s infinite ease-in-out;"></span>
        <span style="width: 8px; height: 8px; background: #6b7280; border-radius: 50%; animation: bounce 1.4s infinite ease-in-out; animation-delay: 0.16s;"></span>
        <span style="width: 8px; height: 8px; background: #6b7280; border-radius: 50%; animation: bounce 1.4s infinite ease-in-out; animation-delay: 0.32s;"></span>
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

  // Add bounce animation
  if (!document.getElementById("chatbot-animations")) {
    const style = document.createElement("style");
    style.id = "chatbot-animations";
    style.textContent = `
      @keyframes bounce {
        0%, 80%, 100% { transform: scale(0); }
        40% { transform: scale(1); }
      }
    `;
    document.head.appendChild(style);
  }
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
