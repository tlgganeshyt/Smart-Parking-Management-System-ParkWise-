import { useState, useEffect } from 'react';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function VehiclesPage() {
  const [vehicles, setVehicles] = useState([
    {
      id: 1,
      vehicle_nickname: 'Toyota Corolla',
      vehicle_type: 'Car',
      registration_number: 'ABC-1234',
      vehicle_length: 4.45,
      vehicle_width: 1.80,
      vehicle_height: 1.60,
      fuel_type: 'Petrol',
      is_electric: false,
    },
    {
      id: 2,
      vehicle_nickname: 'Nissan Leaf',
      vehicle_type: 'Car',
      registration_number: 'EV-5678',
      vehicle_length: 4.49,
      vehicle_width: 1.79,
      vehicle_height: 1.54,
      fuel_type: 'Electric',
      is_electric: true,
    },
  ]);

  const [formData, setFormData] = useState({
    vehicle_nickname: 'Daily Car',
    vehicle_type: 'Car',
    registration_number: 'ABC-1234',
    vehicle_length: '4.45',
    vehicle_width: '1.80',
    vehicle_height: '1.60',
    fuel_type: 'Petrol',
    is_electric: false,
  });

  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    const fetchVehicles = async () => {
      try {
        const res = await api.get('/vehicles/');
        if (res.data && res.data.length > 0) {
          setVehicles(res.data);
        }
      } catch {
        // Fallback to initial seed
      }
    };
    fetchVehicles();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        ...formData,
        vehicle_length: parseFloat(formData.vehicle_length),
        vehicle_width: parseFloat(formData.vehicle_width),
        vehicle_height: parseFloat(formData.vehicle_height),
      };
      const res = await api.post('/vehicles/', payload);
      setVehicles((prev) => [...prev, res.data.vehicle]);
      setMessage('Vehicle saved successfully for smart matching!');
      setTimeout(() => setMessage(null), 3000);
    } catch {
      // Local fallback
      const newV = {
        id: Date.now(),
        ...formData,
        vehicle_length: parseFloat(formData.vehicle_length),
        vehicle_width: parseFloat(formData.vehicle_width),
        vehicle_height: parseFloat(formData.vehicle_height),
      };
      setVehicles((prev) => [...prev, newV]);
      setMessage('Vehicle saved locally!');
      setTimeout(() => setMessage(null), 3000);
    } finally {
      setSaving(false);
    }
  };

  const handleRemove = async (id: number) => {
    try {
      await api.delete(`/vehicles/${id}`);
    } catch {
      // ignore
    }
    setVehicles((prev) => prev.filter((v) => v.id !== id));
  };

  return (
    <AppLayout>
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">My Vehicles</h1>
          <p className="text-sm text-slate-500 mt-0.5">Register vehicle details for accurate slot matching</p>
        </div>

        {message && (
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 text-xs font-semibold text-emerald-800">
            ✓ {message}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Add a vehicle form matching Figure 4.4 */}
          <div className="lg:col-span-7 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Add a vehicle</h2>

            <form onSubmit={handleSave} className="mt-6 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700">Vehicle nickname</label>
                <input
                  type="text"
                  required
                  value={formData.vehicle_nickname}
                  onChange={(e) => setFormData({ ...formData, vehicle_nickname: e.target.value })}
                  className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Vehicle type</label>
                  <select
                    value={formData.vehicle_type}
                    onChange={(e) => setFormData({ ...formData, vehicle_type: e.target.value })}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  >
                    <option value="Car">Car</option>
                    <option value="SUV">SUV</option>
                    <option value="Bike">Bike</option>
                    <option value="Truck">Truck</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700">Registration number</label>
                  <input
                    type="text"
                    required
                    value={formData.registration_number}
                    onChange={(e) => setFormData({ ...formData, registration_number: e.target.value })}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Vehicle length (m)</label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={formData.vehicle_length}
                    onChange={(e) => setFormData({ ...formData, vehicle_length: e.target.value })}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700">Vehicle width (m)</label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={formData.vehicle_width}
                    onChange={(e) => setFormData({ ...formData, vehicle_width: e.target.value })}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700">Vehicle height (m)</label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={formData.vehicle_height}
                    onChange={(e) => setFormData({ ...formData, vehicle_height: e.target.value })}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700">Fuel / power type</label>
                  <select
                    value={formData.fuel_type}
                    onChange={(e) => {
                      const ft = e.target.value;
                      setFormData({ ...formData, fuel_type: ft, is_electric: ft === 'Electric' });
                    }}
                    className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  >
                    <option value="Petrol">Petrol</option>
                    <option value="Diesel">Diesel</option>
                    <option value="Electric">Electric</option>
                    <option value="Hybrid">Hybrid</option>
                  </select>
                </div>
              </div>

              {/* Green EV checkbox box matching Figure 4.4 */}
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-4">
                <label className="flex items-center gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={formData.is_electric}
                    onChange={(e) => setFormData({ ...formData, is_electric: e.target.checked })}
                    className="h-4 w-4 rounded border-emerald-300 text-emerald-600 focus:ring-emerald-500"
                  />
                  <span className="text-xs font-semibold text-emerald-900">
                    This vehicle requires EV charging
                  </span>
                </label>
              </div>

              <button
                type="submit"
                disabled={saving}
                className="rounded-xl bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white shadow-md shadow-blue-500/20 hover:bg-blue-700 transition"
              >
                {saving ? 'Saving vehicle...' : 'Save vehicle'}
              </button>
            </form>
          </div>

          {/* Registered vehicles list matching Figure 4.4 */}
          <div className="lg:col-span-5 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Registered vehicles</h2>

            <div className="mt-6 space-y-4">
              {vehicles.map((v) => (
                <div key={v.id} className="flex items-start justify-between rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                  <div className="flex items-start gap-3.5">
                    <span
                      className={`flex h-10 w-10 items-center justify-center rounded-xl font-bold text-xs ${
                        v.is_electric ? 'bg-cyan-100 text-cyan-800' : 'bg-blue-100 text-blue-800'
                      }`}
                    >
                      {v.is_electric ? 'EV' : 'CAR'}
                    </span>
                    <div>
                      <p className="text-sm font-bold text-slate-900">{v.vehicle_nickname}</p>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {v.vehicle_length} × {v.vehicle_width} × {v.vehicle_height} m
                      </p>
                      <span className="inline-block mt-1 text-[10px] uppercase font-semibold text-slate-400">
                        {v.registration_number} • {v.fuel_type}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 text-xs font-medium text-blue-600">
                    <button type="button" className="hover:underline">
                      Edit
                    </button>
                    <span className="text-slate-300">•</span>
                    <button
                      type="button"
                      onClick={() => handleRemove(v.id)}
                      className="text-red-500 hover:underline"
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
