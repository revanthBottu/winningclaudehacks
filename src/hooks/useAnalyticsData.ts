import { useCallback, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";

import type { AnalyticsData } from "@/lib/types";
import { alternativeEvents, demoData } from "@/lib/mockData";

// Always use relative path - works in both localhost and extension contexts
const DATA_ENDPOINT = "./data/frontend_data.json";

// Chrome extension API types
declare const chrome: any;

interface UseAnalyticsDataResult {
  events: AnalyticsData[];
  primaryEvent: AnalyticsData;
  isLoading: boolean;
  error: string | null;
  isLive: boolean;
  refresh: () => Promise<void>;
}

const FALLBACK_EVENTS: AnalyticsData[] = [demoData, ...alternativeEvents];

export function useAnalyticsData(): UseAnalyticsDataResult {
  const [liveData, setLiveData] = useState<AnalyticsData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      // First check if we have updated data from chrome storage (extension context)
      if (typeof chrome !== "undefined" && chrome.storage) {
        try {
          const result = await chrome.storage.local.get([
            "updatedAnalyticsData",
            "lastDataUpdate",
          ]);
          if (result.updatedAnalyticsData && result.lastDataUpdate) {
            const payload = result.updatedAnalyticsData as AnalyticsData;
            if (payload?.event?.id) {
              setLiveData(payload);
              setIsLoading(false);
              return;
            }
          }
        } catch (err) {
          // Not in extension context or storage error, continue to fetch
          console.log(
            "Not in extension context or no stored data, fetching from file"
          );
        }
      }

      // Fallback to fetching from bundled data file
      const response = await fetch(`${DATA_ENDPOINT}?t=${Date.now()}`, {
        cache: "no-store",
      });

      if (!response.ok) {
        throw new Error(
          `Failed to fetch analytics payload (${response.status})`
        );
      }

      const payload = (await response.json()) as AnalyticsData;

      if (!payload?.event?.id) {
        throw new Error("Malformed analytics payload: missing event metadata");
      }

      setLiveData(payload);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setError(message);
      // toast.error("Unable to refresh live data", { description: message });
      console.error("Unable to refresh live data:", message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const events = useMemo<AnalyticsData[]>(() => {
    if (liveData) {
      return [liveData, ...alternativeEvents];
    }
    return FALLBACK_EVENTS;
  }, [liveData]);

  const primaryEvent = events[0];

  return {
    events,
    primaryEvent,
    isLoading,
    error,
    isLive: Boolean(liveData),
    refresh: fetchData,
  };
}
