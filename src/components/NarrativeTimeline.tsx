import { useState } from "react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Newspaper,
  ChatCircle,
  TrendUp,
  CaretDown,
  CaretUp,
  MagnifyingGlass,
  PlayCircle,
} from "@phosphor-icons/react";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import type { TimelineItem as TimelineItemType } from "@/lib/types";

interface NarrativeTimelineProps {
  timeline: TimelineItemType[];
}

export function NarrativeTimeline({ timeline }: NarrativeTimelineProps) {
  return (
    <Card className="p-6">
      <div className="flex items-center gap-2 mb-6">
        <Newspaper className="text-primary" size={24} weight="duotone" />
        <h2 className="text-xl font-semibold text-foreground font-data">
          Narrative Timeline
        </h2>
      </div>

      <ScrollArea className="h-[600px] pr-4">
        <div className="relative">
          <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-border" />

          <div className="space-y-6">
            {timeline.map((item, index) => (
              <TimelineItem
                key={item.id}
                item={item}
                isLast={index === timeline.length - 1}
              />
            ))}
          </div>
        </div>
      </ScrollArea>
    </Card>
  );
}

function TimelineItem({
  item,
  isLast,
}: {
  item: TimelineItemType;
  isLast: boolean;
}) {
  const [isOpen, setIsOpen] = useState(false);

  const getTypeIcon = () => {
    switch (item.type) {
      case "news":
        return (
          <Newspaper size={20} weight="duotone" className="text-primary" />
        );
      case "social":
        return (
          <ChatCircle size={20} weight="duotone" className="text-accent" />
        );
      case "market":
        return <TrendUp size={20} weight="duotone" className="text-bullish" />;
      case "reddit_search":
        return (
          <MagnifyingGlass
            size={20}
            weight="duotone"
            className="text-orange-500"
          />
        );
      default:
        return (
          <ChatCircle size={20} weight="duotone" className="text-accent" />
        );
    }
  };

  const getTypeBadge = () => {
    const variants: Record<string, { bg: string; text: string }> = {
      news: { bg: "bg-primary/10", text: "text-primary" },
      social: { bg: "bg-accent/10", text: "text-accent" },
      market: { bg: "bg-bullish/10", text: "text-bullish" },
      reddit_search: { bg: "bg-orange-500/10", text: "text-orange-500" },
    };
    const variant = variants[item.type] || variants.social;
    return (
      <Badge
        variant="outline"
        className={`${variant.bg} ${variant.text} border-0 font-data text-xs`}
      >
        {item.type === "reddit_search"
          ? "REDDIT SEARCH"
          : item.type.toUpperCase()}
      </Badge>
    );
  };

  const timeAgo = (isoString: string) => {
    const hours = Math.floor(
      (Date.now() - new Date(isoString).getTime()) / 3600000
    );
    if (hours < 1) return "Just now";
    if (hours < 24) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    return `${days}d ago`;
  };

  const formatEngagement = (engagement?: number) => {
    if (!engagement) return null;
    if (engagement >= 1000) {
      return `${(engagement / 1000).toFixed(1)}k engagements`;
    }
    return `${engagement} engagements`;
  };

  const hasMediaLink = (content: string) => {
    return content.includes("t.co/") || content.includes("pic.twitter.com");
  };

  return (
    <div className="relative pl-14">
      <div className="absolute left-0 top-0 w-12 h-12 rounded-full bg-background border-2 border-border flex items-center justify-center z-10">
        {getTypeIcon()}
      </div>

      <Collapsible open={isOpen} onOpenChange={setIsOpen}>
        <div className="bg-background border border-border rounded-lg overflow-hidden hover:border-accent/50 transition-colors">
          <CollapsibleTrigger className="w-full text-left p-4 hover:bg-accent/5 transition-colors">
            <div className="flex items-start justify-between gap-3">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2 flex-wrap">
                  {getTypeBadge()}
                  <span className="text-xs text-muted-foreground font-data">
                    {item.source}
                  </span>
                  <span className="text-xs text-muted-foreground font-data">
                    •
                  </span>
                  <span className="text-xs text-muted-foreground font-data">
                    {timeAgo(item.timestamp)}
                  </span>
                </div>
                <h3 className="font-semibold text-foreground font-data mb-1">
                  {item.title}
                </h3>
                {!isOpen && (
                  <p className="text-sm text-muted-foreground line-clamp-2">
                    {item.content}
                  </p>
                )}
              </div>
              <div className="flex-shrink-0">
                {isOpen ? (
                  <CaretUp size={20} className="text-muted-foreground" />
                ) : (
                  <CaretDown size={20} className="text-muted-foreground" />
                )}
              </div>
            </div>
          </CollapsibleTrigger>

          <CollapsibleContent>
            <div className="px-4 pb-4 border-t border-border pt-4">
              <p className="text-sm text-foreground mb-3">{item.content}</p>

              <div className="flex items-center gap-3 flex-wrap">
                {item.engagement && (
                  <div className="flex items-center gap-2 text-xs text-muted-foreground font-data">
                    <TrendUp size={14} />
                    <span>{formatEngagement(item.engagement)}</span>
                  </div>
                )}

                {item.type === "social" &&
                  hasMediaLink(item.content) &&
                  item.url && (
                    <Button
                      variant="outline"
                      size="sm"
                      className="h-7 text-xs gap-1.5"
                      onClick={(e) => {
                        e.stopPropagation();
                        window.open(item.url, "_blank", "noopener,noreferrer");
                      }}
                    >
                      <PlayCircle size={14} weight="duotone" />
                      View on Twitter
                    </Button>
                  )}
              </div>
            </div>
          </CollapsibleContent>
        </div>
      </Collapsible>
    </div>
  );
}
