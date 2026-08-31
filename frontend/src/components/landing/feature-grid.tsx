import { motion } from 'framer-motion';
import { Activity, BrainCircuit, MapPinned, ThermometerSun, Waves } from 'lucide-react';

import { Card } from '../ui/card';
import { Badge } from '../ui/badge';

const features = [
  { title: 'Parking Prediction', description: 'Forecast availability before the driver arrives.', icon: BrainCircuit },
  { title: 'Smart Recommendation', description: 'Recommend the best space based on context and demand.', icon: Activity },
  { title: 'Traffic Awareness', description: 'Surface congestion patterns and route pressure.', icon: ThermometerSun },
  { title: 'AI Analytics', description: 'Explain occupancy, demand spikes, and trend changes.', icon: Waves },
  { title: 'Google Maps Ready', description: 'Designed for future map overlays and spatial intelligence.', icon: MapPinned },
];

export function FeatureGrid() {
  return (
    <section id="features" className="space-y-6">
      <div className="flex items-end justify-between gap-4">
        <div>
          <Badge variant="info">Core Capabilities</Badge>
          <h2 className="mt-4 text-2xl font-semibold text-white sm:text-3xl">Modern SaaS interface, built for clarity and speed</h2>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {features.map((feature, index) => {
          const Icon = feature.icon;

          return (
            <motion.div
              animate={{ opacity: 1, y: 0 }}
              initial={{ opacity: 0, y: 18 }}
              key={feature.title}
              transition={{ duration: 0.45, delay: index * 0.05 }}
              whileHover={{ y: -5 }}
            >
              <Card className="h-full p-5">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-[rgb(var(--primary)/0.2)] to-[rgb(var(--accent)/0.18)] text-white">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-5 text-lg font-semibold text-white">{feature.title}</h3>
                <p className="mt-3 text-sm leading-7 text-[rgb(var(--muted))]">{feature.description}</p>
              </Card>
            </motion.div>
          );
        })}
      </div>
    </section>
  );
}