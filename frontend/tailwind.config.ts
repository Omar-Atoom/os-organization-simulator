import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        obsidian: "#0F1117",
        surface: "#161922",
      },
      fontFamily: {
        sans: ["Cairo", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Consolas", "monospace"],
      },
      keyframes: {
        "border-beam": {
          "100%": { "offset-distance": "100%" },
        },
        shiny: {
          "0%": { "background-position": "200% center" },
          "100%": { "background-position": "-200% center" },
        },
        "aurora-drift": {
          "0%, 100%": { transform: "translate(0px, 0px) scale(1)" },
          "50%": { transform: "translate(24px, -14px) scale(1.06)" },
        },
      },
      animation: {
        "border-beam": "border-beam 8s linear infinite",
        shiny: "shiny 4.5s linear infinite",
        aurora: "aurora-drift 16s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
