import type { ReactNode } from 'react';

import { cn } from '../../utils/cn';

export type TableColumn<T> = {
  header: string;
  accessor: keyof T | ((row: T) => ReactNode);
};

type TableProps<T> = {
  columns: Array<TableColumn<T>>;
  rows: T[];
  className?: string;
};

export function Table<T extends Record<string, unknown>>({ columns, rows, className }: TableProps<T>) {
  return (
    <div className={cn('overflow-hidden rounded-[28px] border border-[rgb(var(--border)/0.16)] bg-[rgb(var(--card)/0.72)]', className)}>
      <table className="w-full border-collapse text-left text-sm text-white">
        <thead className="bg-white/5 text-[rgb(var(--muted))]">
          <tr>
            {columns.map((column) => (
              <th key={column.header} className="px-5 py-4 font-medium">
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex} className="border-t border-white/5 hover:bg-white/[0.03]">
              {columns.map((column) => (
                <td key={column.header} className="px-5 py-4 text-[rgb(var(--muted))]">
                  {typeof column.accessor === 'function'
                    ? column.accessor(row)
                    : String(row[column.accessor] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}