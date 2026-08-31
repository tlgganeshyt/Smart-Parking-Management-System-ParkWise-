import type { HTMLAttributes, ReactNode } from 'react';

import { cn } from '../../utils/cn';

type BadgeVariant = 'default' | 'success' | 'warning' | 'danger' | 'info';

type BadgeProps = HTMLAttributes<HTMLSpanElement> & {
  children: ReactNode;
  variant?: BadgeVariant;
};

const badgeVariants: Record<BadgeVariant, string> = {
  default: 'bg-white/10 text-white',
  success: 'bg-[rgb(var(--success)/0.16)] text-[rgb(var(--success))]',
  warning: 'bg-[rgb(var(--warning)/0.18)] text-[rgb(var(--warning))]',
  danger: 'bg-[rgb(var(--danger)/0.16)] text-[rgb(var(--danger))]',
  info: 'bg-[rgb(var(--secondary)/0.18)] text-[rgb(var(--secondary))]',
};

export function Badge({ variant = 'default', className, children, ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold tracking-wide',
        badgeVariants[variant],
        className,
      )}
      {...props}
    >
      {children}
    </span>
  );
}