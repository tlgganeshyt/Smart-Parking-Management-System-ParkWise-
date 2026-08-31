import type { InputHTMLAttributes } from 'react';

import { cn } from '../../utils/cn';

type InputProps = InputHTMLAttributes<HTMLInputElement>;

export function Input({ className, ...props }: InputProps) {
  return (
    <input
      className={cn(
        'w-full rounded-2xl border border-[rgb(var(--border)/0.22)] bg-[rgb(var(--card)/0.7)] px-4 py-3 text-sm text-white placeholder:text-[rgb(var(--muted))] shadow-[0_12px_30px_rgba(2,6,23,0.12)] outline-none transition focus:border-[rgb(var(--secondary)/0.7)] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)]',
        className,
      )}
      {...props}
    />
  );
}