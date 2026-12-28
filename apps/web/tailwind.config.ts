import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg: "#09090b",
        panel: "#111114",
        border: "#27272a",
      },
    },
  },
  plugins: [],
};
export default config;
