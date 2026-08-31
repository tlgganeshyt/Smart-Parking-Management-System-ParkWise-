import { ChevronLeft, Grid2x2, Menu } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';
import { Link, NavLink } from 'react-router-dom';

import { sidebarNavigation } from '../../constants/navigation';
import { cn } from '../../utils/cn';
import { Badge } from '../ui/badge';

type SidebarProps = {
  collapsed: boolean;
  mobileOpen: boolean;
  onCloseMobile: () => void;
  onToggleCollapse: () => void;
};

export function Sidebar({ collapsed, mobileOpen, onCloseMobile, onToggleCollapse }: SidebarProps) {
  const sidebarContent = (
    <div className={cn('flex h-full flex-col', collapsed ? 'px-3 py-4' : 'px-4 py-5')}>
      <div className={cn('mb-6 flex items-center justify-between', collapsed && 'justify-center')}>
        <Link className="flex items-center gap-3 text-white" to="/dashboard">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-[rgb(var(--primary))] to-[rgb(var(--accent))] shadow-lg">
            <Grid2x2 className="h-5 w-5" />
          </div>
          {!collapsed ? (
            <div>
              <p className="text-sm font-semibold tracking-[0.24em] text-[rgb(var(--secondary))]">PARKSENSE AI</p>
              <p className="text-xs text-[rgb(var(--muted))]">Real-time parking intelligence</p>
            </div>
          ) : null}
        </Link>

        {!collapsed ? (
          <button
            className="hidden rounded-full border border-white/10 p-2 text-[rgb(var(--muted))] transition hover:bg-white/5 hover:text-white xl:inline-flex"
            onClick={onToggleCollapse}
            type="button"
          >
            <ChevronLeft className={cn('h-4 w-4 transition', collapsed && 'rotate-180')} />
          </button>
        ) : null}
      </div>

      <div className="mb-5 rounded-[24px] border border-white/8 bg-white/[0.04] p-4 text-center">
        <p className="text-xs uppercase tracking-[0.3em] text-[rgb(var(--muted))]">System Status</p>
        <div className="mt-3 flex items-center justify-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-[rgb(var(--success))] shadow-[0_0_18px_rgba(34,197,94,0.8)]" />
          <p className="text-sm font-medium text-white">Foundation online</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto pr-1">
        {sidebarNavigation
          .filter((item) => !item.hidden)
          .map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                className={({ isActive }) =>
                  cn(
                    'group flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition-all duration-300',
                    isActive
                      ? 'bg-[rgb(var(--primary)/0.16)] text-white shadow-[0_14px_35px_rgba(37,99,235,0.18)]'
                      : 'text-[rgb(var(--muted))] hover:bg-white/[0.05] hover:text-white',
                  )
                }
                key={item.path}
                onClick={onCloseMobile}
                to={item.path}
              >
                <Icon className="h-4 w-4 shrink-0" />
                {!collapsed ? <span>{item.label}</span> : null}
              </NavLink>
            );
          })}
      </nav>

      <div className="mt-4 rounded-[24px] border border-white/8 bg-gradient-to-br from-[rgb(var(--primary)/0.16)] via-[rgb(var(--secondary)/0.08)] to-[rgb(var(--accent)/0.12)] p-4 text-white">
        {!collapsed ? (
          <>
            <Badge variant="info">AI Foundation</Badge>
            <p className="mt-3 text-sm text-[rgb(var(--muted))]">
              Future-ready for maps, prediction, and recommendation layers.
            </p>
          </>
        ) : (
          <div className="flex justify-center text-white">
            <Menu className="h-4 w-4" />
          </div>
        )}
      </div>
    </div>
  );

  return (
    <>
      <aside
        className={cn(
          'hidden h-screen border-r border-white/6 bg-[rgb(var(--card-strong)/0.92)] backdrop-blur-xl xl:block',
          collapsed ? 'w-[92px]' : 'w-[300px]',
        )}
      >
        {sidebarContent}
      </aside>

      <AnimatePresence>
        {mobileOpen ? (
          <motion.div className="fixed inset-0 z-50 xl:hidden" exit={{ opacity: 0 }} initial={{ opacity: 0 }}>
            <button
              aria-label="Close sidebar"
              className="absolute inset-0 bg-slate-950/70"
              onClick={onCloseMobile}
              type="button"
            />
            <motion.aside
              animate={{ x: 0 }}
              className="absolute left-0 top-0 h-full w-[300px] border-r border-white/6 bg-[rgb(var(--card-strong)/0.98)] shadow-[0_30px_80px_rgba(2,6,23,0.5)] backdrop-blur-xl"
              exit={{ x: '-100%' }}
              initial={{ x: '-100%' }}
              transition={{ type: 'spring', stiffness: 260, damping: 28 }}
            >
              {sidebarContent}
            </motion.aside>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </>
  );
}