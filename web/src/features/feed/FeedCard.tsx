import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { otherSourceCount, type FeedItem } from "./feed"
import { formatAge } from "./format"
import { safeHref } from "./links"

interface FeedCardProps {
  item: FeedItem
  topicLabel: string
  now: Date
}

/** One feed item as a card. All text is rendered as React text, never as markup (INV-01). */
export function FeedCard({ item, topicLabel, now }: FeedCardProps) {
  const href = safeHref(item.url)
  const otherSources = otherSourceCount(item)
  const card = (
    <Card className="min-w-0 gap-2 py-4">
      <CardContent className="flex min-w-0 flex-col gap-2 px-4">
        <div className="text-muted-foreground flex flex-wrap items-center gap-2 text-xs">
          <Badge variant="secondary">{topicLabel}</Badge>
          {item.paywalled ? <Badge variant="outline">Paywall</Badge> : null}
          <span>{item.source.name}</span>
          <span>{formatAge(item.published_at, now)}</span>
          {otherSources > 0 ? <span>{`+${otherSources} sources`}</span> : null}
        </div>
        <h2 className="min-w-0 text-base leading-snug font-semibold break-words">{item.title}</h2>
        {item.why && !item.paywalled ? (
          <p className="text-muted-foreground min-w-0 text-sm break-words italic">{item.why}</p>
        ) : null}
        <p className="text-muted-foreground min-w-0 text-sm break-words">{item.summary}</p>
      </CardContent>
    </Card>
  )

  if (href === null) return card
  return (
    <a href={href} target="_blank" rel="noopener noreferrer" className="block min-w-0">
      {card}
    </a>
  )
}
