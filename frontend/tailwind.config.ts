import type { Config } from 'tailwindcss';

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: {
          50: '#f7f8fb',
          100: '#eef1f7',
          200: '#d8dfec',
          300: '#b5c2d6',
          400: '#7f95b6',
          500: '#51657f',
          600: '#36475d',
          700: '#243246',
          800: '#17202f',
          900: '#0d121b',
        },
      },
    },
  },
  plugins: [],
} satisfies Config;