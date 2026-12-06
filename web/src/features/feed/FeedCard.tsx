import type { Ref } from "react"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { otherSourceCount, type FeedItem } from "./feed"
import { formatAge } from "./format"
import { safeHref } from "./links"
import { pictureOf } from "./picture"
import { Thumbnail } from "./Thumbnail"

interface FeedCardProps {
  item: FeedItem
  topicLabel: string
  now: Date
  /** The item first appeared after the reader's previous visit (FR-04). */
  isNew?: boolean
  /** Called when the reader taps the card's link, before the browser opens the original (FR-02). */
  onOpen?: (itemId: string) => void
  /** Hands the card's element to whoever watches how long it is on screen (FR-01). */
  cardRef?: Ref<HTMLDivElement>
}

/** One feed item as a card. All text is rendered as React text, never as markup (INV-01). */
export function FeedCard({ item, topicLabel, now, isNew = false, onOpen, cardRef }: FeedCardProps) {
  const href = safeHref(item.url)
  const otherSources = otherSourceCount(item)
  const card = (
    <Card ref={cardRef} className="min-w-0 gap-2 py-4">
      <CardContent className="flex min-w-0 flex-col gap-2 px-4">
        <Thumbnail picture={pictureOf(item)} topic={item.topic} topicLabel={topicLabel} />
        <div className="text-muted-foreground flex flex-wrap items-center gap-2 text-xs">
          {isNew ? <Badge>New</Badge> : null}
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
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="block min-w-0"
      onClick={() => onOpen?.(item.id)}
    >
      {card}
    </a>
  )
}
