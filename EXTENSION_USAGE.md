# Chrome Extension Usage Guide

## How It Works

Your Chrome extension is now **self-contained** and bundles all necessary files. The data updates dynamically when you click the "Generate Analysis" button.

## Setup (One-Time)

1. **Load the Extension**

   - Open Chrome and go to `chrome://extensions`
   - Enable "Developer mode" (top right)
   - Click "Load unpacked"
   - Select the `extension` folder from your project

2. **Install the Extension**
   - The extension icon should appear in your Chrome toolbar
   - You're ready to use it!

## Using the Extension

### Viewing Analytics Data

1. Go to any Polymarket page (e.g., `https://polymarket.com/event/...`)
2. Click anywhere on the page to open the analytics panel
3. The panel shows your current data from `frontend_data.json`
4. **No servers needed** - everything runs in the extension!

### Updating Data with "Generate Analysis" Button

1. **Start the Flask Backend** (only needed for generating new analysis):

   ```powershell
   cd 'c:\Users\schek\ASU Dropbox\Siddhartha Chekuri\Claude Hackathon\winningclaudehacks'
   python backend/server.py
   ```

   - Server will run on http://localhost:5001

2. **Click "Generate Analysis"** in the extension panel

   - The button runs the full analysis pipeline
   - Fetches live data from the Polymarket page
   - Generates new analytics data
   - **Automatically updates the extension's display**
   - No need to rebuild or reload!

3. The updated data is stored in:
   - Chrome storage (for immediate display in extension)
   - `public/data/frontend_data.json` (for permanent storage)

### How the Update Works

```
Click "Generate Analysis"
    ↓
Extension → Backend (http://localhost:5001/api/analyze)
    ↓
Backend runs analysis pipeline
    ↓
Updates public/data/frontend_data.json
    ↓
Backend sends data back to extension
    ↓
Extension saves to chrome.storage
    ↓
React app automatically reloads with new data
    ↓
✅ You see updated analytics immediately!
```

## Rebuilding the Extension (Optional)

Only needed if you change the React code or want to package a new version:

```powershell
cd 'c:\Users\schek\ASU Dropbox\Siddhartha Chekuri\Claude Hackathon\winningclaudehacks'

# Build and copy to extension
npm run build
Copy-Item -Path ".\dist\*" -Destination ".\extension\app\" -Recurse -Force
Copy-Item -Path ".\public\data\frontend_data.json" -Destination ".\extension\app\data\" -Force

# Then reload extension in chrome://extensions
```

## Troubleshooting

### "Generate Analysis" button says "Backend responded with status XXX"

- Make sure Flask server is running: `python backend/server.py`
- Server should be on http://localhost:5001

### Panel shows old data after clicking "Generate Analysis"

- Check that the analysis completed successfully
- Look for the success message in the panel
- The iframe should refresh automatically

### Extension doesn't load on Polymarket pages

- Reload the extension in chrome://extensions
- Make sure you're on a valid Polymarket URL
- Check browser console for errors (F12)

## Architecture

- **Extension Files**: `extension/` directory

  - `manifest.json` - Extension configuration
  - `background.js` - Handles API calls to backend
  - `panel.html/js` - The panel overlay UI
  - `app/` - Bundled React application
  - `app/data/` - Initial data file

- **Data Flow**:
  1. Extension loads bundled data from `app/data/frontend_data.json`
  2. When "Generate Analysis" is clicked, calls backend
  3. Backend updates `public/data/frontend_data.json`
  4. Backend returns new data to extension
  5. Extension saves to chrome.storage
  6. React app checks chrome.storage first, then falls back to bundled file
  7. Display updates automatically!

## Key Files

- `extension/manifest.json` - Extension permissions and config
- `extension/background.js` - API communication with backend
- `extension/panel.js` - Panel controls and iframe management
- `src/hooks/useAnalyticsData.ts` - Data loading logic
- `backend/server.py` - Flask API with `/api/analyze` and `/api/data` endpoints
