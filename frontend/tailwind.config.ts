import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        panel: {
          DEFAULT: "var(--color-panel)",
          light: "var(--color-panel-light)",
          border: "var(--color-panel-border)",
        },
        hazard: "#F2B705",
        readout: "#FF9F1C",
        danger: "#E4572E",
        safe: "#4CAF6D",
        ink: {
          DEFAULT: "var(--color-ink)",
          muted: "var(--color-ink-muted)",
        },
        input: {
          DEFAULT: "var(--color-input-bg)",
          muted: "var(--color-input-muted-bg)",
        },
        badge: "var(--color-badge-bg)",
        gauge: {
          tick: "var(--color-gauge-tick)",
        },
      },
      fontFamily: {
        display: ["var(--font-display)"],
        body: ["var(--font-body)"],
        mono: ["var(--font-mono)"],
      },
      backgroundImage: {
        "diagonal-hazard":
          "repeating-linear-gradient(135deg, #F2B705 0, #F2B705 10px, var(--color-diagonal-stripe) 10px, var(--color-diagonal-stripe) 20px)",
      },
    },
  },
  plugins: [],
};
export default config;
