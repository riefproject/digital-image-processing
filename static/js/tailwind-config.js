tailwind.config = {
  theme: {
    extend: {
      colors: {
        slate: { 25: "#fcfdff", 75: "#f8fafc" },
        brand: {
          50: "#eff8ff",
          100: "#dbeefe",
          500: "#0ea5e9",
          600: "#0284c7",
          700: "#0369a1",
        },
      },
      fontFamily: {
        sans: ["Plus Jakarta Sans", "ui-sans-serif", "system-ui"],
      },
      boxShadow: {
        card: "0 10px 30px -18px rgba(15, 23, 42, 0.12)",
        soft: "0 2px 8px rgba(15, 23, 42, 0.04)",
      },
    },
  },
};
