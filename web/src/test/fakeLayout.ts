// jsdom does no layout, so every box is zero. This fakes one for the rows of the feed list: each
// `<li>` is laid out top to bottom in DOM order, reported relative to a fake scroll position, so the
// page tests can scroll, measure and restore without a real browser. Every other element keeps
// jsdom's zero box. `vi.restoreAllMocks()` removes the fake.

const LIST_TOP = 100
const CARD_HEIGHT = 200
const OTHER_HEIGHT = 24

export interface FakeScrolling {
  scrollY: () => number
  scrollTo: (top: number) => void
}

function rowHeight(row: Element): number {
  return row.hasAttribute("data-item-id") ? CARD_HEIGHT : OTHER_HEIGHT
}

/** Where the row sits on the page (not the screen): the list start plus the rows before it. */
function pageTop(row: Element): number {
  let top = LIST_TOP
  for (const before of Array.from(row.parentElement?.children ?? [])) {
    if (before === row) break
    if (before.tagName === "LI") top += rowHeight(before)
  }
  return top
}

function box(top: number, height: number): DOMRect {
  return {
    x: 0,
    y: top,
    left: 0,
    right: 0,
    width: 0,
    height,
    top,
    bottom: top + height,
    toJSON: () => ({}),
  }
}

export function fakeLayout() {
  let y = 0
  const original = HTMLElement.prototype.getBoundingClientRect

  vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(function (
    this: HTMLElement,
  ) {
    if (this.tagName !== "LI" || this.parentElement?.tagName !== "UL") return original.call(this)
    return box(pageTop(this) - y, rowHeight(this))
  })

  const scrolling: FakeScrolling & { scrollTo: ReturnType<typeof vi.fn<(top: number) => void>> } = {
    scrollY: () => y,
    scrollTo: vi.fn((top: number) => {
      y = top
    }),
  }

  function card(itemId: string): HTMLElement {
    const element = document.querySelector<HTMLElement>(`li[data-item-id="${itemId}"]`)
    if (element === null) throw new Error(`no card for ${itemId} on the page`)
    return element
  }

  return {
    scrolling,
    /** Moves the fake scroll so the card's top is at `offset` pixels from the top of the screen. */
    scrollItemToTop(itemId: string, offset: number) {
      y = pageTop(card(itemId)) - offset
    },
    /** The card's current top, in pixels from the top of the screen. */
    topOf(itemId: string): number {
      return card(itemId).getBoundingClientRect().top
    },
  }
}
