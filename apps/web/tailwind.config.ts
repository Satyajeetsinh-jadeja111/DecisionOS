import type { Config } from "tailwindcss";

/**
 * DecisionOS design system — "Classic Intelligence + Modern SaaS".
 * Colors are driven by CSS variables (see app/globals.css) so dark/light modes
 * swap intentionally rather than by mechanical inversion.
 */
const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  darkMode: ["class", '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: "rgb(var(--bg) / <alpha-value>)",
        "bg-2": "rgb(var(--bg-2) / <alpha-value>)",
        surface: "rgb(var(--surface) / <alpha-value>)",
        elevated: "rgb(var(--elevated) / <alpha-value>)",
        raised: "rgb(var(--raised) / <alpha-value>)",
        border: "rgb(var(--border) / <alpha-value>)",
        text: "rgb(var(--text) / <alpha-value>)",
        muted: "rgb(var(--muted) / <alpha-value>)",
        faint: "rgb(var(--faint) / <alpha-value>)",
        gold: "rgb(var(--gold) / <alpha-value>)",
        "gold-soft": "rgb(var(--gold-soft) / <alpha-value>)",
        "gold-deep": "rgb(var(--gold-deep) / <alpha-value>)",
        blue: "rgb(var(--blue) / <alpha-value>)",
        cyan: "rgb(var(--cyan) / <alpha-value>)",
        success: "rgb(var(--success) / <alpha-value>)",
        warning: "rgb(var(--warning) / <alpha-value>)",
        danger: "rgb(var(--danger) / <alpha-value>)",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        // "serif" now maps to a modern grotesk display face (Space Grotesk) so every
        // heading reads like a contemporary SaaS product, not editorial. Falls back to
        // Inter/system sans if the font CDN is unreachable.
        serif: ["Space Grotesk", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      borderRadius: { sm: "8px", DEFAULT: "12px", md: "12px", lg: "18px", xl: "22px" },
      transitionTimingFunction: { editorial: "cubic-bezier(.22,1,.36,1)" },
      boxShadow: {
        // Theme-aware (see --shadow-panel in globals.css): soft + clean on the light
        // corporate theme, deep on the dark obsidian theme.
        panel: "var(--shadow-panel)",
        glow: "0 0 0 1px rgb(var(--gold) / 0.22), 0 0 40px -10px rgb(var(--gold) / 0.28)",
        "glow-blue": "0 0 0 1px rgb(var(--blue) / 0.22), 0 0 40px -10px rgb(var(--blue) / 0.28)",
      },
      keyframes: {
        "fade-up": {
          from: { opacity: "0", transform: "translateY(10px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
        "fade-in": { from: { opacity: "0" }, to: { opacity: "1" } },
        shimmer: { "100%": { transform: "translateX(100%)" } },
        spin: { to: { transform: "rotate(360deg)" } },
        breathe: {
          "0%,100%": { transform: "scale(1)", opacity: "0.85" },
          "50%": { transform: "scale(1.03)", opacity: "1" },
        },
        orbit: { to: { transform: "rotate(360deg)" } },
        pulse: {
          "0%,100%": { opacity: "1" },
          "50%": { opacity: "0.35" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.5s cubic-bezier(0.16,1,0.3,1) both",
        "fade-in": "fade-in 0.4s ease both",
        shimmer: "shimmer 1.6s infinite",
        breathe: "breathe 4s ease-in-out infinite",
        "spin-slow": "spin 2.4s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
