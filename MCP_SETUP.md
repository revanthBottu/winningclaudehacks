# MCP Servers Setup Guide

This project integrates two Model Context Protocol (MCP) servers to enhance functionality:

## 1. PolyMarket MCP Server

Access real-time prediction market data from PolyMarket.

### Features
- Real-time prediction market data with current prices and probabilities
- Detailed market information including categories, resolution dates, and descriptions
- Historical price and volume data with customizable timeframes (1d, 7d, 30d, all)
- Built-in error handling and rate limit management

### Available Tools
- `get-market-info`: Get detailed information about a specific prediction market
- `list-markets`: List available prediction markets with filtering options
- `get-market-prices`: Get current prices and trading information
- `get-market-history`: Get historical price and volume data

### Setup
1. Get your PolyMarket API key and wallet address
2. Add credentials to `.env` file (use `.env.example` as template)

## 2. Twitter MCP Server

Interact with Twitter to post tweets and search content.

### Features
- Post tweets directly from Claude
- Search for tweets and analyze Twitter content

### Available Tools
- `post_tweet`: Post a new tweet
- `search_tweets`: Search for tweets

### Setup
1. Create a Twitter Developer account at [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard)
2. Create a new app and get your API keys
3. Add credentials to `.env` file (use `.env.example` as template)

## Installation Instructions

### For Claude Desktop

1. **Locate your Claude Desktop config file:**
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

2. **Copy the configuration:**
   - Use the `claude_desktop_config.json` file in this project as a template
   - Replace the placeholder values with your actual API keys

3. **Update with your credentials:**
   ```json
   {
     "mcpServers": {
       "polymarket-mcp": {
         "command": "npx",
         "args": ["-y", "polymarket_mcp"],
         "env": {
           "KEY": "your_actual_polymarket_api_key",
           "FUNDER": "your_actual_polymarket_wallet_address"
         }
       },
       "twitter-mcp": {
         "command": "npx",
         "args": ["-y", "@enescinar/twitter-mcp"],
         "env": {
           "API_KEY": "your_actual_twitter_api_key",
           "API_SECRET_KEY": "your_actual_twitter_api_secret_key",
           "ACCESS_TOKEN": "your_actual_twitter_access_token",
           "ACCESS_TOKEN_SECRET": "your_actual_twitter_access_token_secret"
         }
       }
     }
   }
   ```

4. **Restart Claude Desktop** to load the MCP servers

## Usage Examples

### PolyMarket
Ask Claude:
- "What are the current open prediction markets?"
- "Get detailed information about market ID xyz123"
- "Show me the historical data for the US Presidential Election market"
- "What are the current prices for market abc456?"

### Twitter
Ask Claude:
- "Can you post a tweet saying 'Hello from Claude!'"
- "Can you search for tweets about Claude AI?"
- "Search for recent tweets about PolyMarket predictions"

## Troubleshooting

### Check Logs
- **Windows**: `%APPDATA%\Claude\logs\mcp-server-twitter.log`
- **macOS**: `~/Library/Logs/Claude/mcp-server-twitter.log`

### Common Issues
1. **API Keys not working**: Double-check your credentials are correct and have proper permissions
2. **Server not starting**: Ensure you have Node.js installed and `npx` is available
3. **Rate limiting**: Both services have rate limits; wait a few minutes if you hit them

## Resources

- [PolyMarket MCP GitHub](https://github.com/berlinbra/polymarket-mcp)
- [Twitter MCP GitHub](https://github.com/EnesCinr/twitter-mcp)
- [MCP Documentation](https://modelcontextprotocol.io/)
