import { MoonStar, SunMedium } from 'lucide-react';

import { useTheme } from '../../context/theme-context';

export function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();

  return (
    <button
      aria-label="Toggle theme"
      className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-[rgb(var(--border)/0.18)] bg-[rgb(var(--card)/0.72)] text-white transition hover:-translate-y-0.5 hover:bg-white/[0.06]"
      onClick={toggleTheme}
      type="button"
    >
      {theme === 'dark' ? <SunMedium className="h-4 w-4" /> : <MoonStar className="h-4 w-4" />}
    </button>
  );
}