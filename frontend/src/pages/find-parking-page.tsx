import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function FindParkingPage() {
  const navigate = useNavigate();

  // State matching Figure 4.5
  const [destination, setDestination] = useState('Building A - Main Entrance');
  const [selectedVehicle, setSelectedVehicle] = useState('Nissan Leaf – Electric car');
  const [evRequired, setEvRequired] = useState(true);
  const [accessibleRequired, setAccessibleRequired] = useState(false);
  const [lowCongestion, setLowCongestion] = useState(true);
  const [shortestDistance, setShortestDistance] = useState(true);

  // Preference weights
  const [compatibilityWeight, setCompatibilityWeight] = useState(30);
  const [proximityWeight, setProximityWeight] = useState(30);
  const [congestionWeight, setCongestionWeight] = useState(20);
  const [accessibilityWeight, setAccessibilityWeight] = useState(20);

  // Results state
  const [searching, setSearching] = useState(false);
  const [recommendations, setRecommendations] = useState<any[]>([
    {
      slot_code: 'B-14',
      match_rank: 1,
      recommendation_badge: 'Best match',
      suitability_score: 92,
      features: 'EV charging • Vehicle compatible • Reachable',
      slot_type: 'EV enabled',
      dimensions: '5.0 × 2.5 m',
      distance: '35 m',
      status: 'Available',
    },
    {
      slot_code: 'B-12',
      match_rank: 2,
      recommendation_badge: 'Alternative 1',
      suitability_score: 86,
      features: 'Vehicle compatible • Short walking distance',
      slot_type: 'Standard',
      dimensions: '4.8 × 2.4 m',
      distance: '40 m',
      status: 'Available',
    },
    {
      slot_code: 'C-03',
      match_rank: 3,
      recommendation_badge: 'Alternative 2',
      suitability_score: 81,
      features: 'Low congestion • Suitable dimensions',
      slot_type: 'Compact',
      dimensions: '4.2 × 2.2 m',
      distance: '75 m',
      status: 'Available',
    },
  ]);

  // Slots table state matching Figure 4.6
  const [availableSlots, setAvailableSlots] = useState<any[]>([
    { slot_code: 'B-12', slot_type: 'Standard', dimensions: '4.8 × 2.4 m', features: '—', status: 'Available' },
    { slot_code: 'B-14', slot_type: 'EV enabled', dimensions: '5.0 × 2.5 m', features: 'EV charging', status: 'Available' },
    { slot_code: 'B-18', slot_type: 'Accessible', dimensions: '5.0 × 3.0 m', features: 'Accessible', status: 'Available' },
    { slot_code: 'C-03', slot_type: 'Compact', dimensions: '4.2 × 2.2 m', features: 'Low congestion', status: 'Available' },
    { slot_code: 'C-07', slot_type: 'Standard', dimensions: '4.8 × 2.4 m', features: '—', status: 'Occupied' },
  ]);

  useEffect(() => {
    const fetchSlots = async () => {
      try {
        const res = await api.get('/slots/');
        if (res.data && res.data.length > 0) {
          setAvailableSlots(res.data);
        }
      } catch {
        // Fallback default
      }
    };
    fetchSlots();
  }, []);

  const handleSearch = async () => {
    setSearching(true);
    try {
      const payload = {
        preferences: {
          compatibility: compatibilityWeight,
          proximity: proximityWeight,
          congestion: congestionWeight,
          accessibility: accessibilityWeight,
          ev_charging_required: evRequired,
          accessible_parking: accessibleRequired,
        },
        vehicle_details: {
          vehicle_type: selectedVehicle.includes('Electric') ? 'Car' : 'Car',
          vehicle_length: selectedVehicle.includes('Electric') ? 4.49 : 4.45,
          vehicle_width: selectedVehicle.includes('Electric') ? 1.79 : 1.80,
          is_electric: evRequired,
        },
      };
      const res = await api.post('/recommendations/', payload);
      if (res.data?.top_recommendations && res.data.top_recommendations.length > 0) {
        setRecommendations(res.data.top_recommendations);
      }
    } catch {
      // Keep state
    } finally {
      setSearching(false);
    }
  };

  const handleBookSlot = (slotCode: string) => {
    navigate(`/bookings?slot=${slotCode}`);
  };

  const handleVerifyBFS = (slotCode: string) => {
    navigate(`/reachability?slot=${slotCode}`);
  };

  const handleNavigateRoute = (slotCode: string) => {
    navigate(`/navigation?slot=${slotCode}`);
  };

  return (
    <AppLayout>
      <div className="space-y-10">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Find Parking</h1>
          <p className="text-sm text-slate-500 mt-0.5">Set your requirements before requesting recommendations</p>
        </div>

        {/* Section 1: Parking Request Card matching Figure 4.5 */}
        <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
          <h2 className="text-lg font-bold text-slate-900">Parking request</h2>

          <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-semibold text-slate-700">Destination / facility</label>
              <input
                type="text"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700">Selected vehicle</label>
              <select
                value={selectedVehicle}
                onChange={(e) => {
                  setSelectedVehicle(e.target.value);
                  setEvRequired(e.target.value.includes('Electric'));
                }}
                className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
              >
                <option value="Nissan Leaf – Electric car">Nissan Leaf – Electric car (EV)</option>
                <option value="Blue Toyota Corolla – Car">Blue Toyota Corolla – Car (Petrol)</option>
              </select>
            </div>
          </div>

          <div className="mt-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Checkboxes matching Figure 4.5 */}
            <div className="lg:col-span-7 space-y-3">
              <p className="text-xs font-bold text-slate-800 uppercase tracking-wider mb-2">
                What matters for this parking session?
              </p>

              <label
                className={`flex items-center gap-3.5 rounded-xl border p-4 cursor-pointer transition ${
                  evRequired ? 'border-emerald-200 bg-emerald-50/60' : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                <input
                  type="checkbox"
                  checked={evRequired}
                  onChange={(e) => setEvRequired(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                <div>
                  <p className="text-sm font-semibold text-slate-900">EV charging required</p>
                  <p className="text-xs text-slate-500">Needed for this vehicle</p>
                </div>
              </label>

              <label
                className={`flex items-center gap-3.5 rounded-xl border p-4 cursor-pointer transition ${
                  accessibleRequired ? 'border-blue-200 bg-blue-50/60' : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                <input
                  type="checkbox"
                  checked={accessibleRequired}
                  onChange={(e) => setAccessibleRequired(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                />
                <div>
                  <p className="text-sm font-semibold text-slate-900">Accessible parking</p>
                  <p className="text-xs text-slate-500">Prefer an accessible space</p>
                </div>
              </label>

              <label
                className={`flex items-center gap-3.5 rounded-xl border p-4 cursor-pointer transition ${
                  lowCongestion ? 'border-emerald-200 bg-emerald-50/60' : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                <input
                  type="checkbox"
                  checked={lowCongestion}
                  onChange={(e) => setLowCongestion(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                <div>
                  <p className="text-sm font-semibold text-slate-900">Low congestion</p>
                  <p className="text-xs text-slate-500">Avoid busy parking aisles</p>
                </div>
              </label>

              <label
                className={`flex items-center gap-3.5 rounded-xl border p-4 cursor-pointer transition ${
                  shortestDistance ? 'border-emerald-200 bg-emerald-50/60' : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                <input
                  type="checkbox"
                  checked={shortestDistance}
                  onChange={(e) => setShortestDistance(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                <div>
                  <p className="text-sm font-semibold text-slate-900">Shortest walking distance</p>
                  <p className="text-xs text-slate-500">Prefer spaces near destination</p>
                </div>
              </label>
            </div>

            {/* Recommendation preferences sliders matching Figure 4.5 */}
            <div className="lg:col-span-5 rounded-2xl border border-slate-100 bg-slate-50/80 p-6">
              <h3 className="text-sm font-bold text-slate-900">Recommendation preferences</h3>
              <p className="text-[11px] text-slate-500 mt-1 mb-4">
                Preferences guide ranking; eligibility checks remain mandatory.
              </p>

              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Vehicle-slot compatibility</span>
                    <span>{compatibilityWeight}%</span>
                  </div>
                  <input
                    type="range"
                    min="10"
                    max="50"
                    value={compatibilityWeight}
                    onChange={(e) => setCompatibilityWeight(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-blue-100 rounded-lg appearance-none cursor-pointer accent-blue-600"
                  />
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Destination proximity</span>
                    <span>{proximityWeight}%</span>
                  </div>
                  <input
                    type="range"
                    min="10"
                    max="50"
                    value={proximityWeight}
                    onChange={(e) => setProximityWeight(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-teal-100 rounded-lg appearance-none cursor-pointer accent-teal-600"
                  />
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Low congestion</span>
                    <span>{congestionWeight}%</span>
                  </div>
                  <input
                    type="range"
                    min="10"
                    max="50"
                    value={congestionWeight}
                    onChange={(e) => setCongestionWeight(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-emerald-100 rounded-lg appearance-none cursor-pointer accent-emerald-600"
                  />
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Accessibility priority</span>
                    <span>{accessibilityWeight}%</span>
                  </div>
                  <input
                    type="range"
                    min="10"
                    max="50"
                    value={accessibilityWeight}
                    onChange={(e) => setAccessibilityWeight(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-purple-100 rounded-lg appearance-none cursor-pointer accent-purple-600"
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="mt-8">
            <button
              type="button"
              onClick={handleSearch}
              disabled={searching}
              className="rounded-xl bg-blue-600 px-8 py-3 text-sm font-semibold text-white shadow-md shadow-blue-500/20 hover:bg-blue-700 transition"
            >
              {searching ? 'Evaluating candidate slots...' : 'Search available spaces'}
            </button>
          </div>
        </div>

        {/* Section 2: AI Parking Recommendations matching Figure 4.7 */}
        <div>
          <div className="mb-4">
            <h2 className="text-xl font-bold tracking-tight text-slate-900">AI Parking Recommendations</h2>
            <p className="text-xs text-slate-500">
              Ranked spaces based on your vehicle and parking preferences • Illustrative ranking from Knowledge-Based Decision Engine
            </p>
          </div>

          <div className="space-y-4">
            {recommendations.map((rec) => (
              <div
                key={rec.slot_code}
                className="flex flex-col sm:flex-row items-start sm:items-center justify-between rounded-2xl bg-white p-6 shadow-sm border border-slate-100 gap-4"
              >
                <div className="flex items-center gap-4">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 font-bold text-lg">
                    P
                  </div>
                  <div>
                    <div className="flex items-center gap-3">
                      <h3 className="text-base font-bold text-slate-900">Slot {rec.slot_code}</h3>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                          rec.recommendation_badge === 'Best match'
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {rec.recommendation_badge}
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mt-1">{rec.features}</p>
                  </div>
                </div>

                <div className="flex items-center gap-6 w-full sm:w-auto justify-between sm:justify-end">
                  <div className="text-right">
                    <p className="text-2xl font-black text-slate-900">
                      {rec.suitability_score || 90} <span className="text-xs font-medium text-slate-400">/ 100</span>
                    </p>
                    <p className="text-[11px] font-semibold text-slate-500">Suitability</p>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleVerifyBFS(rec.slot_code)}
                      className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 transition"
                      title="Verify reachability with BFS"
                    >
                      BFS Check
                    </button>
                    <button
                      type="button"
                      onClick={() => handleNavigateRoute(rec.slot_code)}
                      className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700 hover:bg-blue-100 transition"
                      title="Calculate route with A*"
                    >
                      A* Route
                    </button>
                    <button
                      type="button"
                      onClick={() => handleBookSlot(rec.slot_code)}
                      className="rounded-lg bg-blue-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-blue-700 transition shadow-sm"
                    >
                      Book
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Section 3: Available Parking Slots Table matching Figure 4.6 */}
        <div>
          <div className="mb-4">
            <h2 className="text-xl font-bold tracking-tight text-slate-900">Available Parking Slots</h2>
            <p className="text-xs text-slate-500">Eligible spaces at Central Parking Facility</p>
          </div>

          {/* 4 metric summary cards matching Figure 4.6 */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
            <div className="rounded-2xl border-l-4 border-l-emerald-500 bg-white p-5 shadow-sm border border-slate-100">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">TOTAL AVAILABLE</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">48</p>
              <p className="text-[11px] text-slate-400 mt-0.5">Current facility status</p>
            </div>

            <div className="rounded-2xl border-l-4 border-l-cyan-500 bg-white p-5 shadow-sm border border-slate-100">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">EV CHARGING</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">12</p>
              <p className="text-[11px] text-slate-400 mt-0.5">Charging-enabled spaces</p>
            </div>

            <div className="rounded-2xl border-l-4 border-l-blue-500 bg-white p-5 shadow-sm border border-slate-100">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">ACCESSIBLE</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">6</p>
              <p className="text-[11px] text-slate-400 mt-0.5">Accessible spaces</p>
            </div>

            <div className="rounded-2xl border-l-4 border-l-amber-500 bg-white p-5 shadow-sm border border-slate-100">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">LOW CONGESTION</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">31</p>
              <p className="text-[11px] text-slate-400 mt-0.5">Based on latest path status</p>
            </div>
          </div>

          {/* Slots Table matching Figure 4.6 */}
          <div className="overflow-hidden rounded-2xl bg-white shadow-sm border border-slate-100">
            <div className="p-6 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900">Parking space list</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-700">
                <thead className="bg-slate-50 text-xs font-bold text-slate-500 uppercase tracking-wider">
                  <tr>
                    <th className="px-6 py-3.5">Slot</th>
                    <th className="px-6 py-3.5">Type</th>
                    <th className="px-6 py-3.5">Dimensions</th>
                    <th className="px-6 py-3.5">Features</th>
                    <th className="px-6 py-3.5">Status</th>
                    <th className="px-6 py-3.5">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {availableSlots.map((slot) => (
                    <tr key={slot.slot_code} className="hover:bg-slate-50/50 transition">
                      <td className="px-6 py-4 font-bold text-slate-900">{slot.slot_code}</td>
                      <td className="px-6 py-4 text-slate-600">{slot.slot_type}</td>
                      <td className="px-6 py-4 text-slate-500">{slot.dimensions || `${slot.slot_length} × ${slot.slot_width} m`}</td>
                      <td className="px-6 py-4 text-slate-500">{slot.features || (slot.is_electric_charging ? 'EV charging' : '—')}</td>
                      <td className="px-6 py-4">
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                            slot.status === 'Available' || slot.status === 'available'
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-slate-100 text-slate-500'
                          }`}
                        >
                          {slot.status === 'Available' || slot.status === 'available' ? 'Available' : 'Occupied'}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        {slot.status === 'Available' || slot.status === 'available' ? (
                          <button
                            type="button"
                            onClick={() => handleBookSlot(slot.slot_code)}
                            className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-blue-50 hover:text-blue-600 hover:border-blue-200 transition"
                          >
                            View
                          </button>
                        ) : (
                          <span className="text-xs text-slate-400">Unavailable</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
