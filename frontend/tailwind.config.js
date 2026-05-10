/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./*.{js,ts,jsx,tsx}",
    "./**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Syne'", "sans-serif"],
        body:    ["'DM Sans'", "sans-serif"],
        mono:    ["'JetBrains Mono'", "monospace"],
      },
      colors: {
        ink:   { DEFAULT: "#0d0e14", 50: "#f5f5f7", 100: "#e8e9ef", 200: "#c4c5d4", 900: "#0d0e14" },
        iris:  { DEFAULT: "#4361ee", 400: "#6c83f5", 500: "#4361ee", 600: "#3451d1" },
        jade:  { DEFAULT: "#06d6a0", light: "#a7f3d0" },
        coral: { DEFAULT: "#ef233c", light: "#fecdd3" },
        amber: { DEFAULT: "#f4a261", light: "#fed7aa" },
      },
      boxShadow: {
        card:   "0 2px 16px 0 rgba(13,14,20,.08)",
        glow:   "0 0 32px rgba(67,97,238,.25)",
        "glow-jade":  "0 0 20px rgba(6,214,160,.20)",
      },
      animation: {
        "fade-up":    "fadeUp .4s ease both",
        "fade-in":    "fadeIn .3s ease both",
        "shimmer":    "shimmer 1.6s infinite",
        "pulse-slow": "pulse 3s infinite",
      },
      keyframes: {
        fadeUp:  { "0%": { opacity: 0, transform: "translateY(16px)" }, "100%": { opacity: 1, transform: "translateY(0)" } },
        fadeIn:  { "0%": { opacity: 0 }, "100%": { opacity: 1 } },
        shimmer: { "0%": { backgroundPosition: "-400px 0" }, "100%": { backgroundPosition: "400px 0" } },
      },
    },
  },
  plugins: [],
};