import type { Config } from "tailwindcss";

/**
 * AgentForge tokens. Values live as CSS variables in src/styles/globals.css
 * (light and dark), so `data-theme="dark"` on <html> switches every colour.
 * Use only these names; the default Tailwind palette is removed on purpose.
 */
const color = (name: string) => `var(--${name})`;

const colors = [
  "surface",
  "surface-raised",
  "surface-sunken",
  "line",
  "line-control",
  "ink",
  "ink-muted",
  "forge",
  "forge-hover",
  "on-forge",
  "forge-tint",
  "forge-ink",
  "teal",
  "on-teal",
  "teal-ink",
  "danger",
  "on-danger",
  "focus-ring",
  "scrim",
  "status-neutral-bg",
  "status-neutral-fg",
  "status-info-bg",
  "status-info-fg",
  "status-progress-bg",
  "status-progress-fg",
  "status-warning-bg",
  "status-warning-fg",
  "status-success-bg",
  "status-success-fg",
  "status-danger-bg",
  "status-danger-fg",
] as const;

export default {
  darkMode: ["selector", '[data-theme="dark"]'],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    colors: {
      transparent: "transparent",
      current: "currentColor",
      ...Object.fromEntries(colors.map((c) => [c, color(c)])),
    },
    borderRadius: {
      none: "0px",
      sm: "4px",
      md: "6px",
      lg: "10px",
      full: "999px",
    },
    boxShadow: {
      none: "none",
      raised: "var(--shadow-raised)",
      overlay: "var(--shadow-overlay)",
    },
    fontFamily: {
      display: "var(--font-display)",
      sans: "var(--font-sans)",
      mono: "var(--font-mono)",
    },
    fontSize: {
      "display-xl": ["40px", { lineHeight: "44px", letterSpacing: "-0.02em", fontWeight: "700" }],
      "display-lg": ["28px", { lineHeight: "34px", letterSpacing: "-0.01em", fontWeight: "600" }],
      title: ["20px", { lineHeight: "28px", fontWeight: "600" }],
      heading: ["16px", { lineHeight: "24px", fontWeight: "600" }],
      body: ["15px", { lineHeight: "22px" }],
      "body-sm": ["13px", { lineHeight: "20px" }],
      label: ["13px", { lineHeight: "16px", fontWeight: "600" }],
      mono: ["13px", { lineHeight: "20px", fontWeight: "500" }],
      xs: ["12px", { lineHeight: "16px" }],
      sm: ["14px", { lineHeight: "20px" }],
      "money-lg": ["24px", { lineHeight: "32px" }],
    },
    extend: {
      /**
       * Spacing tokens map onto Tailwind's default 4px scale, so use the default classes:
       * space-1 = 1 (4px) · space-2 = 2 (8px) · space-3 = 3 (12px) · space-4 = 4 (16px)
       * space-5 = 6 (24px) · space-6 = 8 (32px) · space-7 = 12 (48px) · space-8 = 16 (64px)
       * The token names are also available: p-space-5, gap-space-3, …
       */
      spacing: {
        "space-1": "4px",
        "space-2": "8px",
        "space-3": "12px",
        "space-4": "16px",
        "space-5": "24px",
        "space-6": "32px",
        "space-7": "48px",
        "space-8": "64px",
      },
      maxWidth: { narrow: "720px", page: "1120px", wide: "1440px" },
      keyframes: {
        pulse: { "50%": { opacity: "0.55" } },
      },
    },
  },
  plugins: [],
} satisfies Config;
