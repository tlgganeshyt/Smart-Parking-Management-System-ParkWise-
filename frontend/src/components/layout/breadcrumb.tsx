import { ChevronRight } from 'lucide-react';
import type { ReactNode } from 'react';

import { cn } from '../../utils/cn';

export type BreadcrumbItem = {
  label: string;
  href?: string;
  icon?: ReactNode;
};

type BreadcrumbProps = {
  items: BreadcrumbItem[];
  className?: string;
};

export function Breadcrumb({ items, className }: BreadcrumbProps) {
  return (
    <nav aria-label="Breadcrumb" className={cn('flex flex-wrap items-center gap-2 text-sm', className)}>
      {items.map((item, itemIndex) => (
        <span className="flex items-center gap-2" key={`${item.label}-${itemIndex}`}>
          {itemIndex > 0 ? <ChevronRight className="h-4 w-4 text-[rgb(var(--muted))]" /> : null}
          {item.href ? (
            <a className="flex items-center gap-2 text-[rgb(var(--muted))] transition hover:text-white" href={item.href}>
              {item.icon}
              {item.label}
            </a>
          ) : (
            <span className="flex items-center gap-2 font-medium text-white">
              {item.icon}
              {item.label}
            </span>
          )}
        </span>
      ))}
    </nav>
  );
}