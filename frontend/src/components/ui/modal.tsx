import { X } from 'lucide-react';
import type { ReactNode } from 'react';

import { motion, AnimatePresence } from 'framer-motion';

type ModalProps = {
  open: boolean;
  title: string;
  description?: string;
  onClose: () => void;
  children: ReactNode;
};

export function Modal({ open, title, description, onClose, children }: ModalProps) {
  return (
    <AnimatePresence>
      {open ? (
        <motion.div
          animate={{ opacity: 1 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 px-4 backdrop-blur-sm"
          exit={{ opacity: 0 }}
          initial={{ opacity: 0 }}
          onClick={onClose}
        >
          <motion.div
            animate={{ opacity: 1, y: 0, scale: 1 }}
            className="w-full max-w-2xl rounded-[32px] border border-white/10 bg-[rgb(var(--card-strong)/0.96)] p-6 text-white shadow-[0_30px_80px_rgba(2,6,23,0.48)]"
            exit={{ opacity: 0, y: 20, scale: 0.98 }}
            initial={{ opacity: 0, y: 20, scale: 0.98 }}
            onClick={(event) => event.stopPropagation()}
          >
            <div className="mb-6 flex items-start justify-between gap-4">
              <div>
                <h3 className="text-xl font-semibold">{title}</h3>
                {description ? <p className="mt-2 text-sm text-[rgb(var(--muted))]">{description}</p> : null}
              </div>
              <button
                className="rounded-full border border-white/10 p-2 text-[rgb(var(--muted))] transition hover:bg-white/5 hover:text-white"
                onClick={onClose}
                type="button"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            {children}
          </motion.div>
        </motion.div>
      ) : null}
    </AnimatePresence>
  );
}