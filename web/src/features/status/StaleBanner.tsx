import { Alert, AlertDescription } from "@/components/ui/alert"
import { staleBannerText } from "./staleness"

/** The "Feed hasn't updated since <time>" banner, or nothing when the feed is not stale. */
export function StaleBanner({ generatedAt, now }: { generatedAt: string; now: Date }) {
  const text = staleBannerText(generatedAt, now)
  if (text === null) return null
  return (
    <Alert className="mt-2">
      <AlertDescription>{text}</AlertDescription>
    </Alert>
  )
}
