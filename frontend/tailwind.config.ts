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
        bg: "#FDFBF7",
        bgsoft: "#F5F7FA",
        primary: {
          DEFAULT: "#3B4A9F",
          50: "#EEF0FB",
          100: "#DCE0F5",
          700: "#2F3A85",
          800: "#25306C",
        },
        navy: {
          900: "#0F172A",
          800: "#1E293B",
          700: "#334155",
        },
        ink: "#22252E",
        inksoft: "#6B7080",
        success: "#2E9E8F",
        warning: "#F2A65A",
        danger: "#E4572E",
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
      },
      borderRadius: {
        xl2: "16px",
      },
      boxShadow: {
        card: "0 6px 20px -8px rgba(34, 37, 46, 0.12)",
        soft: "0 2px 10px -4px rgba(34, 37, 46, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;