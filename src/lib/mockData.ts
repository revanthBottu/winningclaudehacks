import type { AnalyticsData } from './types'

export const demoData: AnalyticsData = {
  event: {
    id: 'event-1',
    question: '# of views of next MrBeast video on day 1?',
    category: 'Content Creator',
    resolutionDate: '2025-12-31',
    currentProbability: 65,
    probabilityChange24h: 2.5,
    volume: 1847593,
    trend: [60, 61, 62, 63, 64, 65, 65],
    lastUpdated: new Date(Date.now() - 1000 * 60 * 15).toISOString()
  },
  entities: [
    {
      id: 'entity-1',
      name: 'Alphabet Inc (GOOG)',
      role: 'Internet Content & Information',
      mentionCount: 110,
      mentionTrend: -1,
      sentiment: 'negative',
      sentimentScore: -0.019765996379828038,
      recentHighlight: 'Stock price: $279.70 (-1.98%)',
      avatarUrl: undefined
    },
    {
      id: 'entity-2',
      name: 'Meta Platforms (META)',
      role: 'Internet Content & Information',
      mentionCount: 120,
      mentionTrend: 0,
      sentiment: 'positive',
      sentimentScore: 0.004475393414547423,
      recentHighlight: 'Stock price: $621.71 (+0.45%)',
      avatarUrl: undefined
    },
    {
      id: 'entity-3',
      name: 'Snap Inc (SNAP)',
      role: 'Internet Content & Information',
      mentionCount: 130,
      mentionTrend: 2,
      sentiment: 'positive',
      sentimentScore: 0.024968789013732964,
      recentHighlight: 'Stock price: $8.21 (+2.50%)',
      avatarUrl: undefined
    }
  ],
  timeline: [
    {
      id: 'timeline-1',
      timestamp: new Date('2025-11-08T18:10:42.873192').toISOString(),
      type: 'news',
      source: 'BBC',
      title: 'MrBeast reveals he made $250,000 from X video - BBC News',
      content: 'MrBeast, one of YouTube\'s biggest stars, revealed the earnings from his first video on X (formerly Twitter). The content creator shared detailed insights into platform monetization and audience engagement across different social media platforms.',
      entityIds: ['entity-1'],
      engagement: undefined,
      url: 'https://www.bbc.com/news/technology-68061020.amp'
    },
    {
      id: 'timeline-2',
      timestamp: new Date('2025-11-08T18:10:42.873205').toISOString(),
      type: 'news',
      source: 'CBS News',
      title: 'Election Day 2025 live updates as voters weigh in on key state and local races',
      content: 'Major tech platforms including YouTube and social media companies face scrutiny over content moderation policies as high-profile creators navigate election coverage guidelines.',
      entityIds: ['entity-1'],
      engagement: undefined,
      url: 'https://www.cbsnews.com/live-updates/election-day-2025-voting-results/'
    },
    {
      id: 'timeline-3',
      timestamp: new Date('2025-11-08T18:10:42.873210').toISOString(),
      type: 'news',
      source: 'USA Today',
      title: 'MrBeast burning house YouTube competition video draws backlash',
      content: 'Content creator MrBeast faces criticism over a controversial video featuring a burning house competition. The incident highlights ongoing debates about content creator responsibility and platform policies regarding extreme stunts.',
      entityIds: ['entity-1'],
      engagement: undefined,
      url: 'https://www.usatoday.com/story/entertainment/celebrities/2025/09/30/mrbeast-burning-house-video-controversy/86435344007/'
    }
  ],
  summary: {
    eventId: 'event-1',
    headline: 'Analysis of # of views of next MrBeast video on day 1?',
    marketSnapshot: 'Analyzed 0 Twitter accounts, 3 articles, and 3 stocks. Tech stocks show mixed sentiment with Alphabet (GOOG) down 1.98%, Meta (META) up 0.45%, and Snap (SNAP) up 2.50%. Content creator news dominated by MrBeast monetization discussions and platform policy debates.',
    keyFiguresNarrative: 'Alphabet Inc (GOOG) at $279.70 shows negative sentiment (-1.98%) with 110 mentions. Meta Platforms (META) at $621.71 demonstrates slight positive momentum (+0.45%) with 120 mentions. Snap Inc (SNAP) at $8.21 leads with strongest gains (+2.50%) and 130 mentions, suggesting growing interest in content creator platforms.',
    newsNarrative: 'MrBeast\'s $250,000 earnings from X video reveal platform monetization strategies. Election Day coverage highlights tech platform content moderation challenges. Controversial burning house competition video sparks debate about creator responsibility and platform policies. Three major news outlets (BBC, CBS, USA Today) focus on content creator economy and social media dynamics.',
    inference: 'Market shows interest in content creator metrics and platform performance. Tech stocks tied to social media and content distribution show mixed but generally positive sentiment. MrBeast viewership predictions likely influenced by recent monetization news and platform engagement data. Content creator economy remains active topic across news and financial markets.',
    confidence: 'medium',
    caveats: [
      'Limited historical data available',
      'Prediction markets can be volatile',
      'External factors may influence outcomes',
      'Stock data represents single snapshot in time',
      'News coverage limited to 3 articles from test run'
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
