import { CheckCircle2, AlertTriangle, XCircle, Info } from 'lucide-react';
import type { ReactNode } from 'react';

import { motion } from 'framer-motion';

type ToastVariant = 'success' | 'warning' | 'danger' | 'info';

type ToastProps = {
  title: string;
  message?: string;
  variant?: ToastVariant;
  action?: ReactNode;
};

const variantMap: Record<ToastVariant, { icon: typeof CheckCircle2; className: string }> = {
  success: { icon: CheckCircle2, className: 'border-[rgb(var(--success)/0.22)] bg-[rgb(var(--success)/0.1)]' },
  warning: { icon: AlertTriangle, className: 'border-[rgb(var(--warning)/0.22)] bg-[rgb(var(--warning)/0.1)]' },
  danger: { icon: XCircle, className: 'border-[rgb(var(--danger)/0.22)] bg-[rgb(var(--danger)/0.1)]' },
  info: { icon: Info, className: 'border-[rgb(var(--secondary)/0.22)] bg-[rgb(var(--secondary)/0.1)]' },
};

export function ToastNotification({ title, message, variant = 'info', action }: ToastProps) {
  const Icon = variantMap[variant].icon;

  return (
    <motion.div
      animate={{ opacity: 1, y: 0 }}
      className={`rounded-3xl border p-4 text-white shadow-[0_20px_55px_rgba(15,23,42,0.36)] backdrop-blur-xl ${variantMap[variant].className}`}
      initial={{ opacity: 0, y: 12 }}
    >
      <div className="flex items-start gap-3">
        <Icon className="mt-0.5 h-5 w-5 text-white" />
        <div className="flex-1">
          <p className="font-semibold">{title}</p>
          {message ? <p className="mt-1 text-sm text-[rgb(var(--muted))]">{message}</p> : null}
        </div>
        {action}
      </div>
    </motion.div>
  );
}