// Use Vite proxy in development, direct API in production
const GAMMA_API_BASE = import.meta.env.DEV
  ? "/api/polymarket"
  : "https://gamma-api.polymarket.com";

export interface PolyMarketEvent {
  id: string;
  title: string;
  description: string;
  active: boolean;
  closed: boolean;
  archived: boolean;
  new: boolean;
  featured: boolean;
  restricted: boolean;
  liquidity: string;
  volume: string;
  category?: string;
  end_date_iso?: string;
  markets?: PolyMarketMarket[];
}

export interface PolyMarketMarket {
  id: string;
  question: string;
  description: string;
  end_date_iso: string;
  outcomes: string[];
  outcome_prices: string[];
  volume: string;
  active: boolean;
  closed: boolean;
  liquidity: string;
}

export interface SimplifiedMarket {
  id: string;
  title: string;
  description: string;
  probability: number;
  volume: number;
  liquidity: number;
  category: string;
  endDate: string;
  active: boolean;
}

/**
 * Fetch active events/markets from PolyMarket Gamma API
 */
export async function fetchPolyMarketEvents(
  limit: number = 20
): Promise<PolyMarketEvent[]> {
  try {
    const response = await fetch(
      `${GAMMA_API_BASE}/events?limit=${limit}&active=true&closed=false`
    );

    if (!response.ok) {
      throw new Error(
        `PolyMarket API error: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error fetching PolyMarket events:", error);
    throw error;
  }
}

/**
 * Fetch specific event details by slug
 */
export async function fetchEventBySlug(slug: string): Promise<PolyMarketEvent> {
  try {
    const response = await fetch(`${GAMMA_API_BASE}/events/${slug}`);

    if (!response.ok) {
      throw new Error(
        `PolyMarket API error: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error fetching PolyMarket event:", error);
    throw error;
  }
}

/**
 * Fetch market details by condition ID
 */
export async function fetchMarketByConditionId(
  conditionId: string
): Promise<any> {
  try {
    const response = await fetch(`${GAMMA_API_BASE}/markets/${conditionId}`);

    if (!response.ok) {
      throw new Error(
        `PolyMarket API error: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error fetching PolyMarket market:", error);
    throw error;
  }
}

/**
 * Search markets by keywords
 */
export async function searchMarkets(
  query: string,
  limit: number = 10
): Promise<PolyMarketEvent[]> {
  try {
    const response = await fetch(
      `${GAMMA_API_BASE}/events?limit=${limit}&active=true&closed=false`
    );

    if (!response.ok) {
      throw new Error(
        `PolyMarket API error: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json();

    // Filter results by query
    const filtered = data.filter(
      (event: PolyMarketEvent) =>
        event.title.toLowerCase().includes(query.toLowerCase()) ||
        event.description.toLowerCase().includes(query.toLowerCase())
    );

    return filtered;
  } catch (error) {
    console.error("Error searching PolyMarket markets:", error);
    throw error;
  }
}

/**
 * Convert PolyMarket event to simplified format
 */
export function convertToSimplifiedMarkets(
  events: PolyMarketEvent[]
): SimplifiedMarket[] {
  return events.flatMap((event) => {
    if (!event.markets || event.markets.length === 0) {
      // Create market from event if no sub-markets
      return [
        {
          id: event.id,
          title: event.title,
          description: event.description,
          probability: 0.5, // Default if no price data
          volume: parseFloat(event.volume) || 0,
          liquidity: parseFloat(event.liquidity) || 0,
          category: event.category || "General",
          endDate: event.end_date_iso || "",
          active: event.active,
        },
      ];
    }

    // Convert each market within the event
    return event.markets.map((market) => ({
      id: market.id,
      title: market.question || event.title,
      description: market.description || event.description,
      probability:
        market.outcome_prices && market.outcome_prices.length > 0
          ? parseFloat(market.outcome_prices[0])
          : 0.5,
      volume: parseFloat(market.volume) || 0,
      liquidity: parseFloat(market.liquidity) || 0,
      category: event.category || "General",
      endDate: market.end_date_iso || event.end_date_iso || "",
      active: market.active,
    }));
  });
}

/**
 * Get top markets by volume
 */
export async function getTopMarketsByVolume(
  limit: number = 10
): Promise<SimplifiedMarket[]> {
  try {
    const events = await fetchPolyMarketEvents(50);
    const markets = convertToSimplifiedMarkets(events);

    // Sort by volume and return top N
    return markets
      .filter((m) => m.active)
      .sort((a, b) => b.volume - a.volume)
      .slice(0, limit);
  } catch (error) {
    console.error("Error getting top markets:", error);
    throw error;
  }
}

/**
 * Get markets by category
 */
export async function getMarketsByCategory(
  category: string,
  limit: number = 20
): Promise<SimplifiedMarket[]> {
  try {
    const events = await fetchPolyMarketEvents(100);
    const markets = convertToSimplifiedMarkets(events);

    return markets
      .filter(
        (m) => m.active && m.category.toLowerCase() === category.toLowerCase()
      )
      .slice(0, limit);
  } catch (error) {
    console.error("Error getting markets by category:", error);
    throw error;
  }
}
