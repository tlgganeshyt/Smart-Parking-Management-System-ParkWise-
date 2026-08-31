import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { User, Shield, Key, Sliders, IndianRupee, Footprints, AlertCircle, CheckCircle2 } from 'lucide-react';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { PrimaryButton } from '../components/ui/button';
import { useAuth } from '../context/auth-context';

export function ProfilePage() {
  const { user, updatePreferences } = useAuth();

  // Form states
  const [preferredParkingType, setPreferredParkingType] = useState<'garage' | 'surface' | 'street'>('garage');
  const [maxPrice, setMaxPrice] = useState('10.0');
  const [maxWalkingDistanceM, setMaxWalkingDistanceM] = useState('1000');
  const [requireEv, setRequireEv] = useState(false);
  const [preferCovered, setPreferCovered] = useState(false);
  const [requireAccessible, setRequireAccessible] = useState(false);

  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load preferences from context
  useEffect(() => {
    if (user?.preference) {
      const pref = user.preference;
      setPreferredParkingType(pref.preferred_parking_type);
      setMaxPrice(pref.max_price ? Math.round(pref.max_price * 83).toString() : '830');
      setMaxWalkingDistanceM(pref.max_walking_distance_m.toString());
      setRequireEv(pref.require_ev);
      setPreferCovered(pref.prefer_covered);
      setRequireAccessible(pref.require_accessible);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSuccess(false);
    setError(null);

    const payload = {
      preferred_parking_type: preferredParkingType,
      max_price: parseFloat(maxPrice) / 83.0,
      max_walking_distance_m: parseFloat(maxWalkingDistanceM),
      require_ev: requireEv,
      prefer_covered: preferCovered,
      require_accessible: requireAccessible,
    };

    try {
      await updatePreferences(payload);
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      console.error(err);
      setError('Failed to update operator preferences. Ensure database is running.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Operator Profile</h2>
            <p className="mt-3 max-w-3xl text-base leading-7 text-[rgb(var(--muted))]">
              Manage your operator account credentials and configure default AI recommendations parameters.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info">User Core Profile</Badge>
            <Badge variant="success">Online</Badge>
          </div>
        </div>

        {/* Profile Split Grid */}
        <div className="grid gap-6 xl:grid-cols-[380px_1fr] xl:items-start">
          {/* Identity Card */}
          <div className="space-y-6">
            <Card className="p-6 text-center">
              <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-slate-900 border border-white/5 text-[rgb(var(--secondary))]">
                <User className="h-10 w-10" />
              </div>
              <h3 className="mt-4 text-xl font-bold text-white">{user?.full_name || 'ParkSense Operator'}</h3>
              <p className="text-xs text-[rgb(var(--muted))] mt-1">{user?.email}</p>
              
              <div className="mt-4 flex items-center justify-center gap-2">
                <Badge variant={user?.is_admin ? 'info' : 'default'}>
                  {user?.is_admin ? 'Administrator' : 'Premium Analyst'}
                </Badge>
                <Badge variant="success">Active</Badge>
              </div>

              <div className="mt-6 border-t border-white/5 pt-4 text-left text-xs text-[rgb(var(--muted))] space-y-2">
                <div className="flex justify-between">
                  <span>Operator ID:</span>
                  <span className="text-white font-mono">{user?.id}</span>
                </div>
                <div className="flex justify-between">
                  <span>Authorized scopes:</span>
                  <span className="text-white">Write allocations, predictions, read maps</span>
                </div>
              </div>
            </Card>

            <Card className="p-5 space-y-3">
              <h4 className="font-semibold text-white flex items-center gap-2 text-sm">
                <Shield className="h-4 w-4 text-[rgb(var(--secondary))]" /> Security Details
              </h4>
              <p className="text-xs text-[rgb(var(--muted))] leading-relaxed">
                Your credentials are encrypted using bcrypt hashing logic on the FastAPI database repository. Token validity is 60 minutes.
              </p>
            </Card>
          </div>

          {/* Preferences Configuration Form */}
          <Card className="p-6">
            <h3 className="text-lg font-semibold text-white border-b border-white/5 pb-3 flex items-center gap-2">
              <Sliders className="h-5 w-5 text-indigo-400" /> Default Telemetry Preferences
            </h3>
            
            <form onSubmit={handleSubmit} className="mt-6 space-y-6">
              {success && (
                <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/8 px-4 py-3 text-sm text-emerald-400 flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4" /> Preferences updated successfully!
                </div>
              )}

              {error && (
                <div className="rounded-2xl border border-red-500/20 bg-red-500/8 px-4 py-3 text-sm text-red-400 flex items-center gap-2">
                  <AlertCircle className="h-4 w-4" /> {error}
                </div>
              )}

              <div className="grid gap-6 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Preferred Parking Structure</label>
                  <select
                    value={preferredParkingType}
                    onChange={e => setPreferredParkingType(e.target.value as any)}
                    className="block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                  >
                    <option value="garage">Garage</option>
                    <option value="surface">Surface Lot</option>
                    <option value="street">Street Parking</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Max Cost (₹/hr)</label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[rgb(var(--muted))]">
                      <IndianRupee className="h-4 w-4" />
                    </span>
                    <Input
                      required
                      className="pl-11"
                      type="number"
                      step="any"
                      value={maxPrice}
                      onChange={e => setMaxPrice(e.target.value)}
                    />
                  </div>
                </div>

                <div className="space-y-1.5 sm:col-span-2">
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Max Walking Distance (meters)</label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[rgb(var(--muted))]">
                      <Footprints className="h-4 w-4" />
                    </span>
                    <Input
                      required
                      className="pl-11"
                      type="number"
                      value={maxWalkingDistanceM}
                      onChange={e => setMaxWalkingDistanceM(e.target.value)}
                    />
                  </div>
                </div>
              </div>

              {/* Toggle constraints switches */}
              <div className="pt-4 border-t border-white/5 space-y-4">
                <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400">Search Restrictions</h4>
                
                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="requireEv"
                    checked={requireEv}
                    onChange={e => setRequireEv(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="requireEv" className="text-xs text-white">Require EV charging capabilities</label>
                </div>

                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="requireAccessible"
                    checked={requireAccessible}
                    onChange={e => setRequireAccessible(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="requireAccessible" className="text-xs text-white">Require ADA accessibility slots</label>
                </div>

                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="preferCovered"
                    checked={preferCovered}
                    onChange={e => setPreferCovered(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500"
                  />
                  <label htmlFor="preferCovered" className="text-xs text-white">Prefer covered structures</label>
                </div>
              </div>

              <div className="pt-4 border-t border-white/5 flex justify-end">
                <PrimaryButton disabled={saving} type="submit">
                  {saving ? 'Saving...' : 'Save Preferences'}
                </PrimaryButton>
              </div>
            </form>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}