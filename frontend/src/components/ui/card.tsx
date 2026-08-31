import type { HTMLAttributes, ReactNode } from 'react';

import { cn } from '../../utils/cn';

type CardProps = HTMLAttributes<HTMLDivElement> & {
  children: ReactNode;
};

export function Card({ className, children, ...props }: CardProps) {
  return (
    <div
      className={cn(
        'rounded-[28px] border border-[rgb(var(--border)/0.16)] bg-[rgb(var(--card)/0.72)] shadow-[0_20px_60px_rgba(15,23,42,0.24)] backdrop-blur-xl',
        className,
      )}
      {...props}
    >
      {children}
    </div>
  );
}