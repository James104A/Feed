import { act, fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { makePasscode, passcodeMatches, readPasscode } from "@/refresh/passcode"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import type { AskRefresh } from "./askRefresh"
import { createPasscodeStore } from "./storage"

const OPENED = new Date(2026, 10, 24, 9, 5)
const minutes = (count: number) => count * 60_000
const feedAt = (minute: number, ...titles: string[]): FixtureFeed =>
  makeFeed({
    generated_at: new Date(2026, 10, 24, 9, minute).toISOString(),
    items: titles.map((title, at) =>
      makeItem({ id: title.padEnd(16, "0"), title, url: `https://e.com/${at}` }),
    ),
  })

const passcode = makePasscode()
let published: FixtureFeed
let scrolledTo: number
let answer: () => Response
const ask = vi.fn<AskRefresh>(() => Promise.resolve(answer()))
const state =
  (name: string, status = 202) =>
  () =>
    Response.json({ state: name }, { status })

beforeEach(() => {
  localStorage.clear()
  ask.mockClear()
  vi.useFakeTimers({ now: OPENED })
  published = feedAt(0, "first")
  scrolledTo = 0
  answer = state("started")
})
afterEach(() => vi.useRealTimers())

const pass = (ms: number) => act(() => vi.advanceTimersByTimeAsync(ms))
const tap = async (name: string) => {
  fireEvent.click(screen.getByRole("button", { name }))
  await pass(0)
}
const busy = () => screen.queryByText(/Getting new stories/) !== null

/** Drags one finger from (100, 100) through each offset, then lets go. Returns whether the page was held still. */
async function drag(...offsets: [x: number, y: number][]) {
  const at = (x: number, y: number) => ({ touches: [{ clientX: 100 + x, clientY: 100 + y }] })
  fireEvent.touchStart(document.body, at(0, 0))
  const held = offsets.map(([x, y]) => !fireEvent.touchMove(document.body, at(x, y)))
  fireEvent.touchEnd(document.body, { touches: [] })
  await pass(0)
  return held.every(Boolean)
}
const pullDown = () => drag([0, 10], [0, 140])
const sentPasscode = (call = ask.mock.lastCall) => new Headers(call?.[1].headers).get("Authorization")

async function open() {
  render(
    <App
      fetchFeedFile={() => Promise.resolve(Response.json(published))}
      isOnline={() => true}
      askRefresh={ask}
      scrolling={{ scrollY: () => scrolledTo, scrollTo: (top) => (scrolledTo = top) }}
    />,
  )
  await pass(0)
}

test("with the passcode kept, one pull refreshes and shows the newer feed when it is published", async () => {
  createPasscodeStore(localStorage).keep(passcode)
  await open()
  await pullDown()
  expect(ask.mock.lastCall?.[0]).toBe("api/refresh")
  expect(sentPasscode()).toBe(`Bearer ${readPasscode(passcode)}`)
  expect(busy()).toBe(true)
  await pullDown()
  expect(ask).toHaveBeenCalledTimes(1)

  await pass(minutes(2))
  expect(screen.queryByText("second")).not.toBeInTheDocument()
  published = feedAt(8, "second", "first", "third")
  await pass(15_000)
  expect(screen.getByText("second")).toBeInTheDocument()
  expect(screen.getByText("2 new stories")).toBeInTheDocument()
  expect(busy()).toBe(false)
})

test("a reader further down the page is not moved until they ask for the new stories", async () => {
  await open()
  await pullDown()
  scrolledTo = 900
  published = feedAt(8, "second", "first")
  await pass(15_000)
  expect(screen.queryByText("second")).not.toBeInTheDocument()
  await tap("Show new stories")
  expect(screen.getByText("second")).toBeInTheDocument()
  expect(screen.getByText("1 new story")).toBeInTheDocument()
  expect(scrolledTo).toBe(0)
})

test("an already published feed newer than the page is not taken for the refreshed one", async () => {
  await open()
  published = feedAt(4, "older refresh", "first")
  await pullDown()
  await pass(minutes(1))
  expect(busy()).toBe(true)
  published = feedAt(8, "older refresh", "second", "first")
  await pass(15_000)
  expect(screen.getByText("2 new stories")).toBeInTheDocument()
})

test("a refresh that brings nothing, or never arrives, is said plainly", async () => {
  await open()
  await pullDown()
  published = feedAt(8, "first")
  await pass(15_000)
  expect(screen.getByText("Refreshed. Nothing new right now.")).toBeInTheDocument()

  await pullDown()
  await pass(minutes(10))
  expect(screen.getByText(/taking longer than usual/)).toBeInTheDocument()
})

test("the passcode is asked for once, and kept only when it is right", async () => {
  answer = state("passcode", 401)
  await open()
  await pullDown()
  expect(sentPasscode()).toBeNull()
  const type = (value: string) => fireEvent.change(screen.getByLabelText("Passcode"), { target: { value } })

  type("too short")
  await tap("Continue")
  expect(screen.getByRole("alert")).toHaveTextContent("25 letters and numbers")
  expect(ask).toHaveBeenCalledTimes(1)

  type(makePasscode())
  await tap("Continue")
  expect(screen.getByRole("alert")).toHaveTextContent("not the right one")
  expect(createPasscodeStore(localStorage).kept()).toBeNull()

  answer = state("started")
  type(passcode.toUpperCase())
  await tap("Continue")
  expect(screen.queryByLabelText("Passcode")).not.toBeInTheDocument()
  expect(createPasscodeStore(localStorage).kept()).toBe(readPasscode(passcode))
})

test("before it is set up, Feed makes a passcode and the value to store for it", async () => {
  answer = state("not-set-up", 503)
  await open()
  await pullDown()
  vi.useRealTimers()
  fireEvent.click(screen.getByRole("button", { name: "Make a new passcode" }))
  await screen.findByText("FEED_PASSCODE_HASH")
  const [made = "", hash = ""] = Array.from(
    document.querySelectorAll("code"),
    (code) => code.textContent ?? "",
  )
  expect(await passcodeMatches(made, hash)).toBe(true)
  fireEvent.click(screen.getByRole("button", { name: "Keep the passcode on this device" }))
  expect(createPasscodeStore(localStorage).kept()).toBe(readPasscode(made))
})

test("other answers and no answer leave the page as it is and say why", async () => {
  await open()
  const cases: [() => Response, RegExp][] = [
    [state("too-soon", 429), /a few minutes ago/],
    [state("too-many-today", 429), /most refreshes/],
    [state("github-refused", 502), /may have expired/],
    [() => new Response("<h1>Not found</h1>", { status: 404 }), /Vercel address/],
    [() => new Response("<h1>oops</h1>"), /Couldn't ask/],
    [state("constructor"), /Couldn't ask/],
    [
      () => {
        throw new TypeError("Load failed")
      },
      /Couldn't ask/,
    ],
  ]
  for (const [reply, text] of cases) {
    answer = reply
    await pullDown()
    expect(screen.getByText(text)).toBeInTheDocument()
    expect(screen.getByText("first")).toBeInTheDocument()
  }
})

test("only a long enough pull down from the top refreshes, and other touches are left alone", async () => {
  await open()
  expect(await drag([0, 10], [0, 100])).toBe(true) // let go too soon
  expect(await drag([0, 10], [0, 140], [0, 20])).toBe(true) // pulled, then pushed back up
  expect(await drag([0, -10], [0, 140])).toBe(false) // scrolling
  expect(await drag([-20, 5], [-90, 140])).toBe(false) // the row of topics
  scrolledTo = 300
  expect(await drag([0, 10], [0, 140])).toBe(false) // further down the page
  expect(ask).not.toHaveBeenCalled()
})

test("the indicator says when letting go will refresh", async () => {
  await open()
  const moveTo = (y: number) => fireEvent.touchMove(document.body, { touches: [{ clientX: 0, clientY: y }] })
  fireEvent.touchStart(document.body, { touches: [{ clientX: 0, clientY: 0 }] })
  moveTo(40)
  expect(screen.getByText(/Pull to refresh/)).toBeInTheDocument()
  moveTo(130)
  expect(screen.getByText(/Let go to refresh/)).toBeInTheDocument()
  fireEvent.touchCancel(document.body)
  expect(screen.queryByText(/to refresh/)).not.toBeInTheDocument()
  expect(ask).not.toHaveBeenCalled()
})

test("a reader who cannot pull has the same refresh as a button for VoiceOver and keyboards", async () => {
  await open()
  await tap("Get new stories")
  expect(ask).toHaveBeenCalledTimes(1)
  expect(busy()).toBe(true)
})
