# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension

AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.

## ✨ Features## ✨ Features

- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis

- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data- � **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data

- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design- � **Dark Theme**: Seamlessly matches Polymarket's design

- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes

- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance

## 🚀 Quick Setup (5 minutes)## � Quick Setup (5 minutes)

### Prerequisites### Prerequisites

- Python 3.13+- Python 3.13+

- Node.js 18+- Node.js 18+

- Chrome browser- Chrome browser

- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))

- Anthropic API key ([get one here](https://console.anthropic.com/))

### Step 1: Clone & Install

### Step 1: Clone & Install

- A clean, minimal Spark environment

````bash- Pre-configured for local development

git clone https://github.com/revanthBottu/winningclaudehacks.git- Ready to scale with your ideas

cd winningclaudehacks- **MCP Server Integration**: PolyMarket and Twitter MCP servers for enhanced AI capabilities

npm install<<<<<<< HEAD

```- **🆕 Chrome Extension**: Extract real Polymarket data directly into your dashboard!



### Step 2: Configure API Keys## Features



Create `backend/secret.py`:### Prediction Market Analytics Dashboard

```pythonA comprehensive analytics platform for monitoring prediction markets with:

RAPIDAPI_KEY = "your_rapidapi_key_here"- 📊 Market probability tracking with historical trends

ANTHROPIC_API_KEY = "your_claude_api_key_here"- 👥 Entity monitoring with sentiment analysis

```- 📰 Narrative timeline of significant events

- 🤖 AI-generated market summaries

### Step 3: Install Python Dependencies- 💬 Interactive analytics chatbot



```bash### 🆕 Polymarket Chrome Extension

cd backendExtract market data directly from Polymarket pages:

pip install -r requirements.txt- Auto-detects when you visit Polymarket markets

```- Extracts question, probabilities, volume, and more

- Seamlessly integrates with the dashboard

### Step 4: Start Flask Server- Privacy-first (all data stays local)



```bash**Quick Setup:**

python server.py```powershell

```# See extension/QUICKSTART.md for full instructions

cd extension

Server runs on `http://localhost:5001`# Convert SVG icons to PNG (use online tool)

# Load unpacked extension in Chrome

### Step 5: Build & Load Chrome Extension```



```bash📖 **Full guide**: [EXTENSION_SETUP.md](./EXTENSION_SETUP.md)

# From project root=======

npm run build:extension>>>>>>> de7684db8983d6e9af3782211653b3d0ad7a5f9f

````

## MCP Servers

**Load in Chrome:**

1. Open Chrome and go to `chrome://extensions/`This project includes integration with two powerful MCP (Model Context Protocol) servers:

2. Enable "Developer mode" (top right)

3. Click "Load unpacked"1. **PolyMarket MCP Server** - Access real-time prediction market data

4. Select the `extension` folder from your project2. **Twitter MCP Server** - Post tweets and search Twitter content

5. Done! 🎉

See [MCP_SETUP.md](./MCP_SETUP.md) for detailed setup instructions.

## 📖 How to Use

🧠 What Can You Do?

1. **Start the Flask server** (if not running):

   ````bashRight now, this is just a starting point — the perfect place to begin building and testing your Spark applications.

   cd backend

   python server.py🧹 Just Exploring?

   ```No problem! If you were just checking things out and don’t need to keep this code:

   ````

2. **Visit any Polymarket market page**- Simply delete your Spark.

   - Example: https://polymarket.com/event/will-trump-win-2024- Everything will be cleaned up — no traces left behind.

3. **Click the blue "Summarize" button** (bottom-right corner)📄 License For Spark Template Resources

4. **Wait ~2 minutes** while the AI analyzes:The Spark Template files and resources from GitHub are licensed under the terms of the MIT license, Copyright GitHub, Inc.

   - Twitter feeds from influential accounts
   - Recent news articles
   - Reddit discussions
   - Stock market data
   - Generates Claude AI summary

5. **View results** displayed below the market content:
   - **Key Entities**: Companies, influencers with sentiment scores
   - **Timeline**: Chronological events from all sources
   - **AI Summary**: Confidence level, key factors, and caveats

## 🛠️ Architecture

```
┌─────────────────┐
│  Polymarket.com │
│   + Extension   │ ──┐
└─────────────────┘   │
                      │ POST /api/analyze
                      ▼
┌─────────────────────────────────┐
│      Flask Server (5001)        │
│  ┌───────────────────────────┐  │
│  │  run_full_analysis.py     │  │
│  │  - Twitter API            │  │
│  │  - DuckDuckGo Search      │  │
│  │  - Reddit Search          │  │
│  │  - Yahoo Finance          │  │
│  │  - Claude AI (filtering)  │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘
                      │
                      │ GET /api/data
                      ▼
┌─────────────────────────────────┐
│   frontend_data.json            │
│   - entities                    │
│   - timeline                    │
│   - summary                     │
└─────────────────────────────────┘
```

## 🔑 API Keys Required

| Service            | Purpose                 | Get Key                                                 |
| ------------------ | ----------------------- | ------------------------------------------------------- |
| RapidAPI (Twitter) | Fetch recent tweets     | [rapidapi.com](https://rapidapi.com/)                   |
| Anthropic Claude   | AI analysis & filtering | [console.anthropic.com](https://console.anthropic.com/) |

## 📁 Project Structure

```
winningclaudehacks/
├── backend/
│   ├── server.py                 # Flask API server
│   ├── run_full_analysis.py      # Main analysis pipeline
│   ├── twitter_service.py        # Twitter integration
│   ├── web_search_service.py     # Article scraping
│   ├── stock_data_service.py     # Stock data
│   └── requirements.txt          # Python deps
├── extension/
│   ├── manifest.json             # Chrome extension config
│   ├── contentScript.js          # Injects analysis into page
│   ├── background.js             # Service worker
│   └── app/                      # React app (built)
├── src/                          # React dashboard source
└── README.md
```

## 🎨 Features in Detail

### Entity Tracking

- Automatically identifies key players (companies, politicians, influencers)
- Sentiment analysis (positive/negative/neutral)
- Mention counts and trends
- Source tracking (Twitter, articles, stocks)

### Timeline View

- Chronological event ordering
- Multiple source types (Twitter, news, Reddit, stocks)
- Engagement metrics
- Date formatting

### AI Summary

- Claude-generated market analysis
- Confidence scoring (low/medium/high)
- Key factors and caveats
- Real-time inference

## 🐛 Troubleshooting

**Extension button not visible?**

- Refresh the Polymarket page after loading extension
- Check console for errors (F12)

**Analysis fails?**

- Verify Flask server is running on port 5001
- Check API keys in `backend/secret.py`
- Review terminal logs for error details

**No data appears?**

- Open browser console (F12) and check for CORS errors
- Ensure Flask CORS is enabled in `server.py`

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Pull requests welcome! Please follow existing code style.

---

Built with ❤️ using Claude AI, Flask, React, and Chrome Extensions API
