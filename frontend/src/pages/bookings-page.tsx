import { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function BookingsPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const slotFromParam = searchParams.get('slot') || 'B-14';

  const [activeBooking, setActiveBooking] = useState({
    booking_reference: 'PK-2048',
    facility: 'Central Parking Facility',
    parking_slot: slotFromParam,
    vehicle: 'Nissan Leaf',
    date_time: 'Today, 10:00 AM - 12:00 PM',
    status: 'Confirmed',
  });

  const [allBookings, setAllBookings] = useState([
    {
      id: 1,
      booking_reference: 'PK-2048',
      facility_name: 'Central Parking Facility',
      slot_code: slotFromParam,
      vehicle_name: 'Nissan Leaf (Electric car)',
      booking_start: 'Today, 10:00 AM',
      booking_end: 'Today, 12:00 PM',
      booking_status: 'confirmed',
    },
    {
      id: 2,
      booking_reference: 'PK-1092',
      facility_name: 'North Garage',
      slot_code: 'A-04',
      vehicle_name: 'Toyota Corolla (Car)',
      booking_start: 'Yesterday, 02:00 PM',
      booking_end: 'Yesterday, 04:00 PM',
      booking_status: 'completed',
    },
  ]);

  useEffect(() => {
    const fetchBookings = async () => {
      try {
        const res = await api.get('/bookings/');
        if (res.data && res.data.length > 0) {
          setAllBookings(res.data);
          const first = res.data[0];
          setActiveBooking({
            booking_reference: first.booking_reference,
            facility: first.facility_name,
            parking_slot: first.slot_code,
            vehicle: first.vehicle_name,
            date_time: `${first.booking_start} - ${first.booking_end}`,
            status: first.booking_status.toUpperCase(),
          });
        }
      } catch {
        // Use default seed matching Figure 4.10
      }
    };
    fetchBookings();
  }, []);

  return (
    <AppLayout>
      <div className="space-y-10">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Booking Confirmation</h1>
          <p className="text-sm text-slate-500 mt-0.5">Review your reservation details</p>
        </div>

        {/* Confirmation Card matching Figure 4.10 */}
        <div className="mx-auto max-w-2xl rounded-3xl bg-white p-10 shadow-sm border border-slate-100 text-center">
          {/* Green Checkmark Circle */}
          <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-emerald-100 text-emerald-600 mb-6">
            <svg className="h-10 w-10" fill="none" stroke="currentColor" strokeWidth="3" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </div>

          <h2 className="text-2xl font-black text-slate-900">Booking confirmed!</h2>
          <p className="mt-1 text-sm text-slate-500">Your parking space has been reserved.</p>

          {/* Details Table Card matching Figure 4.10 */}
          <div className="mt-8 rounded-2xl border border-slate-100 bg-slate-50/70 p-6 text-left text-sm space-y-3.5">
            <div className="flex justify-between items-center py-1 border-b border-slate-200/60">
              <span className="text-xs font-semibold text-slate-500">Booking reference</span>
              <span className="font-mono font-bold text-slate-900">{activeBooking.booking_reference}</span>
            </div>

            <div className="flex justify-between items-center py-1 border-b border-slate-200/60">
              <span className="text-xs font-semibold text-slate-500">Facility</span>
              <span className="font-semibold text-slate-900">{activeBooking.facility}</span>
            </div>

            <div className="flex justify-between items-center py-1 border-b border-slate-200/60">
              <span className="text-xs font-semibold text-slate-500">Parking slot</span>
              <span className="font-bold text-blue-600 text-base">{activeBooking.parking_slot}</span>
            </div>

            <div className="flex justify-between items-center py-1 border-b border-slate-200/60">
              <span className="text-xs font-semibold text-slate-500">Vehicle</span>
              <span className="font-semibold text-slate-900">{activeBooking.vehicle}</span>
            </div>

            <div className="flex justify-between items-center py-1 border-b border-slate-200/60">
              <span className="text-xs font-semibold text-slate-500">Date & time</span>
              <span className="font-semibold text-slate-900">{activeBooking.date_time}</span>
            </div>

            <div className="flex justify-between items-center pt-1">
              <span className="text-xs font-semibold text-slate-500">Status</span>
              <span className="rounded-full bg-emerald-100 px-3 py-0.5 text-xs font-bold text-emerald-800">
                {activeBooking.status}
              </span>
            </div>
          </div>

          {/* 2 Action Buttons matching Figure 4.10 */}
          <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
            <button
              type="button"
              onClick={() => alert(`Showing details for Booking ${activeBooking.booking_reference}`)}
              className="w-full sm:w-auto rounded-xl bg-blue-600 px-8 py-3 text-sm font-semibold text-white shadow-md shadow-blue-500/20 hover:bg-blue-700 transition"
            >
              View booking
            </button>
            <button
              type="button"
              onClick={() => navigate(`/navigation?slot=${activeBooking.parking_slot}`)}
              className="w-full sm:w-auto rounded-xl bg-teal-600 px-8 py-3 text-sm font-semibold text-white shadow-md shadow-teal-500/20 hover:bg-teal-700 transition"
            >
              Open navigation
            </button>
          </div>
        </div>

        {/* Previous Bookings Section */}
        <div className="rounded-2xl bg-white p-6 shadow-sm border border-slate-100">
          <h3 className="text-base font-bold text-slate-900 mb-4">Your Recent Bookings</h3>
          <div className="divide-y divide-slate-100">
            {allBookings.map((b) => (
              <div key={b.id} className="flex flex-col sm:flex-row sm:items-center justify-between py-4 gap-2">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono font-bold text-slate-900">{b.booking_reference}</span>
                    <span className="rounded-md bg-blue-50 text-blue-700 text-xs px-2 py-0.5 font-bold">
                      Slot {b.slot_code}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-1">
                    {b.facility_name} • {b.vehicle_name}
                  </p>
                  <p className="text-[11px] text-slate-400 mt-0.5">
                    {b.booking_start} — {b.booking_end}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                      b.booking_status === 'confirmed'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-slate-100 text-slate-600'
                    }`}
                  >
                    {b.booking_status.toUpperCase()}
                  </span>
                  <button
                    type="button"
                    onClick={() => navigate(`/navigation?slot=${b.slot_code}`)}
                    className="text-xs font-semibold text-blue-600 hover:underline"
                  >
                    Navigate
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
