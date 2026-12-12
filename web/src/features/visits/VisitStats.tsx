import { useEffect, useState } from "react"
import { formatVisitStats, type VisitStats as Stats, type VisitStore } from "./storage"

interface VisitStatsProps {
  visitStore: VisitStore
  now: () => Date
}

/**
 * The visit counts in the page footer (FR-04). A visit starts when Feed opens and again when the reader
 * comes back to it (FR-02); it ends, and its length is recorded, when Feed is hidden or closed (FR-03).
 * Unmounting does not end the visit, so React's second mount in development stays one visit. With no
 * memory on the phone nothing is shown (FR-05).
 */
export function VisitStats({ visitStore, now }: VisitStatsProps) {
  const [stats, setStats] = useState<Stats | null>(null)

  useEffect(() => {
    setStats(visitStore.begin(now()))

    const onVisibilityChange = () => {
      if (document.visibilityState === "hidden") visitStore.finish(now())
      else if (document.visibilityState === "visible") setStats(visitStore.begin(now()))
    }
    const onPageHide = () => visitStore.finish(now())

    document.addEventListener("visibilitychange", onVisibilityChange)
    window.addEventListener("pagehide", onPageHide)
    return () => {
      document.removeEventListener("visibilitychange", onVisibilityChange)
      window.removeEventListener("pagehide", onPageHide)
    }
  }, [visitStore, now])

  if (stats === null) return null
  return <footer className="text-muted-foreground mt-6 text-center text-xs">{formatVisitStats(stats)}</footer>
}
