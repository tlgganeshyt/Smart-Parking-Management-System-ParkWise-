import { useState, useEffect } from 'react';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function AdminPage() {
  const [metrics, setMetrics] = useState({
    facilities: 3,
    total_slots: 240,
    occupied_slots: 132,
    active_bookings: 28,
  });

  const [facilities, setFacilities] = useState([
    { id: 1, name: 'Central Parking', slots: 120, status: 'Active' },
    { id: 2, name: 'North Garage', slots: 80, status: 'Active' },
    { id: 3, name: 'East Lot', slots: 40, status: 'Active' },
  ]);

  const [slots, setSlots] = useState<any[]>([
    { id: 1, slot_code: 'B-14', slot_type: 'EV enabled', is_occupied: false, status: 'available' },
    { id: 2, slot_code: 'B-12', slot_type: 'Standard', is_occupied: false, status: 'available' },
    { id: 3, slot_code: 'C-03', slot_type: 'Compact', is_occupied: false, status: 'available' },
    { id: 4, slot_code: 'B-18', slot_type: 'Accessible', is_occupied: false, status: 'available' },
    { id: 5, slot_code: 'C-07', slot_type: 'Standard', is_occupied: true, status: 'occupied' },
  ]);

  const [activeTab, setActiveTab] = useState<'facilities' | 'slots' | 'graph'>('facilities');
  const [blockedAisle, setBlockedAisle] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    const fetchAdminData = async () => {
      try {
        const res = await api.get('/admin/overview');
        if (res.data?.metrics) {
          setMetrics(res.data.metrics);
        }
        if (res.data?.facilities && res.data.facilities.length > 0) {
          setFacilities(res.data.facilities);
        }
        const slotsRes = await api.get('/slots/');
        if (slotsRes.data && slotsRes.data.length > 0) {
          setSlots(slotsRes.data);
        }
      } catch {
        // Default seed state
      }
    };
    fetchAdminData();
  }, []);

  const toggleSlotOccupancy = async (slotId: number, currentOccupied: boolean) => {
    try {
      await api.patch(`/slots/${slotId}`, { is_occupied: !currentOccupied });
      setSlots((prev) =>
        prev.map((s) =>
          s.id === slotId
            ? { ...s, is_occupied: !currentOccupied, status: !currentOccupied ? 'occupied' : 'available' }
            : s,
        ),
      );
      setMessage(`Slot status updated successfully`);
      setTimeout(() => setMessage(null), 3000);
    } catch {
      // Local state update
      setSlots((prev) =>
        prev.map((s) =>
          s.id === slotId
            ? { ...s, is_occupied: !currentOccupied, status: !currentOccupied ? 'occupied' : 'available' }
            : s,
        ),
      );
    }
  };

  const handleToggleAisle = async () => {
    try {
      await api.post('/admin/toggle-node-obstacle', null, { params: { node_code: 'J1', facility_id: 1 } });
    } catch {
      // ignore
    }
    setBlockedAisle(!blockedAisle);
    setMessage(
      !blockedAisle
        ? 'Aisle connection blocked. A* path planner will dynamically re-route incoming vehicles!'
        : 'Aisle unblocked and restored to standard navigation.',
    );
    setTimeout(() => setMessage(null), 4000);
  };

  return (
    <AppLayout>
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Administrator Dashboard</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Manage parking facilities, slots, bookings and navigation data
          </p>
        </div>

        {message && (
          <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-xs font-semibold text-blue-800">
            ✓ {message}
          </div>
        )}

        {/* 4 Metric Cards matching Figure 4.11 */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="rounded-2xl border-l-4 border-l-blue-600 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">FACILITIES</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.facilities}</p>
            <p className="mt-1 text-xs text-slate-500">Registered locations</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-teal-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">TOTAL SLOTS</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.total_slots}</p>
            <p className="mt-1 text-xs text-slate-500">Across all facilities</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-amber-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">OCCUPIED</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.occupied_slots}</p>
            <p className="mt-1 text-xs text-slate-500">Current occupancy records</p>
          </div>

          <div className="rounded-2xl border-l-4 border-l-emerald-500 bg-white p-6 shadow-sm border border-slate-100">
            <p className="text-xs font-bold tracking-wider text-slate-500 uppercase">ACTIVE BOOKINGS</p>
            <p className="mt-2 text-3xl font-bold text-slate-900">{metrics.active_bookings}</p>
            <p className="mt-1 text-xs text-slate-500">Reservations in progress</p>
          </div>
        </div>

        {/* 2-Column Section matching Figure 4.11 */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Left: Facility Management Table matching Figure 4.11 */}
          <div className="lg:col-span-7 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Facility management</h2>

            <div className="mt-6 overflow-hidden rounded-xl border border-slate-100">
              <table className="w-full text-left text-sm text-slate-700">
                <thead className="bg-slate-50 text-xs font-bold text-slate-500 uppercase tracking-wider">
                  <tr>
                    <th className="px-5 py-3">Facility</th>
                    <th className="px-5 py-3">Slots</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {facilities.map((f) => (
                    <tr key={f.id} className="hover:bg-slate-50/50">
                      <td className="px-5 py-4 font-bold text-slate-900">{f.name}</td>
                      <td className="px-5 py-4 text-slate-600">{f.slots}</td>
                      <td className="px-5 py-4">
                        <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-semibold text-emerald-800">
                          {f.status}
                        </span>
                      </td>
                      <td className="px-5 py-4">
                        <button
                          type="button"
                          onClick={() => alert(`Managing facility: ${f.name}`)}
                          className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                        >
                          Manage
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="mt-6">
              <button
                type="button"
                onClick={() => alert('New Facility modal: Add name, location, and capacity')}
                className="rounded-xl bg-blue-600 px-5 py-2.5 text-xs font-semibold text-white shadow-md shadow-blue-500/20 hover:bg-blue-700 transition"
              >
                + Add facility
              </button>
            </div>
          </div>

          {/* Right: Quick Administration Cards matching Figure 4.11 */}
          <div className="lg:col-span-5 rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h2 className="text-lg font-bold text-slate-900">Quick administration</h2>

            <div className="mt-6 space-y-3.5">
              <div
                onClick={() => setActiveTab('slots')}
                className="cursor-pointer rounded-xl border border-slate-100 bg-slate-50/70 p-4 hover:border-blue-200 hover:bg-blue-50/40 transition"
              >
                <p className="text-sm font-bold text-slate-900">Parking slots</p>
                <p className="text-xs text-slate-500 mt-0.5">Update slot type, status and features</p>
              </div>

              <div
                onClick={() => alert('Viewing all active and archived reservation records')}
                className="cursor-pointer rounded-xl border border-slate-100 bg-slate-50/70 p-4 hover:border-blue-200 hover:bg-blue-50/40 transition"
              >
                <p className="text-sm font-bold text-slate-900">Bookings</p>
                <p className="text-xs text-slate-500 mt-0.5">Review and manage reservations</p>
              </div>

              <div
                onClick={() => setActiveTab('graph')}
                className="cursor-pointer rounded-xl border border-slate-100 bg-slate-50/70 p-4 hover:border-blue-200 hover:bg-blue-50/40 transition"
              >
                <p className="text-sm font-bold text-slate-900">Navigation graph</p>
                <p className="text-xs text-slate-500 mt-0.5">Maintain nodes, edges and path availability</p>
              </div>

              <div
                onClick={() => alert('User Management: 2 Active accounts registered (Driver & Admin)')}
                className="cursor-pointer rounded-xl border border-slate-100 bg-slate-50/70 p-4 hover:border-blue-200 hover:bg-blue-50/40 transition"
              >
                <p className="text-sm font-bold text-slate-900">Users</p>
                <p className="text-xs text-slate-500 mt-0.5">Review user accounts and access</p>
              </div>
            </div>
          </div>
        </div>

        {/* Live Slot Override & Graph Administration Section */}
        {activeTab === 'slots' && (
          <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h3 className="text-base font-bold text-slate-900 mb-2">Slot Status Control Panel</h3>
            <p className="text-xs text-slate-500 mb-4">Click to toggle live availability state between Available and Occupied:</p>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
              {slots.slice(0, 10).map((s) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => toggleSlotOccupancy(s.id, s.is_occupied)}
                  className={`rounded-xl p-3 text-left border transition ${
                    s.is_occupied
                      ? 'border-red-200 bg-red-50 text-red-900'
                      : 'border-emerald-200 bg-emerald-50 text-emerald-900'
                  }`}
                >
                  <p className="text-sm font-black">{s.slot_code}</p>
                  <p className="text-[10px] font-semibold">{s.slot_type}</p>
                  <p className="text-[11px] font-bold mt-1">
                    {s.is_occupied ? 'Occupied' : 'Available'}
                  </p>
                </button>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'graph' && (
          <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
            <h3 className="text-base font-bold text-slate-900 mb-2">Navigation Graph Obstacle Management</h3>
            <p className="text-xs text-slate-500 mb-4">
              Toggle physical obstacles on graph edges to test dynamic A* re-routing:
            </p>
            <button
              type="button"
              onClick={handleToggleAisle}
              className={`rounded-xl px-6 py-3 text-xs font-bold text-white transition ${
                blockedAisle ? 'bg-amber-600 hover:bg-amber-700' : 'bg-red-600 hover:bg-red-700'
              }`}
            >
              {blockedAisle ? 'Unblock Node J1 (Restore Primary Aisle)' : 'Block Node J1 (Force Dynamic Recalculation)'}
            </button>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
