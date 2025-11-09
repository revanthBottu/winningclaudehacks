// background.js - simple service worker placeholder for manifest v3
// Currently unused but required by manifest. Keeps the extension alive for potential messaging.
chrome.runtime.onInstalled.addListener(() => {
  console.log('PMA extension installed');
});
