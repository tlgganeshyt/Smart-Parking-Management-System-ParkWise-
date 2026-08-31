import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Compass, Sparkles, Navigation, IndianRupee, Footprints, AlertTriangle, BadgeCheck, MapPin, Award } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { PrimaryButton, SecondaryButton } from '../components/ui/button';
import { useAuth } from '../context/auth-context';
import api from '../services/api';
import { RecommendationResponse, RecommendationResponseItem } from '../types/api';

export function SmartRecommendationPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  // Coordinates default to Kolkata, India area
  const [originLat, setOriginLat] = useState('22.5726');
  const [originLon, setOriginLon] = useState('88.3639');
  const [destLat, setDestLat] = useState('22.5694');
  const [destLon, setDestLon] = useState('88.3622');
  const [travelMode, setTravelMode] = useState<'driving' | 'walking' | 'cycling'>('driving');

  // Preferences (preloaded from user profile preferences if available)
  const [requireEv, setRequireEv] = useState(false);
  const [requireAccessible, setRequireAccessible] = useState(false);
  const [preferCovered, setPreferCovered] = useState(false);
  const [maxPrice, setMaxPrice] = useState('');
  const [maxDistance, setMaxDistance] = useState('');

  const [recommendations, setRecommendations] = useState<RecommendationResponseItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Sync user preferences if loaded
  useEffect(() => {
    if (user?.preference) {
      const pref = user.preference;
      setRequireEv(pref.require_ev);
      setRequireAccessible(pref.require_accessible);
      setPreferCovered(pref.prefer_covered);
      if (pref.max_price !== undefined && pref.max_price !== null) setMaxPrice(Math.round(pref.max_price * 83).toString());
      if (pref.max_walking_distance_m !== undefined) setMaxDistance(pref.max_walking_distance_m.toString());
    }
  }, [user]);

  const handleGetRecommendations = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setRecommendations([]);

    const payload = {
      origin_lat: parseFloat(originLat),
      origin_lon: parseFloat(originLon),
      dest_lat: parseFloat(destLat),
      dest_lon: parseFloat(destLon),
      travel_mode: travelMode,
      preferences: {
        require_ev: requireEv,
        require_accessible: requireAccessible,
        prefer_covered: preferCovered,
        max_price: maxPrice ? parseFloat(maxPrice) / 83.0 : null,
        max_walking_distance_m: maxDistance ? parseFloat(maxDistance) : null,
        weights: {
          availability: 0.25,
          eta: 0.15,
          walking_distance: 0.2,
          cost: 0.2,
          weather: 0.05,
          security: 0.05,
          user_preference: 0.1,
        },
      },
    };

    try {
      const res = await api.post<RecommendationResponse>('/parking/recommendations', payload);
      setRecommendations(res.data.recommendations || []);
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || 'Failed to fetch recommendations. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickBook = (lotId: string) => {
    navigate('/live-parking', { state: { selectLotId: lotId } });
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Smart AI Recommendations</h2>
            <p className="mt-3 max-w-3xl text-base leading-7 text-[rgb(var(--muted))]">
              Rank the best parking spaces by analyzing live location telemetry, ML occupancy forecasting, real-time traffic speeds, and saved preferences.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info">AI recommendation engine</Badge>
            <Badge variant="success">Active</Badge>
          </div>
        </div>

        {/* Input & Output Split Grid */}
        <div className="grid gap-6 xl:grid-cols-[380px_1fr] xl:items-start">
          {/* Query Form Panel */}
          <Card className="p-5">
            <h3 className="text-lg font-semibold text-white border-b border-white/5 pb-3">Destination Context</h3>
            <form onSubmit={handleGetRecommendations} className="mt-4 space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Origin Lat</label>
                  <Input required type="number" step="any" value={originLat} onChange={e => setOriginLat(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Origin Lon</label>
                  <Input required type="number" step="any" value={originLon} onChange={e => setOriginLon(e.target.value)} />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Dest Lat</label>
                  <Input required type="number" step="any" value={destLat} onChange={e => setDestLat(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Dest Lon</label>
                  <Input required type="number" step="any" value={destLon} onChange={e => setDestLon(e.target.value)} />
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Travel Mode</label>
                <select
                  value={travelMode}
                  onChange={e => setTravelMode(e.target.value as any)}
                  className="block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                >
                  <option value="driving">Driving</option>
                  <option value="walking">Walking</option>
                  <option value="cycling">Cycling</option>
                </select>
              </div>

              {/* Preferences Overrides */}
              <div className="pt-2 border-t border-white/5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400">Ranking Preferences</h4>
                
                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="requireEv"
                    checked={requireEv}
                    onChange={e => setRequireEv(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="requireEv" className="text-xs text-white">Require EV charging</label>
                </div>

                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="requireAccessible"
                    checked={requireAccessible}
                    onChange={e => setRequireAccessible(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="requireAccessible" className="text-xs text-white">Require ADA accessibility</label>
                </div>

                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="preferCovered"
                    checked={preferCovered}
                    onChange={e => setPreferCovered(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="preferCovered" className="text-xs text-white">Prefer covered garage</label>
                </div>

                <div className="grid grid-cols-2 gap-3 pt-1">
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]" htmlFor="maxPrice">Max Cost (₹/hr)</label>
                    <Input id="maxPrice" placeholder="e.g. 400" type="number" step="any" value={maxPrice} onChange={e => setMaxPrice(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]" htmlFor="maxDistance">Max Distance (m)</label>
                    <Input id="maxDistance" placeholder="e.g. 500" type="number" step="any" value={maxDistance} onChange={e => setMaxDistance(e.target.value)} />
                  </div>
                </div>
              </div>

              <div className="pt-2">
                <PrimaryButton className="w-full justify-center" disabled={loading} type="submit">
                  {loading ? (
                    <>
                      <Compass className="h-4 w-4 animate-spin" /> Querying Engine...
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-4.5 w-4.5" /> Rank Facilities
                    </>
                  )}
                </PrimaryButton>
              </div>
            </form>
          </Card>

          {/* Recommendations list */}
          <div className="space-y-4">
            {error && (
              <div className="rounded-3xl border border-red-500/20 bg-red-500/8 p-5 text-red-400">
                <div className="flex items-center gap-3 font-semibold mb-1">
                  <AlertTriangle className="h-5 w-5" /> Analytics Connection Failure
                </div>
                <p className="text-sm">{error}</p>
              </div>
            )}

            {!loading && recommendations.length === 0 && !error && (
              <Card className="flex flex-col items-center justify-center p-12 text-center border-dashed border-white/10">
                <Award className="h-10 w-10 text-[rgb(var(--muted))] mb-4" />
                <h4 className="font-semibold text-white">No active recommendations</h4>
                <p className="mt-2 text-xs text-[rgb(var(--muted))] max-w-[280px]">
                  Fill in your destination origin, coordinates, and criteria details then execute ranking query to view predictions model recommendation logs.
                </p>
              </Card>
            )}

            <AnimatePresence>
              {recommendations.map((item, index) => {
                const rank = index + 1;
                return (
                  <motion.div
                    key={item.lot_id}
                    animate={{ opacity: 1, y: 0 }}
                    initial={{ opacity: 0, y: 15 }}
                    transition={{ duration: 0.3, delay: index * 0.05 }}
                  >
                    <Card className="p-5 border border-indigo-500/10 hover:border-indigo-500/30 transition-all duration-300">
                      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                        {/* Name and Rating */}
                        <div className="space-y-2">
                          <div className="flex items-center gap-2">
                            <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-indigo-600 text-xs font-bold text-white">
                              #{rank}
                            </span>
                            <h4 className="text-lg font-semibold text-white">{item.name}</h4>
                          </div>

                          <p className="text-xs text-[rgb(var(--muted))] leading-relaxed max-w-2xl bg-slate-900 border border-white/5 p-3 rounded-xl italic">
                            &ldquo;{item.explanation}&rdquo;
                          </p>

                          {/* Detail badges */}
                          <div className="flex flex-wrap items-center gap-4 text-xs pt-1">
                            <span className="flex items-center gap-1.5 text-white">
                              <IndianRupee className="h-3.5 w-3.5 text-emerald-400" />
                              <strong>₹{(item.price_per_hour * 83).toFixed(2)}/hr</strong>
                            </span>
                            <span className="flex items-center gap-1.5 text-white">
                              <Footprints className="h-3.5 w-3.5 text-sky-400" />
                              {item.distance_to_dest_m.toFixed(0)}m walking distance
                            </span>
                            <span className="flex items-center gap-1.5 text-white">
                              <Navigation className="h-3.5 w-3.5 text-amber-500" />
                              ETA: {Math.round(item.eta_seconds / 60)} mins driving
                            </span>
                          </div>
                        </div>

                        {/* Recommendation Score Gauge */}
                        <div className="flex flex-col items-center justify-center text-center p-3 rounded-2xl bg-indigo-950/20 border border-indigo-900/30 min-w-[150px]">
                          <span className="text-[10px] uppercase font-bold text-indigo-400 tracking-wider">Score</span>
                          <span className="text-3xl font-extrabold text-white mt-1">
                            {Math.round(item.recommendation_score)}
                            <span className="text-xs text-[rgb(var(--muted))]/60">/100</span>
                          </span>

                          <div className="grid grid-cols-2 gap-2 text-[10px] text-white mt-3 w-full border-t border-indigo-900/20 pt-2">
                            <div>
                              <span className="text-[rgb(var(--muted))]">PPS</span>
                              <div className="font-semibold text-emerald-400">{Math.round(item.pps)}%</div>
                            </div>
                            <div>
                              <span className="text-[rgb(var(--muted))]">PRS</span>
                              <div className="font-semibold text-amber-500">{Math.round(item.prs)}%</div>
                            </div>
                          </div>

                          <SecondaryButton
                            onClick={() => handleQuickBook(item.lot_id)}
                            className="mt-3.5 py-1 px-3 w-full text-xs rounded-lg text-[10px]"
                          >
                            Book Spot
                          </SecondaryButton>
                        </div>
                      </div>
                    </Card>
                  </motion.div>
                );
              })}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}