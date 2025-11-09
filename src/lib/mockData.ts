import type { AnalyticsData } from './types'

export const demoData: AnalyticsData = {
  event: {
    id: 'event-1',
    question: 'Will the Federal Reserve cut interest rates by at least 50 basis points in Q1 2025?',
    category: 'Economics',
    resolutionDate: '2025-03-31',
    currentProbability: 67,
    probabilityChange24h: 5.2,
    volume: 2847593,
    trend: [58, 59, 61, 62, 63, 65, 67],
    lastUpdated: new Date(Date.now() - 1000 * 60 * 15).toISOString()
  },
  entities: [
    {
      id: 'entity-1',
      name: 'Jerome Powell',
      role: 'Federal Reserve Chair',
      mentionCount: 8234,
      mentionTrend: 32,
      sentiment: 'neutral',
      sentimentScore: 0.08,
      recentHighlight: 'Recent speech emphasized data-dependent approach to monetary policy',
      avatarUrl: undefined
    },
    {
      id: 'entity-2',
      name: 'Elizabeth Warren',
      role: 'U.S. Senator',
      mentionCount: 4821,
      mentionTrend: 87,
      sentiment: 'positive',
      sentimentScore: 0.64,
      recentHighlight: 'Publicly called for aggressive rate cuts to support economic growth',
      avatarUrl: undefined
    },
    {
      id: 'entity-3',
      name: 'Treasury Department',
      role: 'Federal Agency',
      mentionCount: 3156,
      mentionTrend: -12,
      sentiment: 'mixed',
      sentimentScore: -0.05,
      recentHighlight: 'Released mixed economic indicators in latest quarterly report',
      avatarUrl: undefined
    },
    {
      id: 'entity-4',
      name: 'Wall Street Journal',
      role: 'Media Outlet',
      mentionCount: 2943,
      mentionTrend: 45,
      sentiment: 'negative',
      sentimentScore: -0.42,
      recentHighlight: 'Published investigation into inflation persistence concerns',
      avatarUrl: undefined
    },
    {
      id: 'entity-5',
      name: 'Federal Open Market Committee',
      role: 'Policy Committee',
      mentionCount: 2187,
      mentionTrend: 18,
      sentiment: 'neutral',
      sentimentScore: 0.12,
      recentHighlight: 'Upcoming meeting scheduled for mid-March draws attention',
      avatarUrl: undefined
    }
  ],
  timeline: [
    {
      id: 'timeline-1',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
      type: 'social',
      source: 'Twitter/X',
      title: 'Viral thread analyzing recent inflation data',
      content: 'Popular economics commentator @EconAnalyst shared detailed thread breaking down why recent CPI data suggests Fed may need to act more aggressively. Thread received 47k likes and 12k retweets, significantly moving market sentiment.',
      entityIds: ['entity-1', 'entity-5'],
      engagement: 59000,
      url: undefined
    },
    {
      id: 'timeline-2',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 6).toISOString(),
      type: 'news',
      source: 'Bloomberg',
      title: 'Senator Warren Intensifies Pressure on Federal Reserve',
      content: 'In a strongly worded letter to Chair Powell, Senator Warren argued that maintaining current rates risks unnecessary economic hardship. The letter, co-signed by 8 other senators, explicitly calls for "no less than 50 basis points" in cuts.',
      entityIds: ['entity-1', 'entity-2'],
      engagement: undefined,
      url: undefined
    },
    {
      id: 'timeline-3',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 12).toISOString(),
      type: 'market',
      source: 'Market Data',
      title: 'Probability spike: +4.8 points in 2 hours',
      content: 'Market saw rapid movement from 60.2% to 65% between 9 AM and 11 AM EST, coinciding with leaked FOMC meeting notes suggesting dovish shift among committee members.',
      entityIds: ['entity-5'],
      engagement: undefined,
      url: undefined
    },
    {
      id: 'timeline-4',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 18).toISOString(),
      type: 'news',
      source: 'Wall Street Journal',
      title: 'Investigation: Inflation Proves More Persistent Than Expected',
      content: 'WSJ analysis of sector-by-sector data reveals inflation remains sticky in key areas, potentially complicating Fed decision-making. Article questions whether aggressive cuts are appropriate given mixed signals.',
      entityIds: ['entity-4', 'entity-1'],
      engagement: undefined,
      url: undefined
    },
    {
      id: 'timeline-5',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
      type: 'social',
      source: 'Reddit',
      title: 'r/Economics megathread on Fed rate speculation',
      content: 'Popular discussion thread with over 3,200 comments analyzing historical precedents and debating likelihood of 50+ bps cut. Top comments emphasize political pressure as key factor.',
      entityIds: ['entity-1', 'entity-2', 'entity-5'],
      engagement: 15600,
      url: undefined
    },
    {
      id: 'timeline-6',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 30).toISOString(),
      type: 'news',
      source: 'Reuters',
      title: 'Treasury Report Shows Slowing Economic Indicators',
      content: 'Latest Treasury Department economic bulletin reveals softening in multiple sectors, lending credibility to arguments for more accommodative monetary policy. However, report includes caveats about data volatility.',
      entityIds: ['entity-3', 'entity-1'],
      engagement: undefined,
      url: undefined
    },
    {
      id: 'timeline-7',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 36).toISOString(),
      type: 'social',
      source: 'Twitter/X',
      title: 'Powell speech excerpts go viral',
      content: 'Key quotes from Chair Powell\'s testimony before Senate Banking Committee are widely shared and debated. Parsing of language around "data dependency" and "policy flexibility" drives speculation about March meeting.',
      entityIds: ['entity-1'],
      engagement: 28400,
      url: undefined
    }
  ],
  summary: {
    eventId: 'event-1',
    headline: 'Market probability rises to 67% (+5.2 pts) as political pressure mounts on Fed; Senator Warren mentions surge 87% in 24h',
    marketSnapshot: 'The prediction market currently prices a 67% probability of a 50+ basis point rate cut in Q1 2025, up 5.2 percentage points from yesterday. Trading volume of $2.85M indicates strong participant confidence. The 7-day trend shows steady upward movement from 58% to current levels.',
    keyFiguresNarrative: 'Federal Reserve Chair Jerome Powell (8.2k mentions, +32%) remains the central figure, with market participants closely parsing his recent testimony for policy signals. Senator Elizabeth Warren (4.8k mentions, +87%) has emerged as the fastest-trending entity following her public letter demanding aggressive rate cuts. The Wall Street Journal (2.9k mentions, +45%) is driving counter-narrative with investigation highlighting inflation persistence concerns.',
    newsNarrative: 'Multiple converging narratives are shaping market sentiment. A viral social media analysis of inflation data (59k engagement) argued for Fed urgency, driving retail trader activity. Senator Warren\'s letter co-signed by 8 senators added political dimension to the discourse. Meanwhile, WSJ\'s investigation into sticky inflation introduces uncertainty, though market has largely discounted this bearish signal. Leaked FOMC notes suggesting dovish committee shift catalyzed the largest single-day probability jump.',
    inference: 'The market movement appears driven by three reinforcing factors: (1) Political pressure from Senate Democrats creates public expectation of accommodation, (2) Leaked committee sentiment suggests internal Fed alignment toward cuts, and (3) Social amplification of pro-cut arguments dominates discourse despite mixed economic data. The 87% surge in Warren mentions coinciding with +5.2pt market move suggests political narrative is currently outweighing technical economic analysis. Watch for: Chair Powell\'s next public appearance, additional FOMC member statements, and reaction to next CPI release.',
    confidence: 'medium',
    caveats: [
      'Social media data may reflect coordinated amplification rather than organic sentiment',
      'Prediction markets can be influenced by large traders with non-public information',
      'Political pressure does not guarantee Fed policy action given institutional independence',
      'Sample may over-represent politically engaged users vs. professional economists',
      'Leaked FOMC notes authenticity has not been independently verified'
    ],
    generatedAt: new Date().toISOString()
  }
}

export const alternativeEvents: AnalyticsData[] = [
  {
    event: {
      id: 'event-2',
      question: 'Will a major tech company announce AGI breakthrough before June 2025?',
      category: 'Technology',
      resolutionDate: '2025-06-30',
      currentProbability: 23,
      probabilityChange24h: -3.8,
      volume: 1543892,
      trend: [31, 29, 27, 26, 25, 24, 23],
      lastUpdated: new Date(Date.now() - 1000 * 60 * 45).toISOString()
    },
    entities: [
      {
        id: 'entity-2-1',
        name: 'Sam Altman',
        role: 'OpenAI CEO',
        mentionCount: 12453,
        mentionTrend: -18,
        sentiment: 'neutral',
        sentimentScore: 0.02,
        recentHighlight: 'Downplayed AGI timeline in recent podcast appearance',
        avatarUrl: undefined
      },
      {
        id: 'entity-2-2',
        name: 'Demis Hassabis',
        role: 'Google DeepMind CEO',
        mentionCount: 6821,
        mentionTrend: 12,
        sentiment: 'positive',
        sentimentScore: 0.34,
        recentHighlight: 'Published research paper on advanced reasoning systems',
        avatarUrl: undefined
      },
      {
        id: 'entity-2-3',
        name: 'Yann LeCun',
        role: 'Meta Chief AI Scientist',
        mentionCount: 5234,
        mentionTrend: 52,
        sentiment: 'negative',
        sentimentScore: -0.51,
        recentHighlight: 'Criticized "AGI hype cycle" in viral Twitter thread',
        avatarUrl: undefined
      }
    ],
    timeline: [
      {
        id: 'timeline-2-1',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 4).toISOString(),
        type: 'social',
        source: 'Twitter/X',
        title: 'Yann LeCun\'s thread on AGI skepticism goes viral',
        content: 'Meta\'s Chief AI Scientist posted detailed critique of current AGI definitions and timelines, arguing that fundamental architectural breakthroughs are still needed. Thread gained 82k likes.',
        entityIds: ['entity-2-3'],
        engagement: 82000
      },
      {
        id: 'timeline-2-2',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 8).toISOString(),
        type: 'news',
        source: 'The Information',
        title: 'OpenAI Insiders: AGI Timeline Pushed Back Internally',
        content: 'Sources familiar with internal planning say OpenAI has quietly extended its AGI development timeline, citing need for additional safety research and computational infrastructure.',
        entityIds: ['entity-2-1'],
        engagement: undefined
      }
    ],
    summary: {
      eventId: 'event-2',
      headline: 'Market probability drops to 23% (-3.8 pts) as AI leaders temper AGI expectations',
      marketSnapshot: 'Prediction market now assigns 23% probability to major AGI announcement before June 2025, declining from 27% yesterday amid skeptical commentary from industry leaders.',
      keyFiguresNarrative: 'The discourse is split between optimists and skeptics, with Meta\'s Yann LeCun (+52% mentions) leading the skeptical camp through viral critiques of current approaches.',
      newsNarrative: 'Recent insider reports suggest longer timelines at leading AI labs, contradicting earlier optimistic projections.',
      inference: 'Market is responding to reality check from technical leaders who understand the challenges. The hype cycle appears to be cooling.',
      confidence: 'medium',
      caveats: [
        'AGI definition remains ambiguous and subjective',
        'Companies may have strategic incentive to downplay timelines',
        'Breakthrough could occur unexpectedly from unforeseen research direction'
      ],
      generatedAt: new Date().toISOString()
    }
  }
]
