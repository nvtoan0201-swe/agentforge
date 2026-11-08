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
  "line-strong",
  "line-control",
  "ink",
  "ink-2",
  "ink-muted",
  "forge",
  "forge-hover",
  "on-forge",
  "forge-tint",
  "forge-ink",
  "teal",
  "on-teal",
  "teal-ink",
  "teal-tint",
  "danger",
  "on-danger",
  "focus-ring",
  "scrim",
  "night",
  "on-night",
  "status-neutral-bg",
  "status-neutral-fg",
  "status-neutral-line",
  "status-info-bg",
  "status-info-fg",
  "status-info-line",
  "status-progress-bg",
  "status-progress-fg",
  "status-progress-line",
  "status-warning-bg",
  "status-warning-fg",
  "status-warning-line",
  "status-success-bg",
  "status-success-fg",
  "status-success-line",
  "status-danger-bg",
  "status-danger-fg",
  "status-danger-line",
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
      sm: "6px",
      md: "8px",
      lg: "10px",
      xl: "12px",
      "2xl": "16px",
      full: "999px",
    },
    boxShadow: {
      none: "none",
      raised: "var(--shadow-raised)",
      control: "var(--shadow-control)",
      forge: "var(--shadow-forge)",
      overlay: "var(--shadow-overlay)",
    },
    fontFamily: {
      display: "var(--font-display)",
      sans: "var(--font-sans)",
      mono: "var(--font-mono)",
    },
    fontSize: {
      "display-2xl": ["56px", { lineHeight: "60px", letterSpacing: "-0.045em", fontWeight: "600" }],
      "display-xl": ["40px", { lineHeight: "44px", letterSpacing: "-0.04em", fontWeight: "600" }],
      "display-lg": ["32px", { lineHeight: "38px", letterSpacing: "-0.04em", fontWeight: "600" }],
      title: ["20px", { lineHeight: "28px", letterSpacing: "-0.02em", fontWeight: "600" }],
      heading: ["16px", { lineHeight: "24px", letterSpacing: "-0.01em", fontWeight: "600" }],
      body: ["14px", { lineHeight: "21px" }],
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
      /** Keyframes live in globals.css (af-rise, af-pop, af-grow, af-blink). */
      animation: {
        rise: "af-rise 0.6s var(--ease-out) both",
        pop: "af-pop 0.6s var(--ease-out) both",
        grow: "af-grow 0.9s var(--ease-out) both",
        blink: "af-blink 1.2s ease-in-out infinite",
      },
      transitionTimingFunction: { out: "var(--ease-out)" },
    },
  },
  plugins: [],
} satisfies Config;
