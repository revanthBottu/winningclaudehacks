# Planning Guide

A prediction market analytics dashboard that synthesizes market sentiment, entity mentions, and narrative trends to provide actionable intelligence summaries for decision-makers monitoring prediction market events.

**Experience Qualities**:
1. **Insightful** - Surfaces meaningful patterns and connections between market movements and social signals that would be difficult to spot manually
2. **Authoritative** - Presents data with professional clarity and precision, establishing trust through transparent sourcing and confidence metrics
3. **Efficient** - Enables rapid comprehension of complex multi-source data through smart visual hierarchy and progressive disclosure

**Complexity Level**: Light Application (multiple features with basic state)
  - Multiple coordinated views (market snapshot, entity tracking, timeline, narrative summary) with state management for filtering and drill-down interactions

## Essential Features

### Market Probability Tracker
- **Functionality**: Displays current market probability with historical trend visualization
- **Purpose**: Provides immediate context on market state and recent movement patterns
- **Trigger**: Automatic on page load; updates when user selects different event
- **Progression**: Event selection → Probability display with trend indicator → Sparkline chart showing 7-day history → Change percentage with directional indicator
- **Success criteria**: User can identify current probability and direction/magnitude of recent change within 2 seconds

### Key Entity Monitor
- **Functionality**: Lists top entities (people/orgs) with mention volumes, sentiment scores, and trending indicators
- **Trigger**: Automatic based on current event selection
- **Progression**: Entity extraction from data → Ranking by relevance score → Display with role, mention count, sentiment badge → Click entity → Drill-down to mention details
- **Success criteria**: User can identify which 3-5 figures are driving conversation and their sentiment direction

### Narrative Timeline
- **Functionality**: Chronological feed of significant news/social events with timestamps and source attribution
- **Purpose**: Connects market movements to real-world events and discussions
- **Trigger**: Automatic display; filterable by entity or source type
- **Progression**: Event list loaded → Sort by recency → Display with timestamp and source icon → User filters by entity → Timeline updates → Click item → Expand for full context
- **Success criteria**: User can trace a market movement to a specific news event or social spike within the timeline

### AI-Generated Summary
- **Functionality**: Natural language summary explaining current market state, key drivers, and outlook
- **Purpose**: Provides narrative synthesis that connects disparate data points into coherent insight
- **Trigger**: Generated on event selection; regenerate button available
- **Progression**: User views event → Summary displays with sections (market state, key figures, recent developments, inference) → User reads structured narrative → Optionally export as JSON
- **Success criteria**: Summary accurately reflects top entities, recent spikes, and provides plausible market movement explanation

### Data Confidence Indicators
- **Functionality**: Visual badges and tooltips indicating data quality, freshness, and caveats
- **Purpose**: Maintains transparency about limitations and prevents over-confidence in noisy data
- **Trigger**: Displays alongside all data points
- **Progression**: Hover over confidence badge → Tooltip explains data source, sample size, potential biases → User calibrates trust
- **Success criteria**: Users understand data limitations before making judgments

### Interactive Analytics Chatbot
- **Functionality**: AI-powered chat interface that answers questions about the market data, summaries, and analytics
- **Purpose**: Helps users understand complex market insights, entity relationships, and trends through conversational interaction
- **Trigger**: Click floating chat button in bottom-right corner
- **Progression**: User opens chat → Welcome message with suggested questions → User types question about market data → AI analyzes context and provides explanation → Conversation continues with follow-up questions
- **Success criteria**: Users can ask natural language questions about any aspect of the dashboard and receive accurate, contextual answers based on the displayed data

## Edge Case Handling

- **No entity mentions** - Display "Insufficient data" state with explanation and suggestion to check back later
- **Market manipulation suspected** - Show warning banner with elevated confidence indicator when unusual volume/movement patterns detected
- **Sentiment analysis ambiguity** - Mark entities with "Mixed sentiment" badge when positive/negative signals are balanced
- **Data staleness** - Gray out sections and show "Last updated X hours ago" when data hasn't refreshed recently
- **Entity disambiguation errors** - Provide "Report issue" link on entities that may be incorrectly merged/split

## Design Direction

The design should evoke the precision and authority of professional financial terminals (Bloomberg, Reuters) while maintaining modern minimalist aesthetics - clean data visualization, purposeful use of color to indicate sentiment and movement direction, and generous whitespace to prevent cognitive overload. The interface should feel analytical and trustworthy rather than gamified or speculative, with a balanced approach that showcases rich information density without visual clutter.

## Color Selection

**Triadic** (market sentiment: bullish green, bearish red, neutral blue) - Using a modified triadic scheme where green/red indicate directional market movement and sentiment polarity, while blue serves as the neutral informational color for stable data and UI chrome. This creates clear visual language for "up/positive", "down/negative", and "neutral/informational" states.

- **Primary Color**: Deep slate blue `oklch(0.25 0.02 250)` - Communicates professional authority and analytical focus, used for main UI structure and navigation
- **Secondary Colors**: 
  - Muted charcoal `oklch(0.35 0.01 250)` for secondary UI elements and less prominent data
  - Light slate `oklch(0.92 0.01 250)` for card backgrounds and subtle differentiation
- **Accent Color**: Electric cyan `oklch(0.70 0.15 210)` for interactive elements, selected states, and drawing attention to key data points
- **Sentiment Colors**:
  - Bullish green `oklch(0.65 0.18 145)` for positive sentiment and upward movement
  - Bearish red `oklch(0.60 0.20 25)` for negative sentiment and downward movement
- **Foreground/Background Pairings**:
  - Background (Soft white `oklch(0.98 0 0)`): Deep slate foreground `oklch(0.25 0.02 250)` - Ratio 11.2:1 ✓
  - Card (Light slate `oklch(0.92 0.01 250)`): Deep slate foreground `oklch(0.25 0.02 250)` - Ratio 9.1:1 ✓
  - Primary (Deep slate `oklch(0.25 0.02 250)`): White text `oklch(0.98 0 0)` - Ratio 11.2:1 ✓
  - Secondary (Muted charcoal `oklch(0.35 0.01 250)`): White text `oklch(0.98 0 0)` - Ratio 8.4:1 ✓
  - Accent (Electric cyan `oklch(0.70 0.15 210)`): Deep slate text `oklch(0.25 0.02 250)` - Ratio 4.9:1 ✓
  - Bullish (Green `oklch(0.65 0.18 145)`): White text `oklch(0.98 0 0)` - Ratio 4.7:1 ✓
  - Bearish (Red `oklch(0.60 0.20 25)`): White text `oklch(0.98 0 0)` - Ratio 4.6:1 ✓

## Font Selection

Typography should balance analytical precision with modern readability - a technical sans-serif for data/numbers paired with a humanist sans-serif for narrative text creates clear functional distinction between quantitative and qualitative information.

**Primary**: Inter (headings, UI labels, numeric data) - Clean, highly legible, excellent for dense information
**Secondary**: Source Sans Pro (body text, summaries) - Slightly warmer, more approachable for longer reading

- **Typographic Hierarchy**:
  - H1 (Event Title): Inter Bold / 32px / -0.02em letter-spacing / 1.2 line-height
  - H2 (Section Headers): Inter Semibold / 20px / -0.01em letter-spacing / 1.3 line-height
  - H3 (Subsection/Entity Names): Inter Medium / 16px / normal letter-spacing / 1.4 line-height
  - Body (Summary Text): Source Sans Pro Regular / 15px / normal letter-spacing / 1.6 line-height
  - Data Labels: Inter Medium / 13px / normal letter-spacing / 1.3 line-height
  - Numeric Data: Inter Semibold / 24px / -0.01em letter-spacing / 1.2 line-height (for key metrics)
  - Small Data: Inter Regular / 14px / normal letter-spacing / 1.4 line-height (for secondary metrics)
  - Captions/Metadata: Inter Regular / 12px / normal letter-spacing / 1.4 line-height / muted color

## Animations

Animations should feel analytical and precise - quick, purposeful transitions that guide attention to data changes without feeling playful or decorative. Movement should reinforce causality (e.g., timeline events sliding in chronologically) and state changes (e.g., probability updates with directional motion).

- **Purposeful Meaning**: Upward/downward slide animations when probability changes to reinforce direction; pulse effect on entities when mention spikes detected; smooth height transitions when expanding timeline items to maintain spatial continuity
- **Hierarchy of Movement**: Critical market probability changes animate prominently (300ms with bounce); entity list reordering animates smoothly (250ms ease-out); background data refreshes are subtle (200ms fade)

## Component Selection

- **Components**:
  - `Card` - Main container for market snapshot, entity list, timeline, summary sections, chatbot window; use elevated shadow variant for hierarchy
  - `Badge` - Sentiment indicators (positive/negative/neutral), trending flags, confidence levels, source types, suggested questions
  - `Tabs` - Switch between different events or time ranges; use underline variant for clean look
  - `ScrollArea` - Entity list, timeline, and chatbot messages when content exceeds viewport
  - `Separator` - Divide sections within cards without heavy visual weight
  - `Button` - Refresh data, export JSON, drill-down actions, chat toggle, send message; use ghost variant for secondary actions
  - `Tooltip` - Confidence explanations, data freshness, metric definitions
  - `Progress` - Probability visualization (0-100%), sentiment distribution bars
  - `Alert` - Data staleness warnings, manipulation detection flags
  - `Collapsible` - Expandable timeline items, detailed entity mentions
  - `Input` - Chatbot message input field

- **Customizations**:
  - Custom probability meter component (large circular or horizontal bar showing 0-100% with color gradient)
  - Custom sparkline chart component for 7-day trend (mini line chart, 60px height)
  - Custom entity card with avatar/icon, name, role, metrics grid, and trending indicator
  - Custom timeline item with timestamp axis, event card, and connecting lines
  - Custom chatbot window with floating toggle button, message bubbles, typing indicators, and suggested question pills

- **States**:
  - Buttons: Default (ghost), hover (subtle background), active (accent tint), disabled (muted)
  - Entity cards: Default, hover (elevated), selected (accent border), loading (skeleton)
  - Timeline items: Collapsed (preview), expanded (full text), filtered out (reduced opacity)
  - Data sections: Loading (skeleton), loaded, error (alert), stale (grayed)

- **Icon Selection**:
  - `TrendUp`/`TrendDown` - Market and sentiment direction
  - `Users` - Entity/people mentions
  - `Newspaper` - News source items
  - `ChatCircle` - Social media source items and chatbot icon
  - `Warning` - Confidence alerts and caveats
  - `ArrowClockwise` - Refresh data action
  - `Export` - JSON export action
  - `Info` - Tooltip triggers for explanations
  - `CaretUp`/`CaretDown` - Collapsible sections
  - `Pulse` - Live/recent activity indicator
  - `PaperPlaneRight` - Send message in chatbot
  - `Sparkle` - AI/chatbot indicators

- **Spacing**:
  - Page margins: `p-6` (24px) on mobile, `p-8` (32px) on desktop
  - Card padding: `p-6` internal, `gap-6` between cards
  - Section spacing: `gap-4` between related elements, `gap-8` between major sections
  - List items: `gap-3` for tight lists (entities), `gap-4` for timeline items
  - Inline metrics: `gap-2` between label and value

- **Mobile**:
  - Stack all cards vertically on mobile (single column)
  - Collapse entity cards to show only top 3 by default with "Show more" button
  - Timeline switches to compact view with abbreviated timestamps
  - Probability meter shifts from horizontal to vertical circular gauge
  - Tabs become scrollable horizontal list
  - Summary text remains full-width but with adjusted typography scale (smaller headers)
