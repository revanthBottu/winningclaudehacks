// React hook for Polymarket extension integration

import { useState, useEffect, useCallback } from 'react';
import { polymarketExtensionService, type TransformedPolymarketData } from '@/lib/polymarketExtension';
import type { AnalyticsData } from '@/lib/types';

interface UsePolymarketExtensionResult {
  isExtensionAvailable: boolean;
  hasNewData: boolean;
  latestData: TransformedPolymarketData | null;
  requestData: () => Promise<void>;
  clearNewDataFlag: () => void;
}

/**
 * Hook to integrate with the Polymarket Chrome extension
 * Automatically listens for data updates from the extension
 */
export function usePolymarketExtension(): UsePolymarketExtensionResult {
  const [isExtensionAvailable] = useState(() => polymarketExtensionService.isExtensionAvailable());
  const [hasNewData, setHasNewData] = useState(false);
  const [latestData, setLatestData] = useState<TransformedPolymarketData | null>(null);

  // Subscribe to extension data updates
  useEffect(() => {
    const unsubscribe = polymarketExtensionService.subscribe((data) => {
      console.log('[usePolymarketExtension] Received new data from extension');
      setLatestData(data);
      setHasNewData(true);
    });

    return unsubscribe;
  }, []);

  // Request data manually
  const requestData = useCallback(async () => {
    const data = await polymarketExtensionService.requestData();
    if (data) {
      setLatestData(data);
      setHasNewData(true);
    }
  }, []);

  // Clear the new data flag
  const clearNewDataFlag = useCallback(() => {
    setHasNewData(false);
  }, []);

  return {
    isExtensionAvailable,
    hasNewData,
    latestData,
    requestData,
    clearNewDataFlag,
  };
}

/**
 * Transform TransformedPolymarketData to AnalyticsData format
 * This ensures compatibility with existing components
 */
export function transformToAnalyticsData(data: TransformedPolymarketData): AnalyticsData {
  return {
    event: data.event,
    entities: data.entities,
    timeline: data.timeline,
    summary: data.summary,
  };
}
