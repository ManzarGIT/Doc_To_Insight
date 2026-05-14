import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#0a1628",
          2: "#0f1f3d",
          3: "#162a52",
        },
        accent: {
          DEFAULT: "#00d4ff",
          2: "#0099cc",
        },
        gold:    "#f5c842",
        emerald: "#00e5a0",
      },
      fontFamily: {
        display: ["Syne", "sans-serif"],
        mono:    ["DM Mono", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;