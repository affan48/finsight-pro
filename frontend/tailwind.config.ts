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
        primary: {
          DEFAULT: "#172C4D",
          hover: "#11223C",
          light: "#253E66",
          50: "#F0F4F9",
          100: "#DCE5F1",
          200: "#B8CBE3",
          300: "#94B1D5",
          400: "#5D85B8",
          500: "#36639B",
          600: "#254C80",
          700: "#1E3B66",
          800: "#172C4D",
          900: "#101F37",
        },
        background: "#F6F8FC",
        card: "#FFFFFF",
        border: "#E6EBF2",
        muted: "#6B7A90",
        surface: {
          50: "#F9FAFC",
          100: "#F3F5F9",
          200: "#E6EBF2",
        },
        financial: {
          asset: "#0284C7", // Sky blue
          liability: "#E11D48", // Rose / Red
          equity: "#7C3AED", // Purple
          revenue: "#059669", // Emerald Green
          expense: "#D97706", // Amber
        }
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["JetBrains Mono", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
      },
      boxShadow: {
        card: "0 1px 3px 0 rgba(23, 44, 77, 0.05), 0 1px 2px -1px rgba(23, 44, 77, 0.05)",
        "card-hover": "0 4px 6px -1px rgba(23, 44, 77, 0.08), 0 2px 4px -2px rgba(23, 44, 77, 0.06)",
        modal: "0 20px 25px -5px rgba(23, 44, 77, 0.15), 0 8px 10px -6px rgba(23, 44, 77, 0.1)",
      }
    },
  },
  plugins: [],
};

export default config;

