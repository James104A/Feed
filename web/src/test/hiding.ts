// Lets a test see whether the page is listening for Feed being hidden or closed, so it does not hide
// Feed before the page can hear it (ADR-0004). Call `trackHiding` before the page is rendered.

import { waitUntil } from "./waitUntil"

/** The failure a test sees when the page never starts listening for Feed being hidden. */
export const NOT_LISTENING = "The page never started listening for Feed being hidden"

export interface HidingTracker {
  /** True while `window` has a live "pagehide" listener and `document` a live "visibilitychange" one. */
  isListening(): boolean
  /** Ends as soon as the page is listening; fails with `NOT_LISTENING` after 1 second. */
  waitUntilListening(): Promise<void>
}

/** Passes every call through unchanged and keeps the live listeners of `type` for `target`. */
function trackListeners(target: Window | Document, type: string): Set<unknown> {
  const live = new Set<unknown>()
  const add = target.addEventListener.bind(target) as (...args: unknown[]) => void
  const remove = target.removeEventListener.bind(target) as (...args: unknown[]) => void
  vi.spyOn(target, "addEventListener").mockImplementation((...args: unknown[]) => {
    if (args[0] === type) live.add(args[1])
    add(...args)
  })
  vi.spyOn(target, "removeEventListener").mockImplementation((...args: unknown[]) => {
    if (args[0] === type) live.delete(args[1])
    remove(...args)
  })
  return live
}

/** Starts tracking the listeners the page adds from now on; the spies go with `vi.restoreAllMocks()`. */
export function trackHiding(): HidingTracker {
  const pagehide = trackListeners(window, "pagehide")
  const visibility = trackListeners(document, "visibilitychange")
  const isListening = () => pagehide.size > 0 && visibility.size > 0
  return {
    isListening,
    waitUntilListening: () => waitUntil(isListening, NOT_LISTENING),
  }
}
