import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// In development the API runs on :8000; in Docker, nginx proxies /api.
export default defineConfig(({ command, mode }) => {
  const env = { ...loadEnv(mode, process.cwd(), "VITE_"), ...process.env };

  // On Vercel the API is on another host (Render). Without VITE_API_BASE the app
  // calls /api on Vercel itself and cannot work, so fail the build loudly
  // instead of deploying a broken site.
  if (command === "build" && process.env.VERCEL && !env.VITE_API_BASE?.trim()) {
    throw new Error(
      "VITE_API_BASE is not set. In Vercel → Project → Settings → Environment Variables, " +
        "set VITE_API_BASE to your backend URL (e.g. https://bolosakhi-api.onrender.com) and redeploy.",
    );
  }

  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: { "/api": env.VITE_API_PROXY || "http://localhost:8000" },
    },
  };
});
