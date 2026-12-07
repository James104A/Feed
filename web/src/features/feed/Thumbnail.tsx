import { useState } from "react"

interface ThumbnailProps {
  /** The picture to load, already checked by `pictureOf`; null when the item has none. */
  picture: string | null
  topic: string
  topicLabel: string
}

/**
 * The picture box at the top of a card (FR-01, FR-03, INV-03). The box has a fixed 16:9 shape
 * whatever it holds, so the card's height never depends on the picture. The picture loads when
 * the card is near the screen; with no picture, or one that fails to load, the box shows the
 * topic's placeholder. Both are decorative, so neither adds to the card's accessible name.
 */
export function Thumbnail({ picture, topic, topicLabel }: ThumbnailProps) {
  const [failed, setFailed] = useState<string | null>(null)
  const showPicture = picture !== null && failed !== picture
  return (
    <div className="bg-muted relative aspect-video w-full overflow-hidden">
      {showPicture ? (
        <img
          src={picture}
          alt=""
          loading="lazy"
          decoding="async"
          onError={() => setFailed(picture)}
          className="absolute inset-0 h-full w-full object-cover"
        />
      ) : (
        <div
          aria-hidden="true"
          data-topic={topic}
          className="text-muted-foreground absolute inset-0 flex items-center justify-center text-4xl font-semibold"
        >
          {Array.from(topicLabel)[0]?.toLocaleUpperCase() ?? ""}
        </div>
      )}
    </div>
  )
}
