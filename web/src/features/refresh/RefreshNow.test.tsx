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

test("with the passcode kept, one tap refreshes and shows the newer feed when it is published", async () => {
  createPasscodeStore(localStorage).keep(passcode)
  await open()
  await tap("Get new stories")
  expect(ask.mock.lastCall?.[0]).toBe("api/refresh")
  expect(sentPasscode()).toBe(`Bearer ${readPasscode(passcode)}`)
  expect(screen.getByRole("button", { name: "Refreshing…" })).toBeDisabled()

  await pass(minutes(2))
  expect(screen.queryByText("second")).not.toBeInTheDocument()
  published = feedAt(8, "second", "first", "third")
  await pass(15_000)
  expect(screen.getByText("second")).toBeInTheDocument()
  expect(screen.getByText("2 new stories")).toBeInTheDocument()
  expect(screen.getByRole("button", { name: "Get new stories" })).toBeEnabled()
})

test("a reader further down the page is not moved until they ask for the new stories", async () => {
  await open()
  await tap("Get new stories")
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
  await tap("Get new stories")
  await pass(minutes(1))
  expect(screen.getByRole("button", { name: "Refreshing…" })).toBeInTheDocument()
  published = feedAt(8, "older refresh", "second", "first")
  await pass(15_000)
  expect(screen.getByText("2 new stories")).toBeInTheDocument()
})

test("a refresh that brings nothing, or never arrives, is said plainly", async () => {
  await open()
  await tap("Get new stories")
  published = feedAt(8, "first")
  await pass(15_000)
  expect(screen.getByText("Refreshed. Nothing new right now.")).toBeInTheDocument()

  await tap("Get new stories")
  await pass(minutes(10))
  expect(screen.getByText(/taking longer than usual/)).toBeInTheDocument()
})

test("the passcode is asked for once, and kept only when it is right", async () => {
  answer = state("passcode", 401)
  await open()
  await tap("Get new stories")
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
  await tap("Get new stories")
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
    await tap("Get new stories")
    expect(screen.getByText(text)).toBeInTheDocument()
    expect(screen.getByText("first")).toBeInTheDocument()
  }
})
