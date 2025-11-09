# ✨ Welcome to Your Spark Template!

<<<<<<< HEAD
You've just launched your brand-new Spark Template Codespace — everything's fired up and ready for you to explore, build, and create with Spark!
=======
# ✨ Welcome to Your Spark Template!

You've just launched your brand-new Spark Template Codespace — everything's fired up and ready for you to explore, build, and create with Spark!

This template is your blank canvas. It comes with a minimal setup to help you get started quickly with Spark development.

🚀 What's Inside?

- A clean, minimal Spark environment
- Pre-configured for local development
- Ready to scale with your ideas
- **MCP Server Integration**: PolyMarket and Twitter MCP servers for enhanced AI capabilities
- **🆕 Polymarket Web Scraper**: Extract real Polymarket market data with minimal mode for web extensions!

## Features

### Prediction Market Analytics Dashboard
A comprehensive analytics platform for monitoring prediction markets with:
- 📊 Market probability tracking with historical trends
- 👥 Entity monitoring with sentiment analysis
- 📰 Narrative timeline of significant events
- 🤖 AI-generated market summaries
- 💬 Interactive analytics chatbot

### 🆕 Polymarket Web Scraper
Extract market data directly from Polymarket URLs:
- Scrapes question, probabilities, volume, liquidity, and metadata
- **Minimal mode** for web extensions (only essential fields)
- Test script with JSON output
- Flask API endpoint for integration

**Quick Test:**
```powershell
cd backend
python test_scrape.py "https://polymarket.com/event/..." --minimal
```

📖 **API Endpoint**: `POST /api/polymarket/scrape` with `{"url": "...", "minimal": true}`

## MCP Servers
>>>>>>> de7684db8983d6e9af3782211653b3d0ad7a5f9f

This template is your blank canvas. It comes with a minimal setup to help you get started quickly with Spark development.

🚀 What's Inside?

- A clean, minimal Spark environment
- Pre-configured for local development
- Ready to scale with your ideas
- **MCP Server Integration**: PolyMarket and Twitter MCP servers for enhanced AI capabilities
<<<<<<< HEAD
- **🆕 Chrome Extension**: Extract real Polymarket data directly into your dashboard!

## Features

### Prediction Market Analytics Dashboard
A comprehensive analytics platform for monitoring prediction markets with:
- 📊 Market probability tracking with historical trends
- 👥 Entity monitoring with sentiment analysis
- 📰 Narrative timeline of significant events
- 🤖 AI-generated market summaries
- 💬 Interactive analytics chatbot

### 🆕 Polymarket Chrome Extension
Extract market data directly from Polymarket pages:
- Auto-detects when you visit Polymarket markets
- Extracts question, probabilities, volume, and more
- Seamlessly integrates with the dashboard
- Privacy-first (all data stays local)

**Quick Setup:**
```powershell
# See extension/QUICKSTART.md for full instructions
cd extension
# Convert SVG icons to PNG (use online tool)
# Load unpacked extension in Chrome
```

📖 **Full guide**: [EXTENSION_SETUP.md](./EXTENSION_SETUP.md)
=======
>>>>>>> de7684db8983d6e9af3782211653b3d0ad7a5f9f

## MCP Servers

This project includes integration with two powerful MCP (Model Context Protocol) servers:

1. **PolyMarket MCP Server** - Access real-time prediction market data
2. **Twitter MCP Server** - Post tweets and search Twitter content

See [MCP_SETUP.md](./MCP_SETUP.md) for detailed setup instructions.

🧠 What Can You Do?

Right now, this is just a starting point — the perfect place to begin building and testing your Spark applications.

🧹 Just Exploring?
No problem! If you were just checking things out and don’t need to keep this code:

- Simply delete your Spark.
- Everything will be cleaned up — no traces left behind.

📄 License For Spark Template Resources

The Spark Template files and resources from GitHub are licensed under the terms of the MIT license, Copyright GitHub, Inc.
