import { CarFront, Fuel, Gauge, MapPinned, ShieldAlert } from 'lucide-react';

import { StatisticsCard } from './statistics-card';

type StatisticsGridProps = {
  lotsCount: number;
  averageOccupancy: number;
  recommendationAccuracy: number;
  predictionsCount: number;
  estimatedFuelSaved: number;
};

export function StatisticsGrid({
  lotsCount,
  averageOccupancy,
  recommendationAccuracy,
  predictionsCount,
  estimatedFuelSaved,
}: StatisticsGridProps) {
  const cards = [
    { label: "Today's Predictions", value: predictionsCount.toLocaleString(), change: '+18.2%', icon: Gauge, accent: 'primary' as const },
    { label: 'Parking Lots', value: lotsCount.toString(), change: '+7.1%', icon: CarFront, accent: 'secondary' as const },
    { label: 'Average Occupancy', value: `${averageOccupancy.toFixed(1)}%`, change: '-4.8%', icon: MapPinned, accent: 'accent' as const },
    { label: 'Recommendation Accuracy', value: `${recommendationAccuracy.toFixed(1)}%`, change: '+2.3%', icon: ShieldAlert, accent: 'success' as const },
    { label: 'Estimated Fuel Saved', value: `${estimatedFuelSaved.toFixed(0)}L`, change: '+11.6%', icon: Fuel, accent: 'secondary' as const },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
      {cards.map((card) => (
        <StatisticsCard
          accent={card.accent}
          change={card.change}
          icon={card.icon}
          key={card.label}
          label={card.label}
          value={card.value}
        />
      ))}
    </div>
  );
}