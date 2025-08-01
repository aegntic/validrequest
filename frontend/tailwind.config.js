/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        gray: {
          900: '#0f1419',
          800: '#1a1f2e',
          700: '#2d3748',
          600: '#4a5568',
          500: '#718096',
          400: '#a0aec0',
          300: '#cbd5e0',
          200: '#e2e8f0',
          100: '#f7fafc',
        },
        purple: {
          500: '#8b5cf6',
          600: '#7c3aed',
          400: '#a78bfa',
        },
        pink: {
          500: '#ec4899',
          600: '#db2777',
          400: '#f472b6',
        }
      }
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
  ],
}