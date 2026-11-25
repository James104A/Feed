import { registerServiceWorker } from "./registerServiceWorker"

// The page registers the service worker that saves the app shell for offline use (FR-02).
// The worker file sits at the site root and is addressed relatively, so the site works under
// any GitHub Pages path.

describe("registerServiceWorker (FR-02)", () => {
  test("FR-02 registers ./sw.js with the scope ./ exactly once when service workers are supported", async () => {
    const register = vi.fn(() => Promise.resolve({}))

    await registerServiceWorker({ serviceWorker: { register } })

    expect(register).toHaveBeenCalledTimes(1)
    expect(register).toHaveBeenCalledWith("./sw.js", { scope: "./" })
  })

  test("FR-02 does nothing when service workers are not supported", async () => {
    await expect(registerServiceWorker({})).resolves.toBeUndefined()
  })

  test("FR-02 never throws when registration rejects", async () => {
    const register = vi.fn(() => Promise.reject(new Error("registration failed")))

    await expect(registerServiceWorker({ serviceWorker: { register } })).resolves.toBeUndefined()
    expect(register).toHaveBeenCalledTimes(1)
  })
})
