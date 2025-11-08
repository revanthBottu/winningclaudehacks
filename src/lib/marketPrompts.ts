/**
 * Market Analysis Prompts Configuration
 * Centralized access to AI prompts for analyzing Polymarket predictions
 * 
 * Usage:
 *   import { getTwitterPrompt, getAllPrompts } from '@/lib/marketPrompts';
 *   
 *   const prompt = getTwitterPrompt('Will Trump win 2024?');
 *   const allPrompts = getAllPrompts('Will Trump win 2024?');
 */

// Default prompts (used if not configured via API/env)
const DEFAULT_TWITTER_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web and identify real, verified Twitter accounts of key people relevant to this topic.

Polymarket Title: "{MARKET_TITLE}"

IMPORTANT: You MUST search the web to verify that:
1. These Twitter accounts actually exist
2. The usernames are spelled correctly
3. The accounts are active and relevant
4. The accounts match the expertise claimed

Provide a JSON response with this structure:

{
  "market_title": "the original market title",
  "twitter_usernames": ["username1", "username2"],
  "verification": {
    "username1": {
      "verified": true,
      "url": "https://twitter.com/username1",
      "follower_count": "approximate count",
      "expertise": "why they're relevant"
    }
  }
}

Requirements:
- Find 5-10 most relevant experts, journalists, or organizations
- Include usernames WITHOUT @ symbol
- VERIFY each account exists via web search
- Prioritize verified accounts and high-follower accounts

Return ONLY valid JSON, no additional text.`;

const DEFAULT_ARTICLES_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web for the most authoritative and recent articles.

Polymarket Title: "{MARKET_TITLE}"

IMPORTANT: You MUST search the web to find and verify:
1. Real articles from legitimate publications
2. Working URLs that actually exist
3. Recent articles (preferably last 30-60 days)
4. Authoritative sources

Provide JSON in this exact format:

{
  "market_title": "{MARKET_TITLE}",
  "top_articles": [
    {
      "title": "actual article title",
      "url": "verified working URL",
      "source": "publication name",
      "published_date": "YYYY-MM-DD",
      "summary": "2-3 sentence summary",
      "verified": true
    }
  ]
}

Find 5-7 articles from major news outlets, industry publications, or academic sources.
Return ONLY valid JSON with verified URLs.`;

const DEFAULT_REDDIT_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web for relevant Reddit discussions.

Polymarket Title: "{MARKET_TITLE}"

IMPORTANT: You MUST search the web to find and verify:
1. Real Reddit threads that actually exist
2. Working Reddit URLs
3. Active discussions with engagement

Provide JSON in this exact format:

{
  "market_title": "{MARKET_TITLE}",
  "reddit_threads": [
    {
      "title": "actual thread title",
      "url": "verified working Reddit URL",
      "subreddit": "subreddit name",
      "upvotes": actual_number,
      "comment_count": actual_number,
      "relevance": "why relevant",
      "verified": true
    }
  ]
}

Find 5-7 threads with 10+ upvotes and 5+ comments.
Return ONLY valid JSON with verified Reddit URLs.`;

const DEFAULT_STOCKS_PROMPT = `You are a financial research assistant with web search capabilities. Given a Polymarket title, search the web to identify publicly traded stocks and businesses affected by this prediction.

Polymarket Title: "{MARKET_TITLE}"

IMPORTANT: You MUST search the web to verify:
1. Real, publicly traded companies
2. Correct stock tickers currently trading
3. Current prices and market caps
4. Accurate exchange information

Provide JSON in this exact format:

{
  "market_title": "{MARKET_TITLE}",
  "relevant_stocks": [
    {
      "company_name": "Full company name",
      "ticker": "SYMBOL",
      "exchange": "NYSE/NASDAQ",
      "current_price": "price",
      "market_cap": "market cap",
      "sector": "sector",
      "relevance": "how it relates",
      "impact_direction": "positive/negative/neutral",
      "impact_magnitude": "high/medium/low",
      "verified": true
    }
  ]
}

Find 5-10 stocks including direct players, suppliers, competitors, and affected industries.
Return ONLY valid JSON with verified ticker symbols.`;

/**
 * Get Twitter analysis prompt with market title inserted
 */
export function getTwitterPrompt(marketTitle: string): string {
  return DEFAULT_TWITTER_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get articles analysis prompt with market title inserted
 */
export function getArticlesPrompt(marketTitle: string): string {
  return DEFAULT_ARTICLES_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get Reddit analysis prompt with market title inserted
 */
export function getRedditPrompt(marketTitle: string): string {
  return DEFAULT_REDDIT_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get stocks analysis prompt with market title inserted
 */
export function getStocksPrompt(marketTitle: string): string {
  return DEFAULT_STOCKS_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get all analysis prompts for a market title
 */
export function getAllPrompts(marketTitle: string): {
  twitter: string;
  articles: string;
  reddit: string;
  stocks: string;
} {
  return {
    twitter: getTwitterPrompt(marketTitle),
    articles: getArticlesPrompt(marketTitle),
    reddit: getRedditPrompt(marketTitle),
    stocks: getStocksPrompt(marketTitle),
  };
}

/**
 * Market prompts class for OOP usage
 */
export class MarketPrompts {
  static getTwitterPrompt(marketTitle: string): string {
    return getTwitterPrompt(marketTitle);
  }

  static getArticlesPrompt(marketTitle: string): string {
    return getArticlesPrompt(marketTitle);
  }

  static getRedditPrompt(marketTitle: string): string {
    return getRedditPrompt(marketTitle);
  }

  static getStocksPrompt(marketTitle: string): string {
    return getStocksPrompt(marketTitle);
  }

  static getAllPrompts(marketTitle: string) {
    return getAllPrompts(marketTitle);
  }
}

// Example usage:
// import { getTwitterPrompt, getAllPrompts } from '@/lib/marketPrompts';
// 
// const market = "Will Trump win the 2024 election?";
// const twitterPrompt = getTwitterPrompt(market);
// const allPrompts = getAllPrompts(market);
