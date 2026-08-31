import { useEffect, useState, useCallback, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Car, CheckCircle2, AlertTriangle, Compass, MapPin, ShieldAlert, 
  BadgeCheck, X, FileText, Sparkles, Zap, Accessibility, User, Truck, Bike 
} from 'lucide-react';
import { useLocation } from 'react-router-dom';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { PrimaryButton, SecondaryButton, DangerButton } from '../components/ui/button';
import { Modal } from '../components/ui/modal';
import { useSlotWebSocket } from '../hooks/use-websocket';
import { useAuth } from '../context/auth-context';
import api from '../services/api';
import { ParkingLot, ParkingSlot, ParkingAllocation } from '../types/api';

export function LiveParkingPage() {
  const { user } = useAuth();
  const location = useLocation();
  const [lots, setLots] = useState<ParkingLot[]>([]);
  const [selectedLot, setSelectedLot] = useState<ParkingLot | null>(null);
  const [slots, setSlots] = useState<ParkingSlot[]>([]);
  const [activeAllocations, setActiveAllocations] = useState<ParkingAllocation[]>([]);
  const [loadingLots, setLoadingLots] = useState(true);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [licensePlate, setLicensePlate] = useState('');
  const [bookingSlot, setBookingSlot] = useState<ParkingSlot | null>(null);
  const [showBookingModal, setShowBookingModal] = useState(false);
  const [bookingError, setBookingError] = useState<string | null>(null);
  const [activeFilter, setActiveFilter] = useState<string>('ALL');

  // Fetch lots & active allocations on load
  useEffect(() => {
    const initData = async () => {
      try {
        const [lotsRes, allocationsRes] = await Promise.all([
          api.get<ParkingLot[]>('/parking/lots'),
          api.get<ParkingAllocation[]>('/parking/allocations/active'),
        ]);
        setLots(lotsRes.data);
        setActiveAllocations(allocationsRes.data);
        
        const stateLotId = (location.state as any)?.selectLotId;
        const matchingLot = stateLotId ? lotsRes.data.find(l => l.id === stateLotId) : null;
        
        if (matchingLot) {
          setSelectedLot(matchingLot);
        } else if (lotsRes.data.length > 0) {
          setSelectedLot(lotsRes.data[0]);
        }
      } catch (err) {
        console.error('Error loading live parking data:', err);
      } finally {
        setLoadingLots(false);
      }
    };
    initData();
  }, [location]);

  // Fetch slots when selected lot changes
  useEffect(() => {
    if (!selectedLot) return;
    setLoadingSlots(true);
    api.get<ParkingSlot[]>(`/parking/slots/lot/${selectedLot.id}`)
      .then(res => {
        setSlots(res.data);
      })
      .catch(err => console.error(err))
      .finally(() => setLoadingSlots(false));
  }, [selectedLot]);

  // Live WebSocket updates for slots occupancy
  const handleWebSocketUpdate = useCallback((update: any) => {
    if (selectedLot && update.lot_id === selectedLot.id) {
      setSlots(prev => prev.map(s => s.id === update.slot_id ? { ...s, is_occupied: update.is_occupied } : s));
      
      // Update allocations list if slot is freed/occupied
      api.get<ParkingAllocation[]>('/parking/allocations/active')
        .then(res => setActiveAllocations(res.data))
        .catch(err => console.error(err));
    }
  }, [selectedLot]);

  useSlotWebSocket(selectedLot?.id || null, handleWebSocketUpdate);

  // Statistics calculation for the current selected lot
  const lotStats = useMemo(() => {
    if (slots.length === 0) return { total: selectedLot?.capacity || 0, occupied: 0, vacant: selectedLot?.capacity || 0, percent: 0 };
    const total = slots.length;
    const occupied = slots.filter(s => s.is_occupied && s.is_active).length;
    const vacant = slots.filter(s => !s.is_occupied && s.is_active).length;
    const percent = Math.round((occupied / total) * 100);
    return { total, occupied, vacant, percent };
  }, [slots, selectedLot]);

  // Book a slot
  const handleOpenBooking = (slot: ParkingSlot) => {
    setBookingSlot(slot);
    setBookingError(null);
    setLicensePlate('');
    setShowBookingModal(true);
  };

  const handleCreateBooking = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!bookingSlot || !user) return;
    setBookingError(null);

    // Format license plate to uppercase and hyphenated standard (e.g. MH-12-AB-1234)
    let formattedPlate = licensePlate.toUpperCase().trim();
    if (formattedPlate && !formattedPlate.includes('-') && formattedPlate.length > 4) {
      const parts = [
        formattedPlate.substring(0, 2),
        formattedPlate.substring(2, 4),
        formattedPlate.substring(4, 6),
        formattedPlate.substring(6)
      ].filter(p => p.length > 0);
      formattedPlate = parts.join('-');
    }

    try {
      const res = await api.post<ParkingAllocation>('/parking/allocations', {
        slot_id: bookingSlot.id,
        user_id: user.id,
        license_plate: formattedPlate || undefined,
      });

      // Update active allocations in list
      setActiveAllocations(prev => [res.data, ...prev]);

      // Manually mark slot as occupied
      setSlots(prev => prev.map(s => s.id === bookingSlot.id ? { ...s, is_occupied: true } : s));
      
      setShowBookingModal(false);
      setBookingSlot(null);
    } catch (err: any) {
      console.error(err);
      setBookingError(err.response?.data?.detail || 'Booking transaction failed. The slot may have been allocated already.');
    }
  };

  // Release a slot
  const handleReleaseBooking = async (slot: ParkingSlot) => {
    const allocation = activeAllocations.find(a => a.slot_id === slot.id && a.is_active);
    if (!allocation) return;

    try {
      await api.post(`/parking/allocations/${allocation.id}/release`);
      // Update lists
      setActiveAllocations(prev => prev.filter(a => a.id !== allocation.id));
      setSlots(prev => prev.map(s => s.id === slot.id ? { ...s, is_occupied: false } : s));
    } catch (err) {
      console.error('Failed to release allocation:', err);
    }
  };

  // Filter slots list
  const filteredSlots = useMemo(() => {
    if (activeFilter === 'ALL') return slots;
    if (activeFilter === 'VIP') return slots.filter(s => (s.slot_type as string) === 'VIP' || (s.slot_type as string) === 'Reserved');
    if (activeFilter === 'EV') return slots.filter(s => (s.slot_type as string) === 'EV');
    if (activeFilter === 'ACCESSIBLE') return slots.filter(s => (s.slot_type as string) === 'Handicap');
    if (activeFilter === 'MOTO') return slots.filter(s => (s.slot_type as string) === 'Motorcycle');
    if (activeFilter === 'STAFF') return slots.filter(s => (s.slot_type as string) === 'Staff');
    return slots;
  }, [slots, activeFilter]);

  const getSlotTypeDetails = (type: string) => {
    switch (type) {
      case 'VIP':
        return { icon: Sparkles, color: 'text-amber-400', border: 'border-amber-500/20 text-amber-400 bg-amber-950/5' };
      case 'EV':
        return { icon: Zap, color: 'text-emerald-400 animate-pulse', border: 'border-emerald-500/20 text-emerald-400 bg-emerald-950/5' };
      case 'Handicap':
        return { icon: Accessibility, color: 'text-sky-400', border: 'border-sky-500/20 text-sky-400 bg-sky-950/5' };
      case 'Reserved':
      case 'Staff':
        return { icon: User, color: 'text-fuchsia-400', border: 'border-fuchsia-500/20 text-fuchsia-400 bg-fuchsia-950/5' };
      case 'Loading Zone':
        return { icon: Truck, color: 'text-yellow-500', border: 'border-yellow-500/20 text-yellow-400 bg-yellow-950/5' };
      case 'Motorcycle':
        return { icon: Bike, color: 'text-orange-400', border: 'border-orange-500/20 text-orange-400 bg-orange-950/5' };
      default:
        return { icon: Car, color: 'text-slate-400', border: 'border-white/10 bg-slate-900/40 text-slate-300' };
    }
  };

  if (loadingLots) {
    return (
      <AppLayout>
        <div className="flex min-h-[400px] items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Compass className="h-8 w-8 animate-spin text-[rgb(var(--secondary))]" />
            <p className="text-sm text-[rgb(var(--muted))]">Accessing live parking zones...</p>
          </div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Live Parking Operations</h2>
            <p className="mt-3 max-w-3xl text-base leading-7 text-[rgb(var(--muted))]">
              Monitor active slots occupancy, track live allocations, and manage user bookings in real time.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">WebSockets Live</Badge>
            <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">{lots.length} active lots</Badge>
          </div>
        </div>

        {/* Operational Grid */}
        <div className="grid gap-6 xl:grid-cols-[1fr_380px] xl:items-start">
          {/* Main Lot Grid */}
          <div className="space-y-6">
            {/* Lot Selector Card */}
            <Card className="p-5">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Select Facility</label>
                  <select
                    value={selectedLot?.id || ''}
                    onChange={(e) => setSelectedLot(lots.find(l => l.id === e.target.value) || null)}
                    className="mt-1.5 block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                  >
                    {lots.map(lot => (
                      <option key={lot.id} value={lot.id}>
                        {lot.name} ({lot.city}, {lot.state}) -- ₹{(lot.price_per_hour * 83).toFixed(0)}/hr
                      </option>
                    ))}
                  </select>
                </div>

                <div className="grid grid-cols-3 gap-4 text-center sm:text-right">
                  <div>
                    <div className="text-xs text-[rgb(var(--muted))]">Total Capacity</div>
                    <div className="mt-1 text-lg font-semibold text-white">{lotStats.total}</div>
                  </div>
                  <div>
                    <div className="text-xs text-[rgb(var(--muted))]">Vacant Spots</div>
                    <div className="mt-1 text-lg font-semibold text-emerald-400">{lotStats.vacant}</div>
                  </div>
                  <div>
                    <div className="text-xs text-[rgb(var(--muted))]">Occupancy</div>
                    <div className="mt-1 text-lg font-semibold text-amber-500">{lotStats.percent}%</div>
                  </div>
                </div>
              </div>
            </Card>

            {/* Slots Occupancy Grid */}
            <Card className="p-6">
              <div className="flex flex-col md:flex-row md:items-center justify-between border-b border-white/5 pb-4 gap-4">
                <div className="space-y-1">
                  <h3 className="font-semibold text-white">Interactive Space Layout</h3>
                  <p className="text-[11px] text-[rgb(var(--muted))]">Showing {filteredSlots.length} of {slots.length} total spots in this lot.</p>
                </div>
                
                {/* Filters */}
                <div className="flex flex-wrap gap-1.5">
                  {[
                    { code: 'ALL', label: 'All' },
                    { code: 'VIP', label: 'VIP/Res' },
                    { code: 'EV', label: 'EV' },
                    { code: 'ACCESSIBLE', label: 'Accessible' },
                    { code: 'MOTO', label: 'Motorcycle' },
                    { code: 'STAFF', label: 'Staff' }
                  ].map(f => (
                    <button
                      key={f.code}
                      onClick={() => setActiveFilter(f.code)}
                      className={`px-3 py-1.5 rounded-xl text-[10px] font-semibold transition ${
                        activeFilter === f.code
                          ? 'bg-indigo-600 text-white'
                          : 'bg-slate-900 border border-white/5 text-slate-300 hover:text-white'
                      }`}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>
              </div>

              {loadingSlots ? (
                <div className="flex justify-center py-20">
                  <Compass className="h-7 w-7 animate-spin text-[rgb(var(--secondary))]" />
                </div>
              ) : filteredSlots.length === 0 ? (
                <div className="text-center py-20 text-[rgb(var(--muted))] text-sm">
                  No slots registered for this category in this lot.
                </div>
              ) : (
                <div className="mt-6 grid grid-cols-2 gap-3.5 sm:grid-cols-4 md:grid-cols-5 lg:grid-cols-6 xl:grid-cols-5 2xl:grid-cols-6">
                  {filteredSlots.map(slot => {
                    const myBooking = activeAllocations.find(a => a.slot_id === slot.id && a.user_id === user?.id && a.is_active);
                    const slotStyle = getSlotTypeDetails(slot.slot_type);
                    const SlotIcon = slotStyle.icon;
                    return (
                      <motion.div
                        key={slot.id}
                        whileHover={{ y: -2 }}
                        className={`relative rounded-2xl border p-4 text-center cursor-pointer transition-all duration-300 ${
                          slot.is_occupied
                            ? myBooking
                              ? 'border-indigo-500 bg-indigo-950/20 text-indigo-400'
                              : 'border-red-500/20 bg-red-950/10 text-red-400 hover:bg-red-950/20'
                            : `${slotStyle.border} ${slotStyle.color}`
                        }`}
                      >
                        <SlotIcon className={`mx-auto h-5 w-5 mb-2 ${slot.is_occupied ? 'text-red-500' : slotStyle.color}`} />
                        <span className="block text-sm font-bold text-white">{slot.slot_code}</span>
                        <span className="block text-[10px] text-[rgb(var(--muted))] capitalize mt-0.5">
                          {slot.slot_type}
                        </span>

                        <div className="mt-3">
                          {slot.is_occupied ? (
                            myBooking ? (
                              <button
                                onClick={(e) => { e.stopPropagation(); handleReleaseBooking(slot); }}
                                className="w-full rounded-lg bg-indigo-600 py-1 text-[10px] font-semibold text-white hover:bg-indigo-500"
                              >
                                Release
                              </button>
                            ) : (
                              <BadgeCheck className="mx-auto h-4 w-4 text-red-500" />
                            )
                          ) : (
                            <button
                              onClick={(e) => { e.stopPropagation(); handleOpenBooking(slot); }}
                              className="w-full rounded-lg bg-emerald-600 py-1 text-[10px] font-semibold text-white hover:bg-emerald-500"
                            >
                              Book
                            </button>
                          )}
                        </div>
                      </motion.div>
                    );
                  })}
                </div>
              )}
            </Card>
          </div>

          {/* Operational Logs Sidebar */}
          <div className="space-y-6">
            {/* Active Allocations Card */}
            <Card className="p-5">
              <div className="flex items-center justify-between border-b border-white/5 pb-3">
                <h3 className="font-semibold text-white">Active Allocations</h3>
                <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">{activeAllocations.length} Active</Badge>
              </div>

              <div className="mt-4 space-y-3 max-h-[460px] overflow-y-auto pr-1">
                {activeAllocations.length === 0 ? (
                  <p className="text-xs text-[rgb(var(--muted))] text-center py-8">No active parking allocations in the system.</p>
                ) : (
                  activeAllocations.map(allocation => {
                    const associatedSlot = slots.find(s => s.id === allocation.slot_id);
                    return (
                      <div
                        key={allocation.id}
                        className="rounded-2xl border border-white/6 bg-white/[0.02] p-3 text-xs space-y-1.5"
                      >
                        <div className="flex justify-between items-center">
                          <span className="font-semibold text-white">Session: {allocation.id.substring(4, 14)}</span>
                          <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">Active</Badge>
                        </div>
                        <div className="text-[rgb(var(--muted))]">
                          Slot Code: <strong className="text-white">{associatedSlot?.slot_code || '---'}</strong>
                        </div>
                        {allocation.license_plate && (
                          <div className="text-[rgb(var(--muted))]">
                            License Plate: <strong className="text-white">{allocation.license_plate}</strong>
                          </div>
                        )}
                        <div className="text-[rgb(var(--muted))]">
                          Allocated: {new Date(allocation.allocated_at).toLocaleTimeString()}
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </Card>
          </div>
        </div>

        {/* Booking Dialog Modal */}
        <Modal
          open={showBookingModal}
          title={`Allocate Space ${bookingSlot?.slot_code}`}
          description="Register slot occupancy under your active analyst profile."
          onClose={() => setShowBookingModal(false)}
        >
          <form onSubmit={handleCreateBooking} className="space-y-4">
            {bookingError && (
              <div className="rounded-xl border border-red-500/20 bg-red-500/8 px-4 py-3 text-sm text-red-400">
                {bookingError}
              </div>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]" htmlFor="licensePlate">
                Vehicle License Plate (Optional)
              </label>
              <Input
                id="licensePlate"
                name="licensePlate"
                placeholder="e.g. MH12AB1234"
                type="text"
                value={licensePlate}
                onChange={(e) => setLicensePlate(e.target.value)}
              />
            </div>

            <div className="flex justify-end gap-3 pt-4 border-t border-white/5">
              <SecondaryButton onClick={() => setShowBookingModal(false)} type="button">
                Cancel
              </SecondaryButton>
              <PrimaryButton type="submit">
                Confirm Booking
              </PrimaryButton>
            </div>
          </form>
        </Modal>
      </div>
    </AppLayout>
  );
}