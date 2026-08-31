import { useMemo } from 'react';
import { GoogleMap, MarkerF } from '@react-google-maps/api';
import { MapPin, Activity, ListFilter, ShieldCheck, Compass } from 'lucide-react';

import { Card } from '../ui/card';
import { Badge } from '../ui/badge';
import { useGoogleMaps } from '../../context/google-maps-context';

interface ParkingLot {
  id: string;
  name: string;
  address: string;
  latitude: number;
  longitude: number;
  capacity: number;
  parking_type: string;
  price_per_hour: number;
  parking_zone_id: string;
  city?: string;
  state?: string;
}

interface ParkingAllocation {
  id: string;
  slot_id: string;
  license_plate?: string;
  allocated_at: string;
  status: string;
}

interface DashboardMapPreviewProps {
  lots: ParkingLot[];
  allocations: ParkingAllocation[];
}

export function DashboardMapPreview({ lots, allocations }: DashboardMapPreviewProps) {
  // Google Maps Loader
  const { isLoaded } = useGoogleMaps();

  const mapCenter = { lat: 22.5937, lng: 78.9629 }; // Centered on India

  const mapOptions = useMemo(() => ({
    styles: [
      { elementType: 'geometry', stylers: [{ color: '#1a1d24' }] },
      { elementType: 'labels.text.stroke', stylers: [{ color: '#1a1d24' }] },
      { elementType: 'labels.text.fill', stylers: [{ color: '#748290' }] },
      { featureType: 'administrative.locality', elementType: 'labels.text.fill', stylers: [{ color: '#d59563' }] },
      { featureType: 'poi', elementType: 'labels.text.fill', stylers: [{ color: '#d59563' }] },
      { featureType: 'poi.park', elementType: 'geometry', stylers: [{ color: '#1b3a24' }] },
      { featureType: 'poi.park', elementType: 'labels.text.fill', stylers: [{ color: '#5b9e69' }] },
      { featureType: 'road', elementType: 'geometry', stylers: [{ color: '#2b303c' }] },
      { featureType: 'road', elementType: 'geometry.stroke', stylers: [{ color: '#21252f' }] },
      { featureType: 'road', elementType: 'labels.text.fill', stylers: [{ color: '#9ca3af' }] },
      { featureType: 'transit', elementType: 'geometry', stylers: [{ color: '#2f3948' }] },
      { featureType: 'water', elementType: 'geometry', stylers: [{ color: '#0f172a' }] }
    ],
    disableDefaultUI: true,
    zoomControl: false,
    mapTypeControl: false,
    streetViewControl: false,
    fullscreenControl: false
  }), []);

  // Compute distribution of lots by city/state
  const locationStats = useMemo(() => {
    const statesMap: Record<string, number> = {};
    const citiesMap: Record<string, number> = {};
    
    lots.forEach(lot => {
      if (lot.state) statesMap[lot.state] = (statesMap[lot.state] || 0) + 1;
      if (lot.city) citiesMap[lot.city] = (citiesMap[lot.city] || 0) + 1;
    });

    const topStates = Object.entries(statesMap)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 3);
      
    const topCities = Object.entries(citiesMap)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 3);

    return { topStates, topCities, totalStates: Object.keys(statesMap).length, totalCities: Object.keys(citiesMap).length };
  }, [lots]);

  return (
    <Card className="overflow-hidden p-5 border-[rgb(var(--border))]">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div>
          <p className="text-sm text-[rgb(var(--muted))]">Geographical Telemetry Map</p>
          <h3 className="mt-1 text-xl font-semibold text-white">Live National Parking Map</h3>
        </div>
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/5 text-[rgb(var(--secondary))]">
          <MapPin className="h-5 w-5" />
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
        {/* Left Map Panel */}
        <div className="relative min-h-[300px] w-full rounded-2xl overflow-hidden border border-white/5 bg-slate-900">
          {!isLoaded ? (
            <div className="flex h-full min-h-[300px] items-center justify-center text-[rgb(var(--muted))]">
              <Compass className="h-8 w-8 animate-spin" />
              <span className="ml-3 text-sm">Loading Live Map Telemetry...</span>
            </div>
          ) : (
            <GoogleMap
              center={mapCenter}
              zoom={4}
              mapContainerClassName="h-full w-full min-h-[300px]"
              options={mapOptions}
            >
              {lots.map(lot => (
                <MarkerF
                  key={lot.id}
                  position={{ lat: lot.latitude, lng: lot.longitude }}
                  title={lot.name}
                  icon={{
                    path: 'M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z',
                    fillColor: '#f59e0b',
                    fillOpacity: 0.9,
                    strokeWeight: 0.5,
                    strokeColor: '#ffffff',
                    scale: 0.8,
                    anchor: { x: 12, y: 22 } as any
                  }}
                />
              ))}
            </GoogleMap>
          )}
          <div className="absolute bottom-3 left-3 z-10">
            <Badge variant="success">Active Map Preview</Badge>
          </div>
        </div>

        {/* Right Info Panel */}
        <div className="flex flex-col justify-between gap-4">
          {/* Recent Activity Card */}
          <div className="rounded-2xl border border-white/8 bg-white/[0.02] p-4 flex-1">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))] flex items-center gap-1.5 mb-3">
              <Activity className="h-3.5 w-3.5 text-emerald-400" /> Recent Parking Activity
            </h4>
            <div className="space-y-2">
              {allocations.length > 0 ? (
                allocations.slice(0, 3).map((alloc) => (
                  <div key={alloc.id} className="flex justify-between items-center text-xs border-b border-white/5 pb-2 last:border-0 last:pb-0">
                    <div>
                      <span className="font-semibold text-white">{alloc.license_plate || "N/A"}</span>
                      <p className="text-[10px] text-[rgb(var(--muted))]">Slot: {alloc.slot_id.split('_SL_')[1] || alloc.slot_id}</p>
                    </div>
                    <Badge variant="success">Allocated</Badge>
                  </div>
                ))
              ) : (
                <p className="text-xs text-[rgb(var(--muted))] py-2">No active bookings registered yet.</p>
              )}
            </div>
          </div>

          {/* City Distribution Card */}
          <div className="rounded-2xl border border-white/8 bg-white/[0.02] p-4 flex-1">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))] flex items-center gap-1.5 mb-3">
              <ListFilter className="h-3.5 w-3.5 text-sky-400" /> City & State Distribution
            </h4>
            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between">
                <span className="text-[rgb(var(--muted))]">Active States / UTs Covered:</span>
                <strong className="text-white">{locationStats.totalStates}</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-[rgb(var(--muted))]">Top Cities represented:</span>
                <strong className="text-white">
                  {locationStats.topCities.map(([city]) => city).join(', ') || 'N/A'}
                </strong>
              </div>
              <div className="flex justify-between">
                <span className="text-[rgb(var(--muted))]">Top States represented:</span>
                <strong className="text-white">
                  {locationStats.topStates.map(([state]) => state).join(', ') || 'N/A'}
                </strong>
              </div>
            </div>
          </div>

          {/* Model Status Note */}
          <div className="rounded-2xl border border-white/8 bg-indigo-950/20 p-4 text-xs">
            <h5 className="font-semibold text-white flex items-center gap-1.5 mb-1 text-indigo-400">
              <ShieldCheck className="h-4 w-4" /> Recommendation System Status
            </h5>
            <p className="text-[rgb(var(--muted))] leading-relaxed">
              Geographical distribution ensures AI recommendation weights are balanced across regional parameters like local traffic congestion and weather profiles.
            </p>
          </div>
        </div>
      </div>
    </Card>
  );
}
