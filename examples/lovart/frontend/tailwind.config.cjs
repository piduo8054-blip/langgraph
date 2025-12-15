/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        canvas: {
          light: "#f5f7fb",
          dark: "#0f172a",
        },
        panel: {
          light: "rgba(255,255,255,0.8)",
          dark: "rgba(17,24,39,0.65)",
        },
      },
    },
  },
  plugins: [],
};
