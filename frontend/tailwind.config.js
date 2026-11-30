/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        teal: {
          50: "#effcf9", 100: "#c9f5ec", 200: "#94ead9", 300: "#58d6c2", 400: "#2bbba8",
          500: "#14a090", 600: "#0d8076", 700: "#0f6660", 800: "#11524e", 900: "#124441",
        },
        forest: { 600: "#166a4f", 700: "#11563f", 800: "#0d4232", 900: "#0a3427" },
        lavender: { 50: "#f6f4fe", 100: "#ede9fc", 200: "#ddd5fa", 300: "#c4b5f4", 500: "#8b74e0", 700: "#5d47b0" },
      },
      fontFamily: {
        sans: ['"Noto Sans"', '"Noto Sans Kannada"', '"Noto Sans Devanagari"', "system-ui", "sans-serif"],
      },
      boxShadow: { card: "0 2px 12px rgba(15, 102, 96, 0.08)", glow: "0 0 0 10px rgba(20,160,144,0.15)" },
      keyframes: {
        ripple: { "0%": { transform: "scale(1)", opacity: "0.6" }, "100%": { transform: "scale(1.9)", opacity: "0" } },
        bar: { "0%,100%": { transform: "scaleY(0.3)" }, "50%": { transform: "scaleY(1)" } },
      },
      animation: { ripple: "ripple 1.6s ease-out infinite", bar: "bar 0.9s ease-in-out infinite" },
    },
  },
  plugins: [],
};
