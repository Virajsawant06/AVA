import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'ava-primary': '#3B82F6',
        'ava-secondary': '#10B981',
        'ava-accent': '#F59E0B',
        'ava-dark': '#1F2937',
        'ava-light': '#F9FAFB',
      }
    },
  },
  plugins: [],
  // Optimize for production bundle size
  corePlugins: {
    // Disable unused features to reduce bundle size
    backdropBlur: false,
    backdropBrightness: false,
    backdropContrast: false,
    backdropGrayscale: false,
    backdropHueRotate: false,
    backdropInvert: false,
    backdropOpacity: false,
    backdropSaturate: false,
    backdropSepia: false,
    blur: false,
    brightness: false,
    contrast: false,
    dropShadow: false,
    grayscale: false,
    hueRotate: false,
    invert: false,
    saturate: false,
    sepia: false,
  },
}
export default config