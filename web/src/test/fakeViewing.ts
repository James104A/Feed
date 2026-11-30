// Test doubles for what the view tracker is given: an IntersectionObserver the test drives by hand
// and a clock the test moves by hand, so no test waits for a second to pass (ADR-0004).

import { waitFor } from "@testing-library/react"

interface FakeEntry {
  target: Element
  intersectionRatio: number
  isIntersecting: boolean
}

type FakeCallback = (entries: FakeEntry[], observer: FakeIntersectionObserver) => void

/** An IntersectionObserver that reports only what `show` tells it to. */
export class FakeIntersectionObserver {
  /** Every observer created since the last `reset`, in creation order. */
  static instances: FakeIntersectionObserver[] = []

  static reset(): void {
    FakeIntersectionObserver.instances = []
  }

  /** Reports `ratio` for `element` to every observer that is observing it. */
  static show(element: Element, ratio: number): void {
    for (const observer of FakeIntersectionObserver.instances) {
      if (observer.observed.has(element)) observer.show(element, ratio)
    }
  }

  readonly threshold: number | number[] | undefined
  readonly observed = new Set<Element>()
  disconnected = false

  constructor(
    private readonly callback: FakeCallback,
    options?: { threshold?: number | number[] },
  ) {
    this.threshold = options?.threshold
    FakeIntersectionObserver.instances.push(this)
  }

  observe(element: Element): void {
    this.observed.add(element)
  }

  unobserve(element: Element): void {
    this.observed.delete(element)
  }

  disconnect(): void {
    this.observed.clear()
    this.disconnected = true
  }

  /** Calls the callback with one entry for `element`, whether or not it is observed. */
  show(element: Element, ratio: number): void {
    this.callback([{ target: element, intersectionRatio: ratio, isIntersecting: ratio > 0 }], this)
  }
}

/** The failure a test sees when the page never starts watching a card. */
export const NOT_WATCHED = "The page never started watching this card"

/** True while any fake observer observes `card` or an element inside it. */
export function isWatched(card: Element): boolean {
  return FakeIntersectionObserver.instances.some((observer) =>
    Array.from(observer.observed).some((element) => card.contains(element)),
  )
}

/** Ends as soon as the page is watching any part of `card`; fails with `NOT_WATCHED` after 1 second. */
export async function waitUntilWatched(card: Element): Promise<void> {
  try {
    await waitFor(
      () => {
        if (!isWatched(card)) throw new Error(NOT_WATCHED)
      },
      { timeout: 1000 },
    )
  } catch {
    // waitFor appends a dump of the page to the message; the test must fail with the cause alone.
    throw new Error(NOT_WATCHED)
  }
}

export interface ManualScheduler {
  /** Runs `run` once `ms` have been advanced; returns a function that cancels it. */
  schedule(run: () => void, ms: number): () => void
  /** Moves the clock forward and runs what falls due, in order. */
  advance(ms: number): void
  /** How many scheduled runs are still waiting. */
  pending(): number
}

export function manualScheduler(): ManualScheduler {
  let clock = 0
  let waiting: { due: number; run: () => void }[] = []

  return {
    schedule(run, ms) {
      const task = { due: clock + ms, run }
      waiting.push(task)
      return () => {
        waiting = waiting.filter((other) => other !== task)
      }
    },
    advance(ms) {
      const target = clock + ms
      for (;;) {
        const next = waiting.filter((task) => task.due <= target).sort((a, b) => a.due - b.due)[0]
        if (next === undefined) break
        waiting = waiting.filter((task) => task !== next)
        clock = next.due
        next.run()
      }
      clock = target
    },
    pending: () => waiting.length,
  }
}
