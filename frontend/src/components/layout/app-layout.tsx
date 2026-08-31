import { useState, type ReactNode } from 'react';

import { motion } from 'framer-motion';

import { Footer } from './footer';
import { Sidebar } from './sidebar';
import { TopNavbar } from './top-navbar';
import { useAuth } from '../../context/auth-context';
import { LoginOverlay } from './login-overlay';
import { LoadingSpinner } from '../ui/loading-spinner';

type AppLayoutProps = {
  children: ReactNode;
};

export function AppLayout({ children }: AppLayoutProps) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[rgb(var(--background))] text-white">
        <div className="flex flex-col items-center gap-3">
          <LoadingSpinner />
          <p className="text-sm text-[rgb(var(--muted))]">Verifying credentials...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginOverlay />;
  }

  return (
    <div className="min-h-screen bg-[rgb(var(--background))] text-white">
      <div className="flex min-h-screen">
        <Sidebar
          collapsed={collapsed}
          mobileOpen={mobileSidebarOpen}
          onCloseMobile={() => setMobileSidebarOpen(false)}
          onToggleCollapse={() => setCollapsed((currentCollapsed) => !currentCollapsed)}
        />

        <div className="flex min-w-0 flex-1 flex-col">
          <TopNavbar onMenuClick={() => setMobileSidebarOpen(true)} />

          <motion.main
            animate={{ opacity: 1, y: 0 }}
            className="flex-1 overflow-y-auto px-4 py-6 md:px-6 lg:px-8"
            initial={{ opacity: 0, y: 16 }}
            transition={{ duration: 0.45, ease: 'easeOut' }}
          >
            <div className="mx-auto flex w-full max-w-[1600px] flex-col gap-6">{children}</div>
          </motion.main>

          <Footer />
        </div>
      </div>
    </div>
  );
}