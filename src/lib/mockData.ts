import type { AnalyticsData } from "./types";

const now = new Date();

export const demoData: AnalyticsData = {
  event: {
    id: "event-supreme-court-tariffs",
    question: "Supreme Court rules in favor of Trump's tariffs?",
    category: "Trade & Legal",
    resolutionDate: "2026-03-31",
    currentProbability: 54,
    probabilityChange24h: 1.2,
    volume: 960_000,
    trend: [50, 51, 52, 53, 54, 54, 55],
    lastUpdated: new Date(now.getTime() - 1000 * 60 * 20).toISOString(),
  },
  entities: [
    {
      id: "entity-1",
      name: "United States Steel (X)",
      role: "Steel Manufacturing",
      mentionCount: 92,
      mentionTrend: 3,
      sentiment: "positive",
      sentimentScore: 0.018,
      recentHighlight: "Steel producers rally if tariffs are upheld by the Court.",
    },
    {
      id: "entity-2",
      name: "Walmart (WMT)",
      role: "Retail",
      mentionCount: 78,
      mentionTrend: -2,
      sentiment: "negative",
      sentimentScore: -0.012,
      recentHighlight: "Retailers warn of higher import costs under Section 301 duties.",
    },
    {
      id: "entity-3",
      name: "@USTradeRep",
      role: "Government",
      mentionCount: 6,
      mentionTrend: 2,
      sentiment: "neutral",
      sentimentScore: 0,
      recentHighlight: "Agency defends legality of Trump-era tariffs in court filings.",
    },
    {
      id: "entity-4",
      name: "@SCOTUSblog",
      role: "Legal Analyst",
      mentionCount: 9,
      mentionTrend: 4,
      sentiment: "neutral",
      sentimentScore: 0,
      recentHighlight: "Live-tweeting oral arguments focused on trade authority.",
    },
  ],
  timeline: [
    {
      id: "timeline-1",
      timestamp: new Date("2025-11-07T13:20:00Z").toISOString(),
      type: "news",
      source: "Reuters",
      title: "Supreme Court signals division over presidential tariff powers",
      content:
        "Reuters reports pointed questioning from justices on whether the White House exceeded statutory authority when extending Section 301 tariffs.",
      entityIds: ["entity-1", "entity-2"],
      url: "https://www.reuters.com/legal",
    },
    {
      id: "timeline-2",
      timestamp: new Date("2025-11-06T22:05:00Z").toISOString(),
      type: "news",
      source: "Wall Street Journal",
      title: "Retailers warn of price shock if Trump's China tariffs return",
      content:
        "Trade groups filed briefs arguing a pro-tariff ruling would raise import costs on consumer goods within weeks of the decision.",
      entityIds: ["entity-2"],
      url: "https://www.wsj.com/economy/trade",
    },
    {
      id: "timeline-3",
      timestamp: new Date("2025-11-05T15:11:00Z").toISOString(),
      type: "social",
      source: "Twitter/@USTradeRep",
      title: "Tweet from @USTradeRep",
      content:
        "Section 301 tariffs remain a vital tool for defending American manufacturers. We argued today that the law grants clear authority for action when foreign abuses persist.",
      entityIds: ["entity-3"],
      engagement: 1860,
      url: "https://twitter.com/USTradeRep",
    },
    {
      id: "timeline-4",
      timestamp: new Date("2025-11-05T14:45:00Z").toISOString(),
      type: "social",
      source: "Twitter/@SCOTUSblog",
      title: "Tweet from @SCOTUSblog",
      content:
        "Live: Several conservative justices question whether courts should second-guess tariffs imposed after a USTR investigation into China's practices.",
      entityIds: ["entity-4"],
      engagement: 2410,
      url: "https://twitter.com/SCOTUSblog",
    },
  ],
  summary: {
    eventId: "event-supreme-court-tariffs",
    headline: "Supreme Court rules in favor of Trump's tariffs?",
    marketSnapshot:
      "Trade watchers assign 54% odds that the Supreme Court sides with the administration, as steel names outperform and retailers lobby heavily against renewed duties.",
    keyFiguresNarrative:
      "United States Steel and other producers highlight the upside of tariff protections, while Walmart and retail coalitions warn of higher consumer prices. USTR officials and legal commentators continue shaping the public narrative.",
    newsNarrative:
      "Reuters and the Wall Street Journal emphasise sharp questioning on executive authority and the economic stakes for import-heavy industries if Section 301 tariffs return.",
    inference:
      "Momentum leans slightly toward the tariffs being upheld, but the breadth of business opposition suggests supply-chain hedging will continue until the decision is announced.",
    confidence: "medium",
    caveats: [
      "Fallback scenario; live crawl may surface additional signals.",
      "Court schedule changes could delay resolution beyond Q1 2026.",
      "Corporate earnings guidance could shift sentiment materially.",
    ],
    generatedAt: now.toISOString(),
  },
};

export const alternativeEvents: AnalyticsData[] = [
  {
    event: {
      id: "event-fed-rate-cut",
      question: "Will the Fed cut rates at the March 2026 meeting?",
      category: "Monetary Policy",
      resolutionDate: "2026-03-18",
      currentProbability: 42,
      probabilityChange24h: -1.5,
      volume: 1_240_000,
      trend: [45, 44, 43, 43, 42, 42, 41],
      lastUpdated: new Date(now.getTime() - 1000 * 60 * 45).toISOString(),
    },
    entities: [
      {
        id: "event-2-entity-1",
        name: "10Y Treasury Yield",
        role: "Rates Benchmark",
        mentionCount: 64,
        mentionTrend: -4,
        sentiment: "neutral",
        sentimentScore: 0,
        recentHighlight: "Yield slipped to 3.65% on softer ISM services print.",
      },
      {
        id: "event-2-entity-2",
        name: "Core PCE",
        role: "Inflation Gauge",
        mentionCount: 88,
        mentionTrend: -1,
        sentiment: "neutral",
        sentimentScore: 0,
        recentHighlight: "Inflation eased to 2.6% year over year, reinforcing dovish bets.",
      },
      {
        id: "event-2-entity-3",
        name: "@federalreserve",
        role: "Central Bank",
        mentionCount: 11,
        mentionTrend: 1,
        sentiment: "neutral",
        sentimentScore: 0,
        recentHighlight: "Fed officials reiterate a data-dependent stance ahead of March.",
      },
    ],
    timeline: [
      {
        id: "event-2-timeline-1",
        timestamp: new Date("2025-11-01T14:00:00Z").toISOString(),
        type: "news",
        source: "Bloomberg",
        title: "Futures price in 40% chance of March rate cut after soft data",
        content:
          "Bloomberg notes traders are leaning toward a March move as growth indicators cool and inflation continues to moderate.",
        entityIds: ["event-2-entity-1", "event-2-entity-2"],
      },
      {
        id: "event-2-timeline-2",
        timestamp: new Date("2025-10-30T18:30:00Z").toISOString(),
        type: "social",
        source: "Twitter/@NickTimiraos",
        title: "Tweet from @NickTimiraos",
        content:
          "Powell signalled patience, but staff projections still pencil in at least one cut during the first half of 2026 if inflation behaves.",
        entityIds: ["event-2-entity-3"],
        engagement: 1240,
        url: "https://twitter.com/NickTimiraos",
      },
    ],
    summary: {
      eventId: "event-fed-rate-cut",
      headline: "Fed policy path into March meeting",
      marketSnapshot:
        "Swap pricing implies a 42% chance of a March rate cut amid cooling inflation and softer services data.",
      keyFiguresNarrative:
        "Bond desks flag sliding Treasury yields, while core PCE trends keep traders leaning modestly dovish as the FOMC reaffirms data dependence.",
      newsNarrative:
        "Bloomberg coverage and Fed watchers point to growing expectations for one cut in the first half of 2026 if inflation progress holds.",
      inference:
        "Traders remain split, but price action in rates markets shows the bar for easing is lowering as growth indicators cool.",
      confidence: "medium",
      caveats: [
        "Labor-market surprises could reprice expectations quickly.",
        "Energy shocks remain an upside inflation risk.",
        "Forward guidance from Chair Powell could change tone abruptly.",
      ],
      generatedAt: now.toISOString(),
    },
  },
  {
    event: {
      id: "event-eu-ai-act",
      question: "EU passes AI Act enforcement package by Q2 2026?",
      category: "Tech Regulation",
      resolutionDate: "2026-06-30",
      currentProbability: 63,
      probabilityChange24h: 2,
      volume: 540_000,
      trend: [57, 59, 60, 61, 62, 63, 63],
      lastUpdated: new Date(now.getTime() - 1000 * 60 * 30).toISOString(),
    },
    entities: [
      {
        id: "event-3-entity-1",
        name: "European Commission",
        role: "Regulator",
        mentionCount: 52,
        mentionTrend: 5,
        sentiment: "neutral",
        sentimentScore: 0,
        recentHighlight: "Commission negotiators closed key liability gaps in latest draft.",
      },
      {
        id: "event-3-entity-2",
        name: "SAP (SAP)",
        role: "Enterprise Software",
        mentionCount: 34,
        mentionTrend: 3,
        sentiment: "positive",
        sentimentScore: 0.011,
        recentHighlight: "European vendors expect certification demand to boost platform revenue.",
      },
      {
        id: "event-3-entity-3",
        name: "@EUparliament",
        role: "Legislative Body",
        mentionCount: 12,
        mentionTrend: 1,
        sentiment: "neutral",
        sentimentScore: 0,
        recentHighlight: "MEPs outline final compromises on biometric surveillance limits.",
      },
    ],
    timeline: [
      {
        id: "event-3-timeline-1",
        timestamp: new Date("2025-11-03T10:00:00Z").toISOString(),
        type: "news",
        source: "Financial Times",
        title: "EU lawmakers near deal on AI Act enforcement",
        content:
          "FT reports negotiators bridged gaps on liability and enforcement, clearing the way for a plenary vote early next year.",
        entityIds: ["event-3-entity-1", "event-3-entity-2"],
      },
      {
        id: "event-3-timeline-2",
        timestamp: new Date("2025-11-02T16:12:00Z").toISOString(),
        type: "social",
        source: "Twitter/@vestager",
        title: "Tweet from @vestager",
        content:
          "Pleased to see progress on the AI Act enforcement toolbox. Clear guardrails will foster innovation while protecting fundamental rights.",
        entityIds: ["event-3-entity-1", "event-3-entity-3"],
        engagement: 860,
        url: "https://twitter.com/vestager",
      },
    ],
    summary: {
      eventId: "event-eu-ai-act",
      headline: "EU AI Act enforcement outlook",
      marketSnapshot:
        "Negotiators are close to a deal, leaving markets pricing a 63% chance the enforcement package clears by Q2 2026.",
      keyFiguresNarrative:
        "European regulators and enterprise software vendors highlight opportunity from certification requirements, while large platforms prepare for compliance costs.",
      newsNarrative:
        "Financial Times coverage and EU officials note that compromises on liability and biometric limits have removed key blockers to passage.",
      inference:
        "Momentum favours approval, though late-stage lobbying and upcoming national elections could still alter the timeline.",
      confidence: "medium",
      caveats: [
        "Implementation timelines remain fluid pending committee review.",
        "Member state elections could delay ratification.",
        "Industry pressure may soften enforcement language before the final vote.",
      ],
      generatedAt: now.toISOString(),
    },
  },
];
