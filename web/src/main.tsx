import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import "./index.css"
import App from "./App"
import { registerServiceWorker } from "./features/offline/registerServiceWorker"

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
