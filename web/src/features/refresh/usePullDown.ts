// Pull down at the top of the page to refresh. An iPhone gives an app on the Home Screen no such gesture of
// its own, so Feed follows the finger itself.
import { useEffect, useRef, useState } from "react"

/** How far the indicator must come down, in pixels, before letting go refreshes. */
export const PULL_ENOUGH_PX = 64
const PULL_MOST_PX = 96
/** The indicator moves half as far as the finger, so a short drag does not refresh by accident. */
const RESISTANCE = 0.5

interface PullDown {
  enabled: boolean
  scrollY: () => number
  onPull: () => void
}

/** How far the reader has pulled down just now, in pixels; 0 when they are not pulling. */
export function usePullDown(options: PullDown): number {
  const [distance, setDistance] = useState(0)
  const latest = useRef(options)
  useEffect(() => {
    latest.current = options
  })

  useEffect(() => {
    // Where the finger came down, while the touch may still be, or is, a pull.
    let start: { x: number; y: number; pulling: boolean } | null = null
    let pulled = 0

    function move(to: number) {
      pulled = to
      setDistance(to)
    }
    function stop() {
      start = null
      move(0)
    }
    function onStart(event: TouchEvent) {
      const touch = event.touches[0]
      const { enabled, scrollY } = latest.current
      if (event.touches.length !== 1 || touch === undefined || !enabled || scrollY() > 0) return stop()
      start = { x: touch.clientX, y: touch.clientY, pulling: false }
    }
    function onMove(event: TouchEvent) {
      const touch = event.touches[0]
      if (start === null || touch === undefined) return
      const down = touch.clientY - start.y
      // The first movement decides: up is scrolling, and sideways is the row of topics.
      if (!start.pulling && down <= Math.abs(touch.clientX - start.x)) return stop()
      start.pulling = true
      // Holds the page still. An iPhone allows this only from the first movement on.
      if (event.cancelable) event.preventDefault()
      move(Math.min(PULL_MOST_PX, Math.max(0, down * RESISTANCE)))
    }
    function onEnd() {
      const enough = pulled >= PULL_ENOUGH_PX
      stop()
      if (enough) latest.current.onPull()
    }

    // The browser's own pull to refresh, where there is one, would reload the page instead.
    const page = document.documentElement.style
    page.overscrollBehaviorY = "contain"
    document.addEventListener("touchstart", onStart, { passive: true })
    document.addEventListener("touchmove", onMove, { passive: false })
    document.addEventListener("touchend", onEnd)
    document.addEventListener("touchcancel", stop)
    return () => {
      page.overscrollBehaviorY = ""
      document.removeEventListener("touchstart", onStart)
      document.removeEventListener("touchmove", onMove)
      document.removeEventListener("touchend", onEnd)
      document.removeEventListener("touchcancel", stop)
    }
  }, [])

  return distance
}
