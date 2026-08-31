import { Card } from '../ui/card';

type TelemetryChartProps = {
  title: string;
  subtitle: string;
  data?: number[];
};

const defaultBarHeights = ['54%', '76%', '48%', '82%', '64%', '90%', '72%'];

export function TelemetryChart({ title, subtitle, data }: TelemetryChartProps) {
  const heights = data ? data.map(v => `${Math.min(100, Math.max(10, v))}%`) : defaultBarHeights;

  return (
    <Card className="p-5">
      <div>
        <h3 className="text-lg font-semibold text-white">{title}</h3>
        <p className="mt-1 text-sm text-[rgb(var(--muted))]">{subtitle}</p>
      </div>

      <div className="mt-6 flex min-h-[210px] items-end gap-3 rounded-[24px] border border-white/8 bg-white/[0.03] p-4">
        {heights.map((height, index) => (
          <div className="flex-1" key={`${title}-${index}`}>
            <div className="flex h-44 items-end rounded-2xl bg-white/[0.02] px-2 pb-2">
              <div
                className="w-full rounded-2xl bg-gradient-to-t from-[rgb(var(--primary))] via-[rgb(var(--secondary))] to-[rgb(var(--accent))] shadow-[0_16px_32px_rgba(37,99,235,0.22)]"
                style={{ height }}
              />
            </div>
            <div className="mt-2 h-2 rounded-full bg-white/8" />
          </div>
        ))}
      </div>
    </Card>
  );
}
