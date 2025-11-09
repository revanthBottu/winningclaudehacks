Prediction Market Analytics — Chrome extension (dev + quick start)

What this does
- Injects a small panel into pages on polymarket.com when you click a market/bet link.
- The panel is a simple iframe (extension/ panel.html) that receives the market id and offers to open the full analytics.

Quick dev workflow
1. Run the app dev server so the full analytics UI is available locally (optional but recommended):

   npm run dev

   The dev server for this project runs at http://localhost:5000 by default. The injected panel will embed that URL inside the popup and append `?market=<id>`.

2. Load the extension unpacked in Chrome
   - Open chrome://extensions
   - Enable "Developer mode"
   - Click "Load unpacked" and choose the project root (this repo folder). Chrome will use the files including `manifest.json` and the `extension/` folder.

3. Visit https://polymarket.com and click a market link. The extension content script will detect the click and show the overlay panel.

Notes / next steps
- For packaging the full React app inside the extension, build the app (vite build) and copy the built files into the extension folder, then modify `extension/panel.html` to load the built bundle (or make the build output root the extension directory). This README does not automate that.
- The click detection uses heuristics (anchor hrefs containing `/market` or `/markets`, or data-market-id attributes). If Polymarket's DOM changes, you may need to update `extension/contentScript.js` selectors.

Build the extension bundle (so it works without a running dev server)
---------------------------------------------------------------

1. Run the extension build script to emit a production-ready copy of the app into `extension/app/`:

```powershell
npm run build:extension
```

2. Reload the unpacked extension in chrome://extensions. The panel will now load the local build from `extension/app/index.html`.

Notes
- The `build:extension` script runs TypeScript and Vite build with `--outDir extension/app --base ./` so assets are referenced relatively and work inside the extension iframe.
- If you want the extension to always prefer the dev server while developing, the panel will fall back to localhost:5000 when no build is available.
