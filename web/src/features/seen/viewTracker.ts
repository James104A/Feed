// Counts a card as seen once at least half of it has stayed on screen for 1 second (FR-01). The
// IntersectionObserver constructor and the timer are injected so the page supplies the browser's
// and tests supply ones they drive by hand (ADR-0006). Without an IntersectionObserver nothing is
// counted by viewing.
const SEEN_RATIO = 0.5
const SEEN_AFTER_MS = 1000

interface ObservedEntry {
  target: Element
  intersectionRatio: number
}

interface ObserverLike {
  observe(element: Element): void
  unobserve(element: Element): void
  disconnect(): void
}

export interface ViewTrackerDeps {
  IntersectionObserver:
    | (new (
        callback: (entries: ObservedEntry[]) => void,
        options: { threshold: number[] },
      ) => ObserverLike)
    | undefined
  /** Runs `run` after `ms`; returns a function that cancels it. */
  schedule: (run: () => void, ms: number) => () => void
}

export interface ViewTracker {
  /** Starts timing `element`; `onSeen(itemId)` is called once. Returns a function that stops it. */
  watch(element: Element, itemId: string, onSeen: (itemId: string) => void): () => void
  /** Stops everything this tracker is watching, for when the page goes away. */
  disconnect(): void
}

interface Watched {
  itemId: string
  onSeen: (itemId: string) => void
  /** Cancels the running timer; null while the card is less than half on screen. */
  cancel: (() => void) | null
}

export function createViewTracker({ IntersectionObserver, schedule }: ViewTrackerDeps): ViewTracker {
  const watched = new Map<Element, Watched>()
  let observer: ObserverLike | null = null

  function stop(element: Element): void {
    watched.get(element)?.cancel?.()
    watched.delete(element)
    observer?.unobserve(element)
  }

  function onEntries(entries: ObservedEntry[]): void {
    for (const { target, intersectionRatio } of entries) {
      const card = watched.get(target)
      if (card === undefined) continue
      if (intersectionRatio < SEEN_RATIO) {
        card.cancel?.()
        card.cancel = null
      } else if (card.cancel === null) {
        card.cancel = schedule(() => {
          stop(target)
          card.onSeen(card.itemId)
        }, SEEN_AFTER_MS)
      }
    }
  }

  return {
    watch(element, itemId, onSeen) {
      if (IntersectionObserver === undefined) return () => {}
      observer ??= new IntersectionObserver(onEntries, { threshold: [SEEN_RATIO] })
      watched.set(element, { itemId, onSeen, cancel: null })
      observer.observe(element)
      return () => stop(element)
    },
    disconnect() {
      for (const card of watched.values()) card.cancel?.()
      watched.clear()
      observer?.disconnect()
    },
  }
}
