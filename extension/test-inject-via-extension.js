// Test script - Send message to extension to inject analysis
// Run this in the Polymarket page console

(function testInjectViaExtension() {
  console.log("[Test] Sending TEST_INJECT message to extension...");

  // First, verify the extension is loaded
  if (typeof chrome === "undefined" || !chrome.runtime) {
    console.error(
      "[Test] ❌ Chrome extension API not available. Are you on a Polymarket page?"
    );
    return;
  }

  // Send message to extension to inject the current data
  chrome.runtime.sendMessage(
    {
      type: "TEST_INJECT_REQUEST",
    },
    (response) => {
      if (chrome.runtime.lastError) {
        console.error("[Test] ❌ Error:", chrome.runtime.lastError.message);
      } else if (response && response.success) {
        console.log("[Test] ✅ Extension responded:", response);
      } else {
        console.error("[Test] ❌ Extension returned error:", response);
      }
    }
  );
})();
