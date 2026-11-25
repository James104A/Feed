/** The part of `navigator` that registers a service worker; absent where they are not supported. */
export interface ServiceWorkerHost {
  serviceWorker?: { register(scriptUrl: string, options: { scope: string }): Promise<unknown> }
}

/** Registers the worker that saves the app shell (FR-02). Never throws: Feed works without it. */
export async function registerServiceWorker(host: ServiceWorkerHost): Promise<void> {
  if (!host.serviceWorker) return
  try {
    await host.serviceWorker.register("./sw.js", { scope: "./" })
  } catch {
    // Without the worker the page still works online; it just cannot open offline.
  }
}
