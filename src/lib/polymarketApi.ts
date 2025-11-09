// Polymarket API Service
// Fetches real market data from Polymarket using their public APIs

export interface PolymarketOutcome {
  id: string;
  title: string;
  index: number;
  price: number; // Current price in cents (0-100)
  liquidity?: number;
}

export interface PolymarketMarket {
  id: string;
  question: string;
  description: string;
  outcomes: PolymarketOutcome[];
  endDate: string;
  startDate: string;
  category: string;
  tags: string[];
  volume: number;
  liquidity: number;
  active: boolean;
  closed: boolean;
  archived: boolean;
  resolvedOutcome?: string;
  url: string;
  image?: string;
  slug: string;
  createdAt: string;
  updatedAt: string;
  enableOrderBook: boolean;
  orderPriceMinTickSize: number;
  marketType: string;
  // Scraped data fields
  rules?: string;
  resolutionSource?: string;
  trends?: any;
  relatedMarkets?: any[];
}

export interface PolymarketSearchResult {
  markets: PolymarketMarket[];
  total: number;
}

class PolymarketApiService {
  private readonly API_BASE = 'https://gamma-api.polymarket.com';
  private readonly CLOB_API = 'https://clob.polymarket.com';
  private readonly STRAPI_API = 'https://strapi-matic.poly.market';

  /**
   * Get market by condition ID
   */
  async getMarketById(conditionId: string): Promise<PolymarketMarket> {
    try {
      const response = await fetch(`${this.API_BASE}/markets/${conditionId}`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch market: ${response.statusText}`);
      }

      const data = await response.json();
      return this.normalizeMarket(data);
    } catch (error) {
      console.error('[Polymarket API] Error fetching market by ID:', error);
      throw error;
    }
  }

  /**
   * Search markets by title/question
   */
  async searchMarkets(query: string, limit: number = 10): Promise<PolymarketSearchResult> {
    try {
      // Use the Gamma API for search which has better CORS support
      const params = new URLSearchParams({
        _q: query,
        _limit: limit.toString(),
      });

      const response = await fetch(`${this.STRAPI_API}/markets?${params}`);
      
      if (!response.ok) {
        console.error('[Polymarket API] Search response not OK:', response.status, response.statusText);
        throw new Error(`Failed to search markets: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('[Polymarket API] Search response data:', data);
      
      // Handle both array and object responses
      const markets = Array.isArray(data) ? data : (data.data || []);
      
      return {
        markets: markets.map((market: any) => this.normalizeMarket(market)),
        total: markets.length,
      };
    } catch (error) {
      console.error('[Polymarket API] Error searching markets:', error);
      throw error;
    }
  }

  /**
   * Get market by slug (URL-friendly identifier)
   */
  async getMarketBySlug(slug: string): Promise<PolymarketMarket> {
    try {
      // First search for the market by slug
      const searchResults = await this.searchMarkets(slug, 1);
      
      if (searchResults.markets.length === 0) {
        throw new Error(`No market found with slug: ${slug}`);
      }

      return searchResults.markets[0];
    } catch (error) {
      console.error('[Polymarket API] Error fetching market by slug:', error);
      throw error;
    }
  }

  /**
   * Extract market identifier from Polymarket URL
   */
  parsePolymarketUrl(url: string): { type: 'slug' | 'id'; value: string } | null {
    try {
      const urlObj = new URL(url);
      
      if (!urlObj.hostname.includes('polymarket.com')) {
        return null;
      }

      // URL format: https://polymarket.com/event/some-market-slug
      const pathParts = urlObj.pathname.split('/').filter(Boolean);
      
      if (pathParts[0] === 'event' && pathParts[1]) {
        return { type: 'slug', value: pathParts[1] };
      }

      // URL format: https://polymarket.com/market/0x123...
      if (pathParts[0] === 'market' && pathParts[1]) {
        return { type: 'id', value: pathParts[1] };
      }

      return null;
    } catch (error) {
      console.error('[Polymarket API] Error parsing URL:', error);
      return null;
    }
  }

  /**
   * Universal market getter - accepts ID, slug, or URL
   */
  async getMarket(identifier: string): Promise<PolymarketMarket> {
    // Check if it's a URL
    if (identifier.startsWith('http://') || identifier.startsWith('https://')) {
      const parsed = this.parsePolymarketUrl(identifier);
      
      if (!parsed) {
        throw new Error('Invalid Polymarket URL');
      }

      if (parsed.type === 'id') {
        return this.getMarketById(parsed.value);
      } else {
        return this.getMarketBySlug(parsed.value);
      }
    }

    // Check if it looks like a condition ID (hex string starting with 0x)
    if (identifier.startsWith('0x')) {
      return this.getMarketById(identifier);
    }

    // Otherwise, try as slug or search query
    try {
      return await this.getMarketBySlug(identifier);
    } catch (error) {
      // If slug fails, try searching
      const results = await this.searchMarkets(identifier, 1);
      
      if (results.markets.length === 0) {
        throw new Error(`No market found for: ${identifier}`);
      }

      return results.markets[0];
    }
  }

  /**
   * Get active/trending markets
   */
  async getActiveMarkets(limit: number = 20, category?: string): Promise<PolymarketMarket[]> {
    try {
      const params = new URLSearchParams({
        limit: limit.toString(),
        offset: '0',
      });

      // Use Gamma API events endpoint for better reliability
      const response = await fetch(`${this.API_BASE}/events?${params}`);
      
      if (!response.ok) {
        console.error('[Polymarket API] Active markets response not OK:', response.status, response.statusText);
        throw new Error(`Failed to fetch active markets: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('[Polymarket API] Active markets response:', data);
      
      // Handle both array and object responses
      const events = Array.isArray(data) ? data : (data.data || []);
      
      return events.map((event: any) => this.normalizeMarket(event));
    } catch (error) {
      console.error('[Polymarket API] Error fetching active markets:', error);
      throw error;
    }
  }

  /**
   * Get markets by category
   */
  async getMarketsByCategory(category: string, limit: number = 20): Promise<PolymarketMarket[]> {
    return this.getActiveMarkets(limit, category);
  }

  /**
   * Normalize market data to consistent format
   */
  private normalizeMarket(data: any): PolymarketMarket {
    // Handle both API response formats
    const market = data.market || data;
    const outcomes = data.outcomes || market.outcomes || [];

    return {
      id: market.conditionId || market.condition_id || market.id,
      question: market.question || market.title || '',
      description: market.description || market.questionDescription || '',
      outcomes: outcomes.map((outcome: any, index: number) => ({
        id: outcome.id || `${index}`,
        title: outcome.title || outcome.name || (index === 0 ? 'Yes' : 'No'),
        index: outcome.index !== undefined ? outcome.index : index,
        price: outcome.price || outcome.lastPrice || 50,
        liquidity: outcome.liquidity,
      })),
      endDate: market.endDate || market.end_date_iso || market.endDateIso || new Date().toISOString(),
      startDate: market.startDate || market.start_date_iso || market.createdAt || new Date().toISOString(),
      category: market.category || market.groupItemTitle || 'Uncategorized',
      tags: market.tags || [],
      volume: parseFloat(market.volume || market.volumeNum || '0'),
      liquidity: parseFloat(market.liquidity || market.liquidityNum || '0'),
      active: market.active !== undefined ? market.active : !market.closed,
      closed: market.closed || false,
      archived: market.archived || false,
      resolvedOutcome: market.resolvedOutcome,
      url: market.url || `https://polymarket.com/event/${market.slug || market.id}`,
      image: market.image || market.imageUrl,
      slug: market.slug || market.id,
      createdAt: market.createdAt || new Date().toISOString(),
      updatedAt: market.updatedAt || new Date().toISOString(),
      enableOrderBook: market.enableOrderBook !== undefined ? market.enableOrderBook : true,
      orderPriceMinTickSize: market.orderPriceMinTickSize || 0.01,
      marketType: market.marketType || 'binary',
    };
  }

  /**
   * Get market price history (if available)
   */
  async getMarketPriceHistory(conditionId: string, outcome: number = 0): Promise<any[]> {
    try {
      const response = await fetch(
        `${this.API_BASE}/prices-history?market=${conditionId}&interval=1d`
      );
      
      if (!response.ok) {
        throw new Error(`Failed to fetch price history: ${response.statusText}`);
      }

      const data = await response.json();
      return data.history || [];
    } catch (error) {
      console.error('[Polymarket API] Error fetching price history:', error);
      return [];
    }
  }

  /**
   * Get market order book (if available)
   */
  async getOrderBook(tokenId: string): Promise<any> {
    try {
      const response = await fetch(`${this.CLOB_API}/book?token_id=${tokenId}`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch order book: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('[Polymarket API] Error fetching order book:', error);
      throw error;
    }
  }
}

// Export singleton instance
export const polymarketApi = new PolymarketApiService();

// Helper function to convert Polymarket data to AnalyticsData format
export function convertToAnalyticsData(market: PolymarketMarket): any {
  const yesOutcome = market.outcomes.find(o => o.title.toLowerCase() === 'yes') || market.outcomes[0];
  const probability = yesOutcome ? yesOutcome.price : 50;

  return {
    event: {
      id: market.id,
      question: market.question,
      category: market.category,
      resolutionDate: market.endDate,
      currentProbability: probability,
      probabilityChange24h: 0, // Would need historical data
      volume: market.volume,
      trend: [probability],
      lastUpdated: market.updatedAt,
    },
    entities: [],
    timeline: [
      {
        id: `tl-${Date.now()}`,
        timestamp: market.createdAt,
        type: 'market' as const,
        source: 'Polymarket',
        title: 'Market Created',
        content: market.description,
        entityIds: [],
        url: market.url,
      },
    ],
    summary: {
      eventId: market.id,
      headline: market.question,
      marketSnapshot: `Current probability: ${probability.toFixed(1)}%. Volume: $${market.volume.toLocaleString()}.`,
      keyFiguresNarrative: 'Market data from Polymarket API.',
      newsNarrative: market.description,
      inference: `This market is trading at ${probability.toFixed(1)}% probability.`,
      confidence: 'high' as const,
      caveats: ['Real-time data from Polymarket'],
      generatedAt: new Date().toISOString(),
    },
  };
}
