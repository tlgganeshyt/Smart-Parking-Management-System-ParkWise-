import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Sliders, Sun, Moon, Database, ShieldAlert, Cpu, Heart, CheckCircle2 } from 'lucide-react';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { useTheme } from '../context/theme-context';
import api from '../services/api';

export function SettingsPage() {
  const { theme, toggleTheme } = useTheme();
  const [healthStatus, setHealthStatus] = useState<'healthy' | 'unhealthy' | 'querying'>('querying');

  useEffect(() => {
    api.get('/health')
      .then(res => {
        if (res.data && res.data.status === 'ok') {
          setHealthStatus('healthy');
        } else {
          setHealthStatus('unhealthy');
        }
      })
      .catch(err => {
        console.error('API health check failed:', err);
        setHealthStatus('unhealthy');
      });
  }, []);

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">System Settings</h2>
            <p className="mt-3 max-w-3xl text-base leading-7 text-[rgb(var(--muted))]">
              Manage local display themes, verify backend server health, and monitor database telemetry.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info">Console Configuration</Badge>
            <Badge variant="success">Active</Badge>
          </div>
        </div>

        {/* Settings Grid */}
        <div className="grid gap-6 md:grid-cols-2">
          {/* Theme card */}
          <Card className="p-6">
            <h3 className="text-lg font-semibold text-white border-b border-white/5 pb-3 flex items-center gap-2">
              {theme === 'dark' ? <Moon className="h-5 w-5 text-indigo-400" /> : <Sun className="h-5 w-5 text-amber-500" />}
              Appearance Configuration
            </h3>
            
            <p className="mt-4 text-sm text-[rgb(var(--muted))] leading-relaxed">
              ParkSense AI operates on a modern glassmorphic look. Choose your preferred display theme for the command center.
            </p>

            <div className="mt-6 flex items-center justify-between rounded-2xl border border-white/5 bg-slate-900/50 p-4">
              <div>
                <span className="block text-sm font-semibold text-white">Active Theme</span>
                <span className="text-xs text-[rgb(var(--muted))] capitalize">{theme} mode enabled</span>
              </div>
              <button
                onClick={toggleTheme}
                className="flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-md hover:bg-indigo-500 transition-all duration-300"
              >
                {theme === 'dark' ? (
                  <>
                    <Sun className="h-4 w-4" /> Light Mode
                  </>
                ) : (
                  <>
                    <Moon className="h-4 w-4" /> Dark Mode
                  </>
                )}
              </button>
            </div>
          </Card>

          {/* System Health Card */}
          <Card className="p-6">
            <h3 className="text-lg font-semibold text-white border-b border-white/5 pb-3 flex items-center gap-2">
              <Database className="h-5 w-5 text-emerald-400" />
              API Connection Telemetry
            </h3>

            <div className="mt-4 space-y-4">
              <div className="flex justify-between items-center rounded-2xl border border-white/5 bg-slate-900/50 p-4">
                <div>
                  <span className="block text-sm font-semibold text-white">FastAPI Backend Status</span>
                  <span className="text-xs text-[rgb(var(--muted))]">
                    Endpoint: <code className="text-indigo-400">{import.meta.env.VITE_API_BASE_URL || '/api/v1'}</code>
                  </span>
                </div>
                {healthStatus === 'querying' ? (
                  <Badge variant="default">Checking...</Badge>
                ) : healthStatus === 'healthy' ? (
                  <Badge variant="success">Healthy</Badge>
                ) : (
                  <Badge variant="danger">Connection Down</Badge>
                )}
              </div>

              <div className="grid grid-cols-2 gap-4 text-xs pt-2">
                <div className="rounded-xl border border-white/5 bg-white/[0.01] p-3 text-[rgb(var(--muted))]">
                  <span>Environment Mode</span>
                  <div className="text-sm font-bold text-white mt-1 capitalize">
                    {import.meta.env.MODE || 'Production'}
                  </div>
                </div>
                <div className="rounded-xl border border-white/5 bg-white/[0.01] p-3 text-[rgb(var(--muted))]">
                  <span>WebSockets Connection</span>
                  <div className="text-sm font-bold text-emerald-400 mt-1">
                    Online
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}