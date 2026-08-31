import { Link } from 'react-router-dom';

import { PrimaryButton } from '../components/ui/button';

export function NotFoundPage() {
  return (
    <main className="flex min-h-screen items-center justify-center px-6 py-16 text-white">
      <div className="max-w-xl text-center">
        <p className="text-sm uppercase tracking-[0.35em] text-[rgb(var(--secondary))]">404</p>
        <h1 className="mt-4 text-4xl font-semibold sm:text-5xl">Page not found</h1>
        <p className="mt-4 text-base leading-8 text-[rgb(var(--muted))]">
          The requested route does not exist in the ParkSense AI UI foundation.
        </p>
        <div className="mt-8 flex justify-center">
          <Link to="/">
            <PrimaryButton>Return Home</PrimaryButton>
          </Link>
        </div>
      </div>
    </main>
  );
}