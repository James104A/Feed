import { useState, type FormEvent } from "react"
import { Button } from "@/components/ui/button"
import { hashPasscode, makePasscode, readPasscode } from "@/refresh/passcode"

const GUIDE_URL = "https://github.com/James104A/Feed/blob/main/docs/refresh-on-demand.md"

/** One value to copy, which can also be selected by hand when the browser refuses to copy. */
function CopyRow({ label, value }: { label: string; value: string }) {
  const [copied, setCopied] = useState(false)
  function copy() {
    navigator.clipboard.writeText(value).then(
      () => setCopied(true),
      () => setCopied(false),
    )
  }
  return (
    <div>
      <p className="font-medium">{label}</p>
      <div className="mt-1 flex items-start gap-2">
        <code className="bg-muted min-w-0 flex-1 rounded px-2 py-1.5 break-all select-all">{value}</code>
        <Button type="button" variant="outline" size="sm" aria-label={`Copy ${label}`} onClick={copy}>
          {copied ? "Copied" : "Copy"}
        </Button>
      </div>
    </div>
  )
}

/** Makes a passcode on this device and shows the value to store in Vercel, which cannot be turned back into it. */
function NewPasscode({ onKeep }: { onKeep: (passcode: string) => void }) {
  const [made, setMade] = useState<{ passcode: string; hash: string } | null>(null)

  async function make() {
    const passcode = makePasscode()
    setMade({ passcode, hash: await hashPasscode(passcode) })
  }

  if (made === null) {
    return (
      <Button type="button" variant="outline" size="sm" onClick={() => void make()}>
        Make a new passcode
      </Button>
    )
  }
  return (
    <div className="flex flex-col gap-3">
      <CopyRow label="Passcode" value={made.passcode} />
      <p className="text-muted-foreground">
        Save it in your password manager. You need it once on each device.
      </p>
      <CopyRow label="FEED_PASSCODE_HASH" value={made.hash} />
      <p className="text-muted-foreground">
        Store this one in Vercel, as the{" "}
        <a href={GUIDE_URL} target="_blank" rel="noopener noreferrer" className="underline">
          setup steps
        </a>{" "}
        explain.
      </p>
      <Button type="button" size="sm" className="self-start" onClick={() => onKeep(made.passcode)}>
        Keep the passcode on this device
      </Button>
    </div>
  )
}

interface PasscodeSetupProps {
  /** Whether Feed's server has a passcode to compare with yet. */
  serverReady: boolean
  /** Whether the passcode last sent was wrong. */
  wrong: boolean
  onEnter: (passcode: string) => void
  onKeep: (passcode: string) => void
}

/** The panel that asks for the passcode or, before on-demand refresh is set up, helps to make one. */
export function PasscodeSetup({ serverReady, wrong, onEnter, onKeep }: PasscodeSetupProps) {
  const [typed, setTyped] = useState("")
  const [unreadable, setUnreadable] = useState(false)

  function submit(event: FormEvent) {
    event.preventDefault()
    const passcode = readPasscode(typed)
    setUnreadable(passcode === null)
    if (passcode !== null) onEnter(passcode)
  }

  return (
    <section aria-label="Refresh passcode" className="mt-3 flex flex-col gap-3 rounded-lg border p-4 text-sm">
      {serverReady ? (
        <form onSubmit={submit} className="flex flex-col gap-2">
          <label htmlFor="refresh-passcode" className="font-medium">
            Passcode
          </label>
          <p className="text-muted-foreground">
            Feed is public, so only someone with the passcode can refresh it. This device remembers it.
          </p>
          <div className="flex gap-2">
            {/* 16px text, so an iPhone does not zoom the page in when the field is tapped. */}
            <input
              id="refresh-passcode"
              value={typed}
              onChange={(event) => setTyped(event.target.value)}
              maxLength={100}
              autoComplete="off"
              autoCapitalize="none"
              autoCorrect="off"
              spellCheck={false}
              className="bg-background min-w-0 flex-1 rounded-md border px-3 text-base"
            />
            <Button type="submit">Continue</Button>
          </div>
          {unreadable || wrong ? (
            <p role="alert" className="text-destructive">
              {unreadable ? "A passcode is 25 letters and numbers." : "That passcode is not the right one."}
            </p>
          ) : null}
        </form>
      ) : (
        <p>Refreshing on demand is not set up yet. Start by making a passcode.</p>
      )}
      <NewPasscode onKeep={onKeep} />
    </section>
  )
}
