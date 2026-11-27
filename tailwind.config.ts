import type { Config } from "tailwindcss";
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: { DEFAULT: "#0a0a0b", surface: "#131316", raised: "#1a1a1f" },
        ink: { DEFAULT: "#f5f5f6", muted: "#a1a1a8", faint: "#5a5a63" },
        accent: { DEFAULT: "#d4f47a", hover: "#e2fca0" },
        ok: "#6cd66c", warn: "#f5b547", err: "#f55f5f",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;