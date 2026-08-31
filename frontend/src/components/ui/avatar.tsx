import type { HTMLAttributes } from 'react';

import { cn } from '../../utils/cn';

type AvatarProps = HTMLAttributes<HTMLDivElement> & {
  name: string;
  imageUrl?: string;
};

function getInitials(name: string) {
  return name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('');
}

export function Avatar({ name, imageUrl, className, ...props }: AvatarProps) {
  return (
    <div
      className={cn(
        'flex h-11 w-11 items-center justify-center overflow-hidden rounded-full border border-white/10 bg-gradient-to-br from-[rgb(var(--primary))] to-[rgb(var(--accent))] text-sm font-bold text-white shadow-lg',
        className,
      )}
      {...props}
    >
      {imageUrl ? (
        <img alt={name} className="h-full w-full object-cover" src={imageUrl} />
      ) : (
        <span>{getInitials(name)}</span>
      )}
    </div>
  );
}