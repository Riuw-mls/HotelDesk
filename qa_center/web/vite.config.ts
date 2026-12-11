import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// QA Center UI: http://localhost:5174 ; API (FastAPI, whitelisted commands only): http://127.0.0.1:8100
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5174,
    strictPort: true,
    host: "127.0.0.1",
    proxy: {
      "/api": "http://127.0.0.1:8100",
      "/reports": "http://127.0.0.1:8100",
      "/screenshots": "http://127.0.0.1:8100",
      "/documentation": "http://127.0.0.1:8100",
      "/postman/": "http://127.0.0.1:8100",
    },
  },
});
