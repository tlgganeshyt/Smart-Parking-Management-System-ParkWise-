import { motion } from 'framer-motion';

import { Badge } from '../components/ui/badge';
import { HeroSection } from '../components/landing/hero-section';
import { FeatureGrid } from '../components/landing/feature-grid';
import { LandingFooter } from '../components/landing/landing-footer';

export function LandingPage() {
  return (
    <main className="min-h-screen px-4 py-4 md:px-6 lg:px-8">
      <motion.div animate={{ opacity: 1 }} initial={{ opacity: 0 }} transition={{ duration: 0.35 }} className="mx-auto flex w-full max-w-[1600px] flex-col gap-6">
        <div className="flex items-center justify-between rounded-[30px] border border-white/8 bg-[rgb(var(--card)/0.7)] px-6 py-4 backdrop-blur-xl">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.35em] text-[rgb(var(--secondary))]">ParkSense AI</p>
            <p className="mt-1 text-sm text-[rgb(var(--muted))]">Intelligent real-time parking prediction and smart space recommendation system</p>
          </div>
          <Badge variant="success">Dark mode default</Badge>
        </div>

        <HeroSection />
        <FeatureGrid />

        <section className="grid gap-4 md:grid-cols-4">
          {[
            ['AI Analytics', 'Actionable insights across occupancy, demand, and routing.'],
            ['Traffic Intelligence', 'Anticipate congestion before it impacts parking choice.'],
            ['Heatmaps', 'Spatial behavior surfaced through future map overlays.'],
            ['Responsive UX', 'Polished across desktop, tablet, and mobile breakpoints.'],
          ].map(([title, description]) => (
            <div key={title} className="rounded-[28px] border border-white/8 bg-white/[0.04] p-5">
              <p className="text-lg font-semibold text-white">{title}</p>
              <p className="mt-3 text-sm leading-7 text-[rgb(var(--muted))]">{description}</p>
            </div>
          ))}
        </section>

        <LandingFooter />
      </motion.div>
    </main>
  );
}