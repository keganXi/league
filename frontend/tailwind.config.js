/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      fontSize: {
        "g-lg": "22px",
        "g-xlg": "55px",
        "timeline": "13.5px"
      },

      colors: {
        "pl-red": "#e90052",
        "g-pl-purple": "#37003c",
        "g-black": "#191919",
        "g-dark-blue": "#1b1434",
      },

      width: {
        "g-full": "1000px",
      },

    },
  },
  plugins: [],
}

