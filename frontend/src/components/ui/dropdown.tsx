import { useEffect, useRef, useState, type ReactNode } from 'react';

import { ChevronDown } from 'lucide-react';

import { cn } from '../../utils/cn';

export type DropdownItem = {
  label: string;
  onClick?: () => void;
  destructive?: boolean;
};

type DropdownProps = {
  trigger: ReactNode;
  items: DropdownItem[];
  align?: 'left' | 'right';
  className?: string;
};

export function Dropdown({ trigger, items, align = 'right', className }: DropdownProps) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (rootRef.current && !rootRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div ref={rootRef} className={cn('relative inline-flex', className)}>
      <button
        className="inline-flex items-center gap-2 rounded-full border border-[rgb(var(--border)/0.18)] bg-[rgb(var(--card)/0.72)] px-4 py-2 text-sm font-medium text-white transition hover:bg-white/[0.06]"
        onClick={() => setOpen((currentOpen) => !currentOpen)}
        type="button"
      >
        {trigger}
        <ChevronDown className="h-4 w-4 text-[rgb(var(--muted))]" />
      </button>

      {open ? (
        <div
          className={cn(
            'absolute z-40 mt-3 w-56 overflow-hidden rounded-3xl border border-[rgb(var(--border)/0.16)] bg-[rgb(var(--card-strong)/0.96)] shadow-[0_30px_70px_rgba(2,6,23,0.4)] backdrop-blur-xl',
            align === 'right' ? 'right-0' : 'left-0',
          )}
        >
          {items.map((item) => (
            <button
              key={item.label}
              className={cn(
                'flex w-full items-center px-4 py-3 text-left text-sm transition hover:bg-white/[0.06]',
                item.destructive ? 'text-[rgb(var(--danger))]' : 'text-white',
              )}
              onClick={() => {
                item.onClick?.();
                setOpen(false);
              }}
              type="button"
            >
              {item.label}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}