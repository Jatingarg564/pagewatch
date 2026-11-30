import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Mirrors the production Vercel rewrite (design doc §14.4): the browser only ever
    // calls /api/... on its own origin, so cookies stay first-party and there is no CORS.
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
  test: {
    // The API client tests stub fetch; they need no DOM.
    environment: "node",
  },
});
