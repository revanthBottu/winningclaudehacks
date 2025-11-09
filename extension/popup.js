// Popup script for the Polymarket extension

let currentMarketData = null;

// Initialize popup
document.addEventListener('DOMContentLoaded', async () => {
  checkCurrentPage();
  loadLatestData();
  setupEventListeners();
});

/**
 * Check if we're on a Polymarket page
 */
async function checkCurrentPage() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const pageStatus = document.getElementById('page-status');
    
    if (tab.url && tab.url.includes('polymarket.com')) {
      if (tab.url.includes('/event/')) {
        pageStatus.textContent = '✓ Polymarket Market Page';
        pageStatus.style.color = '#4CAF50';
        document.getElementById('extract-btn').disabled = false;
      } else {
        pageStatus.textContent = 'Navigate to a market page';
        pageStatus.style.color = '#FF9800';
        document.getElementById('extract-btn').disabled = true;
      }
    } else {
      pageStatus.textContent = 'Not on Polymarket';
      pageStatus.style.color = '#f44336';
      document.getElementById('extract-btn').disabled = true;
    }
  } catch (error) {
    console.error('Error checking page:', error);
    showError('Error checking current page');
  }
}

/**
 * Load the latest extracted data from storage
 */
async function loadLatestData() {
  try {
    const result = await chrome.storage.local.get(['latestMarketData', 'lastUpdate']);
    
    if (result.latestMarketData) {
      currentMarketData = result.latestMarketData;
      displayMarketData(currentMarketData);
      document.getElementById('send-btn').style.display = 'block';
      document.getElementById('view-data-btn').style.display = 'block';
      
      // Clear badge
      chrome.runtime.sendMessage({ type: 'CLEAR_BADGE' });
    }
  } catch (error) {
    console.error('Error loading data:', error);
  }
}

/**
 * Display market data in the popup
 */
function displayMarketData(data) {
  const marketDataDiv = document.getElementById('market-data');
  const marketContent = document.getElementById('market-content');
  
  if (!data || !data.question) {
    marketDataDiv.style.display = 'none';
    return;
  }

  let html = `<p><strong>Question:</strong> ${data.question}</p>`;
  
  if (data.category) {
    html += `<p><strong>Category:</strong> ${data.category}</p>`;
  }
  
  if (data.outcomes && data.outcomes.length > 0) {
    html += `<p><strong>Outcomes:</strong></p>`;
    data.outcomes.forEach(outcome => {
      html += `<p style="margin-left: 15px;">• ${outcome.name}: ${outcome.probability.toFixed(1)}%</p>`;
    });
  }
  
  if (data.volume) {
    html += `<p><strong>Volume:</strong> $${data.volume.toLocaleString()}</p>`;
  }
  
  if (data.endDate) {
    html += `<p><strong>End Date:</strong> ${new Date(data.endDate).toLocaleDateString()}</p>`;
  }
  
  marketContent.innerHTML = html;
  marketDataDiv.style.display = 'block';
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
  // Test analysis button
  document.getElementById('test-analysis-btn').addEventListener('click', async () => {
    const urlInput = document.getElementById('market-url-input');
    const url = urlInput.value.trim();
    
    if (!url) {
      showError('Please enter a Polymarket URL');
      return;
    }
    
    if (!url.includes('polymarket.com')) {
      showError('Please enter a valid Polymarket URL');
      return;
    }
    
    try {
      showLoading('Running analysis...');
      document.getElementById('test-analysis-btn').disabled = true;
      
      const response = await chrome.runtime.sendMessage({
        type: 'RUN_ANALYSIS',
        marketUrl: url
      });
      
      if (response && response.success) {
        showSuccess(`Analysis complete for "${response.marketTitle}"! Check your dashboard at localhost:5173`);
        if (response.polymarketData) {
          displayMarketData(response.polymarketData);
        }
      } else {
        showError(response?.error || 'Analysis failed');
      }
    } catch (error) {
      console.error('Analysis error:', error);
      showError(error.message || 'Failed to run analysis');
    } finally {
      document.getElementById('test-analysis-btn').disabled = false;
    }
  });

  // Extract data button
  document.getElementById('extract-btn').addEventListener('click', async () => {
    try {
      showLoading('Extracting data...');
      
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      const response = await chrome.tabs.sendMessage(tab.id, { type: 'EXTRACT_DATA' });
      
      if (response && response.success) {
        currentMarketData = response.data;
        displayMarketData(currentMarketData);
        showSuccess('Market data extracted successfully!');
        document.getElementById('send-btn').style.display = 'block';
        document.getElementById('view-data-btn').style.display = 'block';
      } else {
        showError('Failed to extract data');
      }
    } catch (error) {
      console.error('Error extracting data:', error);
      showError('Error: ' + error.message);
    }
  });

  // Send to dashboard button
  document.getElementById('send-btn').addEventListener('click', async () => {
    try {
      showLoading('Sending to dashboard...');
      
      const response = await chrome.runtime.sendMessage({ 
        type: 'SEND_TO_DASHBOARD',
        data: currentMarketData 
      });
      
      if (response && response.success) {
        showSuccess('Data sent to dashboard!');
      } else {
        showError(response.error || 'Failed to send data');
      }
    } catch (error) {
      console.error('Error sending data:', error);
      showError('Error: ' + error.message);
    }
  });

  // View raw data button
  document.getElementById('view-data-btn').addEventListener('click', () => {
    if (currentMarketData) {
      // Open a new window with formatted JSON
      const dataWindow = window.open('', '_blank', 'width=600,height=800');
      dataWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
          <title>Market Data - Raw JSON</title>
          <style>
            body {
              font-family: monospace;
              padding: 20px;
              background: #1e1e1e;
              color: #d4d4d4;
            }
            pre {
              white-space: pre-wrap;
              word-wrap: break-word;
            }
          </style>
        </head>
        <body>
          <h2>Extracted Market Data</h2>
          <pre>${JSON.stringify(currentMarketData, null, 2)}</pre>
        </body>
        </html>
      `);
    }
  });
}

/**
 * Show error message
 */
function showError(message) {
  const errorDiv = document.getElementById('error-message');
  errorDiv.textContent = message;
  errorDiv.style.display = 'block';
  
  setTimeout(() => {
    errorDiv.style.display = 'none';
  }, 5000);
}

/**
 * Show success message
 */
function showSuccess(message) {
  const successDiv = document.getElementById('success-message');
  successDiv.textContent = message;
  successDiv.style.display = 'block';
  
  setTimeout(() => {
    successDiv.style.display = 'none';
  }, 3000);
}

/**
 * Show loading state
 */
function showLoading(message) {
  // You could add a loading spinner here
  console.log('Loading:', message);
}
