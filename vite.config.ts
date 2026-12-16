import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// AI Studio가 관리하는 DISABLE_HMR 처리를 유지한다(CLAUDE.md 6장 8번)
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    hmr: process.env.DISABLE_HMR !== "true",
  },
});
