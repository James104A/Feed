import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import "./index.css"
import App from "./App"
import { registerServiceWorker } from "./features/offline/registerServiceWorker"

// Feed puts the reader back at their item itself, so the browser's own restore of a raw scroll
// offset, taken before the list exists, must not fight it. Ignored where it is not supported.
try {
  history.scrollRestoration = "manual"
} catch {
  // Not supported here: the anchor restore still runs.
}

const root = document.getElementById("root")
if (root) {
  createRoot(root).render(
    <StrictMode>
      <App />
    </StrictMode>,
  )
}

// Vite's dev server does not serve the built sw.js, so the worker is registered in production only.
if (import.meta.env.PROD) void registerServiceWorker(navigator)
