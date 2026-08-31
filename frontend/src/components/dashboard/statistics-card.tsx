import { ArrowUpRight } from 'lucide-react';
import { motion } from 'framer-motion';

import { Card } from '../ui/card';
import { cn } from '../../utils/cn';

type StatisticsCardProps = {
  label: string;
  value: string;
  change?: string;
  icon: React.ComponentType<{ className?: string }>;
  accent?: 'primary' | 'secondary' | 'accent' | 'success';
};

const accentClasses = {
  primary: 'from-[rgb(var(--primary)/0.22)] to-transparent text-[rgb(var(--primary))]',
  secondary: 'from-[rgb(var(--secondary)/0.22)] to-transparent text-[rgb(var(--secondary))]',
  accent: 'from-[rgb(var(--accent)/0.22)] to-transparent text-[rgb(var(--accent))]',
  success: 'from-[rgb(var(--success)/0.22)] to-transparent text-[rgb(var(--success))]',
};

export function StatisticsCard({ label, value, change, icon: Icon, accent = 'primary' }: StatisticsCardProps) {
  return (
    <motion.div whileHover={{ y: -4 }} transition={{ type: 'spring', stiffness: 300, damping: 24 }}>
      <Card className="relative overflow-hidden p-5">
        <div className={cn('absolute right-0 top-0 h-24 w-24 rounded-bl-full bg-gradient-to-br blur-2xl', accentClasses[accent])} />
        <div className="relative flex items-start justify-between gap-4">
          <div>
            <p className="text-sm text-[rgb(var(--muted))]">{label}</p>
            <p className="mt-3 text-3xl font-semibold tracking-tight text-white">{value}</p>
            {change ? (
              <p className="mt-3 inline-flex items-center gap-1 rounded-full bg-[rgb(var(--success)/0.1)] px-3 py-1 text-xs font-semibold text-[rgb(var(--success))]">
                <ArrowUpRight className="h-3.5 w-3.5" />
                {change}
              </p>
            ) : null}
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/10 bg-white/5 text-white backdrop-blur">
            <Icon className="h-5 w-5" />
          </div>
        </div>
      </Card>
    </motion.div>
  );
}