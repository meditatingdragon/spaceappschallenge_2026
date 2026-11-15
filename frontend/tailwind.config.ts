import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: [
    "./components/**/*.{js,vue,ts}",
    "./layouts/**/*.vue",
    "./pages/**/*.vue",
    "./plugins/**/*.{js,ts}",
    "./app.vue",
    "./error.vue"
  ],
  theme: {
    extend: {
      colors: {
        space: {
          bg: "#0B0F19",
          dark: "#0B0F19",
          surface: "#111827",
          surfaceLight: "#1E293B",
          border: "#1F2937",
          borderLight: "#374151",
          muted: "#9CA3AF"
        },
        status: {
          nominal: "#10B981",
          advisory: "#F59E0B",
          elevated: "#F97316",
          critical: "#EF4444"
        }
      },
      fontFamily: {
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "Liberation Mono", "Courier New", "monospace"]
      }
    }
  },
  plugins: []
} satisfies Config;
