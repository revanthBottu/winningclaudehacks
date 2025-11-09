export interface MarketEvent {
  id: string;
  question: string;
  category: string;
  resolutionDate: string;
  currentProbability: number;
  probabilityChange24h: number;
  volume: number;
  trend: number[];
  lastUpdated: string;
}

export interface Entity {
  id: string;
  name: string;
  role: string;
  mentionCount: number;
  mentionTrend: number;
  sentiment: "positive" | "negative" | "neutral" | "mixed";
  sentimentScore: number;
  recentHighlight: string;
  avatarUrl?: string;
}

export interface TimelineItem {
  id: string;
  timestamp: string;
  type: "news" | "social" | "market" | "reddit_search";
  source: string;
  title: string;
  content: string;
  entityIds: string[];
  engagement?: number;
  url?: string;
}

export interface AnalysisSummary {
  eventId: string;
  headline: string;
  marketSnapshot: string;
  keyFiguresNarrative: string;
  newsNarrative: string;
  inference: string;
  confidence: "high" | "medium" | "low";
  caveats: string[];
  generatedAt: string;
}

export interface AnalyticsData {
  event: MarketEvent;
  entities: Entity[];
  timeline: TimelineItem[];
  summary: AnalysisSummary;
}
