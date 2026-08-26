import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        limes: {
          teal: "#01696F",
          maroon: "#8B0000",
          green: "#2E7D32",
        },
      },
      fontFamily: {
        heading: ["Satoshi", "system-ui", "sans-serif"],
        body: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
