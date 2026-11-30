import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { ErrorBoundary } from "./components/ErrorBoundary";
import "./index.css";

// Last-resort boundary: if something fails outside the per-section boundaries,
// show a trilingual message with a reload button instead of a blank page.
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ErrorBoundary
      fullPage
      message="ಏನೋ ತಪ್ಪಾಗಿದೆ · Something went wrong · कुछ गड़बड़ हुई"
      retryLabel="ಮತ್ತೆ ತೆರೆಯಿರಿ · Reload · फिर से खोलें"
    >
      <App />
    </ErrorBoundary>
  </StrictMode>,
);
