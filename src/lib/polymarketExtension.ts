// Polymarket Extension Integration Service
// This service handles communication with the Chrome extension

// Declare chrome API types
declare global {
  interface Window {
    chrome?: {
      runtime?: {
        sendMessage?: (message: any) => Promise<any>;
        onMessage?: {
          addListener: (callback: (request: any, sender: any, sendResponse: any) => void) => void;
        };
      };
      storage?: {
        local: {
          get: (keys: string[]) => Promise<any>;
        };
      };
    };
  }
}

export interface PolymarketExtensionData {
  extractedAt: string;
  url: string;
  marketId: string | null;
  question: string | null;
  description: string | null;
  category: string | null;
  endDate: string | null;
  outcomes: Array<{
    name: string;
    probability: number;
    price: number | null;
  }>;
  volume: number | null;
  liquidity: number | null;
  metadata: Record<string, string>;
}

export interface TransformedPolymarketData {
  event: {
    id: string;
    question: string;
    category: string;
    resolutionDate: string;
    currentProbability: number;
    probabilityChange24h: number;
    volume: number;
    trend: number[];
    lastUpdated: string;
  };
  entities: any[];
  timeline: any[];
  summary: {
    eventId: string;
    headline: string;
    marketSnapshot: string;
    keyFiguresNarrative: string;
    newsNarrative: string;
    inference: string;
    confidence: 'high' | 'medium' | 'low';
    caveats: string[];
    generatedAt: string;
  };
  polymarketRaw?: PolymarketExtensionData;
}

class PolymarketExtensionService {
  private listeners: Set<(data: TransformedPolymarketData) => void> = new Set();

  constructor() {
    this.setupMessageListener();
    this.checkForStoredData();
  }

  /**
   * Setup listener for messages from the extension
   */
  private setupMessageListener() {
    if (typeof window !== 'undefined') {
      window.addEventListener('message', (event) => {
        // Only accept messages from the same origin
        if (event.origin !== window.location.origin) {
          return;
        }

        if (event.data.type === 'POLYMARKET_DATA_UPDATE') {
          console.log('[Polymarket Service] Received data from extension:', event.data.data);
          this.notifyListeners(event.data.data);
        }
      });

      // Also listen for Chrome extension messages if available
      const chromeApi = (window as any).chrome;
      if (typeof chromeApi !== 'undefined' && chromeApi.runtime) {
        chromeApi.runtime.onMessage?.addListener((request: any, sender: any, sendResponse: any) => {
          if (request.type === 'POLYMARKET_DATA_UPDATE') {
            console.log('[Polymarket Service] Received data from extension:', request.data);
            this.notifyListeners(request.data);
            sendResponse({ success: true });
          }
          return true;
        });
      }
    }
  }

  /**
   * Check Chrome storage for previously extracted data
   */
  private async checkForStoredData() {
    const chromeApi = (window as any).chrome;
    if (typeof chromeApi !== 'undefined' && chromeApi.storage) {
      try {
        const result = await chromeApi.storage.local.get(['dashboardData', 'lastDashboardUpdate']);
        if (result.dashboardData) {
          console.log('[Polymarket Service] Loaded stored data from extension');
          this.notifyListeners(result.dashboardData);
        }
      } catch (error) {
        // Chrome extension API not available (normal in dev mode)
        console.log('[Polymarket Service] Chrome storage not available');
      }
    }
  }

  /**
   * Subscribe to data updates from the extension
   */
  subscribe(callback: (data: TransformedPolymarketData) => void) {
    this.listeners.add(callback);
    
    // Return unsubscribe function
    return () => {
      this.listeners.delete(callback);
    };
  }

  /**
   * Notify all listeners of new data
   */
  private notifyListeners(data: TransformedPolymarketData) {
    this.listeners.forEach(callback => {
      try {
        callback(data);
      } catch (error) {
        console.error('[Polymarket Service] Error in listener callback:', error);
      }
    });
  }

  /**
   * Manually request data from the extension
   */
  async requestData(): Promise<TransformedPolymarketData | null> {
    const chromeApi = (window as any).chrome;
    if (typeof chromeApi !== 'undefined' && chromeApi.runtime) {
      try {
        const response = await chromeApi.runtime.sendMessage({ type: 'GET_LATEST_DATA' });
        if (response && response.success && response.data) {
          return response.data;
        }
      } catch (error) {
        console.error('[Polymarket Service] Error requesting data:', error);
      }
    }
    return null;
  }

  /**
   * Check if the extension is installed
   */
  isExtensionAvailable(): boolean {
    const chromeApi = (window as any).chrome;
    return typeof chromeApi !== 'undefined' && 
           typeof chromeApi.runtime !== 'undefined' && 
           typeof chromeApi.runtime.sendMessage !== 'undefined';
  }
}

// Export singleton instance
export const polymarketExtensionService = new PolymarketExtensionService();
