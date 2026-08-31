import { Menu, Sparkles } from 'lucide-react';

import { motion } from 'framer-motion';
import { SearchBox } from '../ui/search-box';
import { NotificationBell, ProfileMenu } from './profile-menu';
import { ThemeToggle } from './theme-toggle';

type TopNavbarProps = {
  onMenuClick: () => void;
};

export function TopNavbar({ onMenuClick }: TopNavbarProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-white/5 bg-[rgba(15,23,42,0.78)] px-4 py-4 backdrop-blur-xl md:px-6 lg:px-8">
      <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
        <div className="flex items-center gap-3 xl:gap-4">
          <button
            aria-label="Open menu"
            className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-[rgb(var(--border)/0.18)] bg-[rgb(var(--card)/0.72)] text-white transition hover:-translate-y-0.5 hover:bg-white/[0.06] xl:hidden"
            onClick={onMenuClick}
            type="button"
          >
            <Menu className="h-4 w-4" />
          </button>

          <div>
            <div className="flex items-center gap-2 text-[rgb(var(--secondary))]">
              <Sparkles className="h-4 w-4" />
              <p className="text-xs font-semibold uppercase tracking-[0.35em]">ParkSense AI</p>
            </div>
            <h1 className="mt-1 text-lg font-semibold text-white md:text-xl">Intelligent Real-Time Parking Platform</h1>
          </div>
        </div>

        <div className="flex flex-1 items-center gap-3 xl:max-w-4xl xl:justify-end">
          <SearchBox className="hidden flex-1 xl:block xl:max-w-xl" />
          <div className="hidden xl:block">
            <motion.div whileHover={{ y: -2 }} whileTap={{ scale: 0.98 }}>
              <ThemeToggle />
            </motion.div>
          </div>
          <NotificationBell />
          <ProfileMenu />
        </div>
      </div>

      <div className="mt-4 xl:hidden">
        <SearchBox />
      </div>
    </header>
  );
}