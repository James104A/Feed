import { waitFor } from "@testing-library/react"

/** Ends as soon as `check()` is true; fails with `message` alone after 1 second. */
export async function waitUntil(check: () => boolean, message: string): Promise<void> {
  try {
    await waitFor(
      () => {
        if (!check()) throw new Error(message)
      },
      { timeout: 1000 },
    )
  } catch {
    // waitFor appends a dump of the page to the message; the test must fail with the cause alone.
    throw new Error(message)
  }
}
