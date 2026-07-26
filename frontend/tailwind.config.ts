/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "#0C0A14",
          100: "#110E1C",
          200: "#17132A",
          300: "#1E1836",
          400: "#251E42",
        },
        accent: {
          purple: "#7C3AED",
          purpleMid: "#8B5CF6",
          purpleLight: "#A78BFA",
          blue: "#3B82F6",
        },
        bullish: "#22C55E",
        bearish: "#EF4444",
        warn: "#F59E0B",
        gold: {
          50: "#fffbeb",
          100: "#fef3c7",
          200: "#fde68a",
          300: "#fcd34d",
          400: "#fbbf24",
          500: "#f59e0b",
          600: "#d97706",
          700: "#b45309",
        },
        txt: {
          DEFAULT: "#FFFFFF",
          secondary: "#C3CAD8",
          muted: "#8B94A7",
          faint: "#5A6378",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      fontSize: {
        "display": ["2rem", { lineHeight: "1.2", fontWeight: "700" }],
        "heading": ["1.375rem", { lineHeight: "1.3", fontWeight: "600" }],
        "card": ["1.125rem", { lineHeight: "1.4", fontWeight: "600" }],
        "body": ["0.9375rem", { lineHeight: "1.6" }],
        "label": ["0.8125rem", { lineHeight: "1.4" }],
        "xs": ["0.75rem", { lineHeight: "1.4" }],
      },
      spacing: {
        "4.5": "18px",
        "18": "72px",
        "280px": "280px",
        "80px": "80px",
      },
      borderRadius: {
        "card": "18px",
        "btn": "12px",
        "input": "12px",
        "badge": "8px",
      },
      animation: {
        "fade-in": "fadeIn 0.4s ease-out",
        "slide-up": "slideUp 0.4s ease-out",
        "slide-right": "slideRight 0.3s ease-out",
        "pulse-slow": "pulse 3s ease-in-out infinite",
        "ticker": "ticker 40s linear infinite",
        "count-up": "countUp 1s ease-out",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideRight: {
          "0%": { opacity: "0", transform: "translateX(-12px)" },
          "100%": { opacity: "1", transform: "translateX(0)" },
        },
        ticker: {
          "0%": { transform: "translateX(100%)" },
          "100%": { transform: "translateX(-100%)" },
        },
        countUp: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      backdropBlur: {
        "xs": "2px",
      },
      boxShadow: {
        "glass": "0 4px 24px rgba(0, 0, 0, 0.25)",
        "glass-lg": "0 8px 40px rgba(0, 0, 0, 0.35)",
        "glow-purple": "0 0 20px rgba(124,58,237,0.15)",
        "glow-gold": "0 0 20px rgba(245,158,11,0.12)",
        "glow-green": "0 0 15px rgba(34,197,94,0.12)",
        "glow-red": "0 0 15px rgba(239,68,68,0.12)",
      },
    },
  },
  plugins: [],
};
