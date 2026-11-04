import type { Config } from "tailwindcss";

// Colours live in CSS variables (styles/globals.css) so light/dark share one palette definition.
const v = (name: string) => `rgb(var(--${name}) / <alpha-value>)`;

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./hooks/**/*.{ts,tsx}",
    "./context/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: v("bg"),
        surface: v("surface"),
        sunken: v("sunken"),
        line: v("line"),
        ink: v("ink"),
        muted: v("muted"),
        brand: v("brand"),
        "brand-soft": v("brand-soft"),
        "on-brand": v("on-brand"),
        crimson: v("crimson"),
        accent: v("accent"),
        "accent-soft": v("accent-soft"),
        danger: v("danger"),
        ok: v("ok"),
      },
      fontFamily: {
        sans: ["var(--font-sans)", "var(--font-deva)", "system-ui", "sans-serif"],
      },
      keyframes: {
        dot: {
          "0%, 80%, 100%": { opacity: "0.25", transform: "translateY(0)" },
          "40%": { opacity: "1", transform: "translateY(-3px)" },
        },
        caret: { "0%, 100%": { opacity: "1" }, "50%": { opacity: "0" } },
        sheet: { from: { transform: "translateX(-100%)" }, to: { transform: "translateX(0)" } },
        pop: { from: { opacity: "0", transform: "scale(0.97)" }, to: { opacity: "1", transform: "scale(1)" } },
      },
      animation: {
        dot: "dot 1.2s infinite ease-in-out",
        caret: "caret 1s steps(1) infinite",
        sheet: "sheet 0.2s ease-out",
        pop: "pop 0.15s ease-out",
      },
    },
  },
  plugins: [],
};
export default config;
