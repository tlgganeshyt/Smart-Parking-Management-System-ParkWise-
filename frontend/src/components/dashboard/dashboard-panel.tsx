import { ShieldCheck, Sparkles, TriangleAlert, Zap } from 'lucide-react';

import { Card } from '../ui/card';
import { Badge } from '../ui/badge';

type DashboardPanelProps = {
  probabilityScore: number;
  confidenceScore: number;
  parkingRisk: string;
};

export function DashboardPanel({
  probabilityScore,
  confidenceScore,
  parkingRisk,
}: DashboardPanelProps) {
  const metrics = [
    { label: 'Parking Probability Score', value: `${probabilityScore.toFixed(0)}%` },
    { label: 'Prediction Confidence', value: `${confidenceScore.toFixed(0)}%` },
    { label: 'Parking Risk', value: parkingRisk },
  ];

  return (
    <Card className="h-full p-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <Badge variant="info">AI Recommendation</Badge>
          <h3 className="mt-4 text-xl font-semibold text-white">System Diagnostics</h3>
        </div>
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[rgb(var(--secondary)/0.14)] text-[rgb(var(--secondary))]">
          <Sparkles className="h-5 w-5" />
        </div>
      </div>

      <div className="mt-5 space-y-4">
        {metrics.map((metric) => (
          <div key={metric.label} className="rounded-[24px] border border-white/8 bg-white/[0.04] p-4">
            <p className="text-sm text-[rgb(var(--muted))]">{metric.label}</p>
            <p className="mt-2 text-2xl font-semibold text-white">{metric.value}</p>
          </div>
        ))}
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-3 xl:grid-cols-1">
        <div className="rounded-[24px] border border-white/8 bg-[rgb(var(--success)/0.08)] p-4 text-[rgb(var(--success))]">
          <ShieldCheck className="h-5 w-5" />
          <p className="mt-3 text-sm font-medium text-white">Recommendation Ready</p>
        </div>
        <div className="rounded-[24px] border border-white/8 bg-[rgb(var(--warning)/0.08)] p-4 text-[rgb(var(--warning))]">
          <TriangleAlert className="h-5 w-5" />
          <p className="mt-3 text-sm font-medium text-white">Traffic variance moderate</p>
        </div>
        <div className="rounded-[24px] border border-white/8 bg-[rgb(var(--primary)/0.08)] p-4 text-[rgb(var(--primary))]">
          <Zap className="h-5 w-5" />
          <p className="mt-3 text-sm font-medium text-white">Fast reroute available</p>
        </div>
      </div>
    </Card>
  );
}