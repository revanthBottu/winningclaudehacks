import { useCallback, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";

import type { AnalyticsData } from "@/lib/types";
import { alternativeEvents, demoData } from "@/lib/mockData";

const DATA_ENDPOINT = "/data/frontend_data.json";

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
      toast.error("Unable to refresh live data", { description: message });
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
