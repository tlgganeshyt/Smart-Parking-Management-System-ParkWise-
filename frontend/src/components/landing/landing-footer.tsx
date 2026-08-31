export function LandingFooter() {
  return (
    <footer className="rounded-[32px] border border-white/8 bg-[rgb(var(--card)/0.72)] px-6 py-8 text-sm text-[rgb(var(--muted))] md:px-8">
      <div className="grid gap-4 md:grid-cols-3">
        <div>
          <p className="text-base font-semibold text-white">ParkSense AI</p>
          <p className="mt-2 leading-7">Premium parking intelligence foundation designed for modern mobility products.</p>
        </div>
        <div>
          <p className="text-base font-semibold text-white">Product</p>
          <p className="mt-2 leading-7">Landing, dashboard, routing, placeholders, and UI system.</p>
        </div>
        <div>
          <p className="text-base font-semibold text-white">Status</p>
          <p className="mt-2 leading-7">UI foundation complete. Data, maps, APIs, authentication, and ML are intentionally not connected yet.</p>
        </div>
      </div>
    </footer>
  );
}