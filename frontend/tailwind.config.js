/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        'sans': ['Pretendard', 'Noto Sans KR', '-apple-system', 'BlinkMacSystemFont', 'sans-serif'],
      },
      colors: {
        'bsc': {
          'financial': {
            DEFAULT: '#3b82f6',
            light: '#eff6ff',
            dark: '#1d4ed8'
          },
          'customer': {
            DEFAULT: '#8b5cf6',
            light: '#ede9fe',
            dark: '#6d28d9'
          },
          'internal': {
            DEFAULT: '#10b981',
            light: '#d1fae5',
            dark: '#047857'
          },
          'learning': {
            DEFAULT: '#f59e0b',
            light: '#fef3c7',
            dark: '#b45309'
          }
        }
      },
      boxShadow: {
        'soft': '0 2px 8px rgba(0, 0, 0, 0.04)',
        'card': '0 1px 3px rgba(0, 0, 0, 0.08)',
      },
      animation: {
        'slide-up': 'slideUp 0.3s ease-out',
        'fade-in': 'fadeIn 0.2s ease-out',
      },
      keyframes: {
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' }
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' }
        }
      }
    },
  },
  plugins: [],
}
