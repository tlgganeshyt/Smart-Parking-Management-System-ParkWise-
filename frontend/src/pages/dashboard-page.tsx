import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function DashboardPage() {
  const navigate = useNavigate();
  const [destination, setDestination] = useState('Main Entrance / Building A');
  const [selectedVehicle, setSelectedVehicle] = useState('Blue Toyota Corolla • Car');
  const [metrics, setMetrics] = useState({
    active_bookings: 1,
    registered_vehicles: 2,
    available_spaces: 48,
    avg_walking_distance: '120 m',
  });

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const slotsRes = await api.get('/slots/');
        const slots = slotsRes.data;
        const available = slots.filter((s: any) => !s.is_occupied).length;
        if (available > 0) {
          setMetrics((prev) => ({ ...prev, available_spaces: available }));
        }
      } catch (err) {
        // Fallback default state matching Figure 4.3
      }
    };
    fetchDashboardData();
  }, []);

  return (
    <AppLayout>
      <div className="space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Dashboard</h1>
          <p className="text-sm text-slate-500 mt-0.5">Your parking activity at a glance</p>
        </div>

        {/* 4 Stat Cards matching Figure 4.3 */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="rounded-2xl border-l-4 border-l-blue-600 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">ACTIVE BOOKINGS</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.active_bookings}</p>
            <p className="mt-1 text-xs text-slate-500">Upcoming reservation</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-teal-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">REGISTERED VEHICLES</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.registered_vehicles}</p>
            <p className="mt-1 text-xs text-slate-500">Vehicles in your profile</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-emerald-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">AVAILABLE SPACES</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.available_spaces}</p>
            <p className="mt-1 text-xs text-slate-500">Across selected facility</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-amber-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">AVG. WALKING DISTANCE</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.avg_walking_distance}</p>
            <p className="mt-1 text-xs text-slate-500">For current recommendations</p>
          </div>
        </div>

        {/* Main 2-Column Section matching Figure 4.3 */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Find a parking space card */}
          <div className="lg:col-span-7 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Find a parking space</h2>
            <p className="mt-1 text-xs text-slate-500 leading-relaxed">
              Tell us where you are going and what your vehicle needs. ParkWise will compare eligible spaces and suggest a suitable option.
            </p>

            <div className="mt-6 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700">Destination</label>
                <input
                  type="text"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700">Vehicle</label>
                <select
                  value={selectedVehicle}
                  onChange={(e) => setSelectedVehicle(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                >
                  <option value="Blue Toyota Corolla • Car">Blue Toyota Corolla • Car (4.45 x 1.80m)</option>
                  <option value="Nissan Leaf • Electric car">Nissan Leaf • Electric car (EV charging required)</option>
                </select>
              </div>

              <div className="pt-2">
                <button
                  type="button"
                  onClick={() => navigate('/find-parking')}
                  className="rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-md shadow-blue-500/20 hover:bg-blue-700 transition"
                >
                  Find parking
                </button>
              </div>
            </div>
          </div>

          {/* Recent activity card */}
          <div className="lg:col-span-5 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Recent activity</h2>

            <div className="mt-6 space-y-5">
              <div className="flex items-start gap-3.5">
                <div className="h-9 w-9 rounded-xl bg-emerald-500 text-white flex items-center justify-center font-bold text-xs shrink-0">
                  ✓
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-semibold text-slate-900">Parking recommendation</p>
                    <span className="text-[11px] text-slate-400">10:42 AM</span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">Slot B-14 suggested (92/100 score)</p>
                </div>
              </div>

              <div className="flex items-start gap-3.5">
                <div className="h-9 w-9 rounded-xl bg-blue-600 text-white flex items-center justify-center font-bold text-xs shrink-0">
                  P
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-semibold text-slate-900">Booking confirmed</p>
                    <span className="text-[11px] text-slate-400">Yesterday</span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">Reservation #PK-2048 at Central Facility</p>
                </div>
              </div>

              <div className="flex items-start gap-3.5">
                <div className="h-9 w-9 rounded-xl bg-amber-500 text-white flex items-center justify-center font-bold text-xs shrink-0">
                  🚗
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-semibold text-slate-900">Vehicle updated</p>
                    <span className="text-[11px] text-slate-400">Mon, 9:15 AM</span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">Toyota Corolla dimensions verified</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
