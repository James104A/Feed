// Pull down to get new stories: asks for a refresh, then looks for the newer feed until it is published. The reader can
// keep reading meanwhile. Near the top of the page the new feed is shown at once; further down it waits for
// a tap, so the story being read does not move.
import { useEffect, useRef, useState } from "react"
import { Button } from "@/components/ui/button"
import type { Feed } from "@/features/feed/feed"
import { requestRefresh, type Answer, type AskRefresh } from "./askRefresh"
import { PasscodeSetup } from "./PasscodeSetup"
import type { PasscodeStore } from "./storage"
import { PULL_ENOUGH_PX, usePullDown } from "./usePullDown"

const LOOK_EVERY_MS = 15_000
const GIVE_UP_AFTER_MS = 10 * 60_000
/** Scrolled no further than this, the reader is still at the top. */
const NEAR_TOP_PX = 200

const PROBLEMS: Record<Exclude<Answer, "started" | "running" | "passcode" | "not-set-up">, string> = {
  "too-soon": "Feed was refreshed a few minutes ago. Try again in 5 minutes.",
  "too-many-today": "That's the most refreshes Feed allows in a day. The timetable still runs.",
  "too-many-tries": "Too many wrong passcodes were tried. Wait a minute, then try again.",
  "github-failed": "GitHub didn't answer, so the refresh may not have started. Try again in a minute.",
  "github-refused": "GitHub refused Feed's token. It may have expired and need replacing in Vercel.",
  "not-here": "This address can't refresh on demand. Open Feed at its Vercel address instead.",
  "no-answer": "Couldn't ask for a refresh. Check your connection and try again.",
}

type Progress =
  | { step: "idle"; note: string | null }
  | { step: "asking" }
  | { step: "setup"; serverReady: boolean; wrong: boolean }
  /** `before` is the feed that was published when the refresh was asked for. */
  | { step: "waiting"; before: Feed; until: number }
  | { step: "ready"; feed: Feed }

const IDLE: Progress = { step: "idle", note: null }

function resultNote(before: Feed, after: Feed): string {
  const known = new Set(before.items.map((item) => item.id))
  const count = after.items.filter((item) => !known.has(item.id)).length
  if (count === 0) return "Refreshed. Nothing new right now."
  return count === 1 ? "1 new story" : `${count} new stories`
}

function isNewer(feed: Feed, than: Feed): boolean {
  return Date.parse(feed.generated_at) > Date.parse(than.generated_at)
}

interface RefreshNowProps {
  /** The feed on the page. */
  feed: Feed
  ask: AskRefresh
  passcodeStore: PasscodeStore
  /** Fetches the published feed; null when it cannot be had now. */
  loadNewest: () => Promise<Feed | null>
  onShow: (feed: Feed) => void
  scrollY: () => number
  scrollToTop: () => void
  now: () => Date
}

export function RefreshNow(props: RefreshNowProps) {
  const { feed, ask, passcodeStore } = props
  const [progress, setProgress] = useState<Progress>(IDLE)
  const latest = useRef(props)
  useEffect(() => {
    latest.current = props
  })

  const waiting = progress.step === "waiting" ? progress : null
  useEffect(() => {
    if (waiting === null) return
    const { before, until } = waiting
    let stopped = false
    let looking = false

    async function look() {
      if (looking || document.visibilityState !== "visible") return
      looking = true
      const newest = await latest.current.loadNewest()
      looking = false
      if (stopped) return
      const { feed: shown, onShow, scrollY, now } = latest.current
      const late = now().getTime() >= until
      if (isNewer(shown, before)) {
        // Coming back to Feed already showed the refreshed feed.
        setProgress({ step: "idle", note: resultNote(before, shown) })
      } else if (newest !== null && isNewer(newest, late ? shown : before)) {
        if (scrollY() <= NEAR_TOP_PX) {
          onShow(newest)
          setProgress({ step: "idle", note: resultNote(shown, newest) })
        } else setProgress({ step: "ready", feed: newest })
      } else if (late) {
        setProgress({ step: "idle", note: "The refresh is taking longer than usual. Check back later." })
      }
    }

    const timer = window.setInterval(() => void look(), LOOK_EVERY_MS)
    // A phone stops timers while Feed is in the background, so look as soon as the reader is back.
    const onReturn = () => void look()
    document.addEventListener("visibilitychange", onReturn)
    return () => {
      stopped = true
      window.clearInterval(timer)
      document.removeEventListener("visibilitychange", onReturn)
    }
  }, [waiting])

  async function start(passcode: string | null) {
    setProgress({ step: "asking" })
    const answer = await requestRefresh(ask, passcode)
    if (answer === "started" || answer === "running") {
      if (passcode !== null) passcodeStore.keep(passcode)
      // The page may be showing an older feed than the published one, which is not yet the refreshed one.
      const before = (await latest.current.loadNewest()) ?? latest.current.feed
      setProgress({ step: "waiting", before, until: latest.current.now().getTime() + GIVE_UP_AFTER_MS })
    } else if (answer === "passcode" || answer === "not-set-up") {
      const serverReady = answer === "passcode"
      setProgress({ step: "setup", serverReady, wrong: serverReady && passcode !== null })
    } else setProgress({ step: "idle", note: PROBLEMS[answer] })
  }

  function showReady(ready: Feed) {
    // Coming back to Feed may already have shown this feed or a later one.
    if (isNewer(ready, feed)) props.onShow(ready)
    props.scrollToTop()
    setProgress({ step: "idle", note: isNewer(ready, feed) ? resultNote(feed, ready) : null })
  }

  function keep(passcode: string) {
    passcodeStore.keep(passcode)
    setProgress({
      step: "idle",
      note: "Passcode kept on this device. Finish the setup steps, then pull down to refresh.",
    })
  }

  const busy = progress.step === "asking" || progress.step === "waiting"
  function refresh() {
    if (progress.step === "ready") showReady(progress.feed)
    else void start(passcodeStore.kept())
  }
  const pulled = usePullDown({ enabled: !busy, scrollY: props.scrollY, onPull: refresh })

  const note =
    progress.step === "asking"
      ? "Asking for new stories…"
      : progress.step === "waiting"
        ? "Getting new stories. It takes about 3 minutes, and you can keep reading."
        : progress.step === "idle"
          ? progress.note
          : null

  return (
    <>
      {pulled === 0 ? null : (
        <div
          data-pull-indicator
          aria-hidden="true"
          className="pointer-events-none fixed inset-x-0 top-[env(safe-area-inset-top)] z-10 flex justify-center"
          style={{ transform: `translateY(calc(${pulled}px - 100%))`, opacity: pulled / PULL_ENOUGH_PX }}
        >
          <span className="bg-primary text-primary-foreground rounded-full px-4 py-2 text-sm font-medium shadow-lg">
            {pulled >= PULL_ENOUGH_PX ? "↑ Let go to refresh" : "↓ Pull to refresh"}
          </span>
        </div>
      )}
      {/* Seen only when a keyboard reaches it, for readers who cannot pull: VoiceOver or a computer. */}
      <Button
        type="button"
        variant="outline"
        size="sm"
        aria-disabled={busy}
        className="sr-only focus-visible:not-sr-only focus-visible:mt-3"
        onClick={() => {
          if (!busy) refresh()
        }}
      >
        Get new stories
      </Button>
      <p role="status" className="text-muted-foreground mt-3 flex items-center gap-2 text-sm empty:hidden">
        {busy ? (
          <span
            aria-hidden="true"
            className="size-4 shrink-0 rounded-full border-2 border-current border-t-transparent motion-safe:animate-spin"
          />
        ) : null}
        {note}
      </p>
      {progress.step === "setup" ? (
        <PasscodeSetup
          serverReady={progress.serverReady}
          wrong={progress.wrong}
          onEnter={(passcode) => void start(passcode)}
          onKeep={keep}
        />
      ) : null}
      {progress.step === "ready" ? (
        <div className="pointer-events-none fixed inset-x-0 bottom-[calc(1rem+env(safe-area-inset-bottom))] z-10 flex justify-center">
          <Button
            type="button"
            className="pointer-events-auto rounded-full shadow-lg"
            onClick={() => showReady(progress.feed)}
          >
            Show new stories
          </Button>
        </div>
      ) : null}
    </>
  )
}
