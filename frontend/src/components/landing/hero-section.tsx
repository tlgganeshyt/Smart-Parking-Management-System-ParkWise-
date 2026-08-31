import { ArrowRight, Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';

import { PrimaryButton, SecondaryButton } from '../ui/button';
import { Badge } from '../ui/badge';
import { Card } from '../ui/card';

export function HeroSection() {
  return (
    <section className="relative overflow-hidden rounded-[36px] border border-white/8 bg-[linear-gradient(145deg,rgba(15,23,42,0.9),rgba(17,24,39,0.82))] px-6 py-10 shadow-[0_30px_90px_rgba(2,6,23,0.45)] md:px-10 lg:px-12 lg:py-14">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(56,189,248,0.16),transparent_30%),radial-gradient(circle_at_bottom_left,rgba(20,184,166,0.12),transparent_32%)]" />
      <div className="relative grid gap-10 lg:grid-cols-[1.1fr_0.9fr] lg:items-center">
        <motion.div
          animate={{ opacity: 1, y: 0 }}
          initial={{ opacity: 0, y: 20 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
        >
          <Badge variant="info" className="mb-6">
            AI-Driven Smart Parking
          </Badge>
          <h1 className="max-w-3xl text-4xl font-semibold tracking-tight text-white sm:text-5xl lg:text-7xl">
            Predict Parking Before You Arrive
          </h1>
          <p className="mt-6 max-w-2xl text-base leading-8 text-[rgb(var(--muted))] sm:text-lg">
            ParkSense AI is a premium parking intelligence experience that combines future-ready prediction,
            map-centric awareness, and recommendation-first UX into a modern SaaS interface.
          </p>

          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link to="/dashboard">
              <PrimaryButton className="w-full sm:w-auto">
                Get Started
                <ArrowRight className="h-4 w-4" />
              </PrimaryButton>
            </Link>
            <a href="#features">
              <SecondaryButton className="w-full sm:w-auto">Learn More</SecondaryButton>
            </a>
          </div>

          <div className="mt-10 grid gap-4 sm:grid-cols-3">
            {[
              { label: 'Prediction Accuracy', value: '96.4%' },
              { label: 'Avg. Search Time Saved', value: '4.8 min' },
              { label: 'Active City Zones', value: '120+' },
            ].map((stat) => (
              <div key={stat.label} className="rounded-[24px] border border-white/8 bg-white/[0.04] p-4">
                <p className="text-sm text-[rgb(var(--muted))]">{stat.label}</p>
                <p className="mt-2 text-2xl font-semibold text-white">{stat.value}</p>
              </div>
            ))}
          </div>
        </motion.div>

        <motion.div
          animate={{ opacity: 1, y: 0, scale: 1 }}
          className="relative"
          initial={{ opacity: 0, y: 24, scale: 0.98 }}
          transition={{ duration: 0.7, ease: 'easeOut', delay: 0.08 }}
        >
          <Card className="relative overflow-hidden p-6">
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(37,99,235,0.18),transparent_48%)]" />
            <div className="relative flex min-h-[360px] flex-col justify-between rounded-[28px] border border-white/6 bg-[rgb(var(--card-strong)/0.72)] p-6">
              <div className="flex items-center justify-between text-[rgb(var(--muted))]">
                <span className="inline-flex items-center gap-2 text-sm font-medium text-white">
                  <Sparkles className="h-4 w-4 text-[rgb(var(--secondary))]" />
                  Intelligent Core Engine
                </span>
                <span className="rounded-full bg-emerald-500/10 border border-emerald-500/20 px-3 py-1 text-xs font-semibold text-emerald-400">Core Active</span>
              </div>

              <div className="flex flex-1 items-center justify-center py-10">
                <div className="relative flex h-56 w-56 items-center justify-center rounded-full border border-[rgb(var(--secondary)/0.22)] bg-[rgb(var(--background)/0.6)] shadow-[inset_0_0_80px_rgba(56,189,248,0.08)]">
                  <div className="absolute inset-6 rounded-full border border-[rgb(var(--primary)/0.24)]" />
                  <div className="absolute inset-12 rounded-full border border-[rgb(var(--accent)/0.18)]" />
                  <div className="h-24 w-24 rounded-[34px] bg-gradient-to-br from-[rgb(var(--primary))] via-[rgb(var(--secondary))] to-[rgb(var(--accent))] shadow-[0_20px_50px_rgba(37,99,235,0.4)]" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 text-center text-sm text-white">
                {['Prediction', 'Recommendation', 'Analytics'].map((item) => (
                  <div key={item} className="rounded-2xl border border-white/8 bg-white/[0.04] px-3 py-3">
                    {item}
                  </div>
                ))}
              </div>
            </div>
          </Card>
        </motion.div>
      </div>
    </section>
  );
}