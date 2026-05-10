// By Carlos Dagorret (c) - 2026
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,jsx,ts,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#f0f7ff",
          500: "#1e40af",
          600: "#1e3a8a",
          700: "#1d35a0",
          800: "#1565c0",
          900: "#0f172a",
        },
        success: {
          100: "#dcfce7",
          500: "#22c55e",
          600: "#16a34a",
          800: "#166534",
        },
        danger: {
          100: "#fee2e2",
          500: "#ef4444",
          600: "#dc2626",
          800: "#991b1b",
        },
        warning: {
          100: "#fef3c7",
          500: "#f59e0b",
          600: "#d97706",
          800: "#92400e",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
