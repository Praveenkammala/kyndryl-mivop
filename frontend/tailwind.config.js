/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#fff1f0',
          500: '#ff462d',
          600: '#e0351d',
          700: '#b82512',
        },
      },
    },
  },
  plugins: [],
}
