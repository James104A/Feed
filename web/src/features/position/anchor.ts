// Finding and restoring the item at the top of the screen, as pure functions over measured rows:
// no DOM, storage or clock is touched here (ADR-0006).
import type { Anchor } from "./storage"

/** A card row as measured on screen: pixels from the top of the screen to its top and bottom edges. */
export interface Row {
  id: string
  top: number
  bottom: number
}

/** The first card whose bottom edge is below the top of the screen, with its signed offset (FR-01). */
export function pickAnchor(rows: readonly Row[]): Anchor | null {
  const first = rows.find((row) => row.bottom > 0)
  return first === undefined ? null : { itemId: first.id, offset: first.top }
}

/** Where to scroll so the anchor's top is back at its remembered offset; never above the page (FR-02). */
export function restoreTarget(scrollY: number, anchorTopNow: number, offset: number): number {
  return Math.max(0, scrollY + anchorTopNow - offset)
}

/** The row of the remembered item, or undefined when it is no longer in the feed (FR-03). */
export function findRow(rows: readonly Row[], itemId: string): Row | undefined {
  return rows.find((row) => row.id === itemId)
}
