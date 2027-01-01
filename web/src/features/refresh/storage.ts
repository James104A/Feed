// The passcode for on-demand refreshes, kept on this device only, in the `refreshPasscode` field of the
// single versioned key `feed:v1` (ADR-0003, ADR-0013). Unlike Feed's memory of what was read, it is kept
// until it is replaced. A phone that allows no storage is asked for it each time.
import { readStored, writeStored } from "@/lib/storage"
import { readPasscode } from "@/refresh/passcode"

export interface PasscodeStore {
  /** The passcode kept on this device, or null when there is no usable one. Never throws. */
  kept(): string | null
  /** Keeps a passcode, replacing any earlier one. Never throws. */
  keep(passcode: string): void
}

export function createPasscodeStore(storage: Storage | null): PasscodeStore {
  return {
    kept() {
      if (storage === null) return null
      const passcode = readStored(storage).stored?.refreshPasscode
      return typeof passcode === "string" ? readPasscode(passcode) : null
    },
    keep(passcode) {
      if (storage === null) return
      writeStored(storage, { ...readStored(storage).stored, refreshPasscode: readPasscode(passcode) })
    },
  }
}
