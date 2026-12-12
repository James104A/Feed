/** The end of the feed: shown after the last card; nothing more loads. */
export function FeedEnd({ nextRefresh }: { nextRefresh: string | null }) {
  return (
    <div className="text-muted-foreground mt-6 text-center text-sm">
      <p>That's everything worth your time right now</p>
      {nextRefresh === null ? null : <p>{nextRefresh}</p>}
    </div>
  )
}
