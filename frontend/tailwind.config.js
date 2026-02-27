/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: "#0a0a0c",
        foreground: "#ffffff",
        primary: {
          DEFAULT: "#6366f1", // Indigo
          vibrant: "#8b5cf6", // Violet
        },
        card: {
          DEFAULT: "rgba(255, 255, 255, 0.03)",
          hover: "rgba(255, 255, 255, 0.06)",
        },
        border: "rgba(255, 255, 255, 0.1)",
      },
      animation: {
        gradient: "gradient 8s linear infinite",
        "pulse-slow": "pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
      keyframes: {
        gradient: {
          "0%, 100%": { backgroundPosition: "0% 50%" },
          "50%": { backgroundPosition: "100% 50%" },
        },
      },
      backgroundImage: {
        "premium-gradient":
          "linear-gradient(to bottom right, #6366f1, #a855f7, #ec4899)",
      },
    },
  },
  plugins: [],
};
