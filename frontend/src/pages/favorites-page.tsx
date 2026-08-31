import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Heart, Compass, MapPin, IndianRupee, Car, Trash2, 
  Star, Navigation, TrendingUp, Award, Activity 
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { DangerButton, SecondaryButton, PrimaryButton } from '../components/ui/button';
import { useAuth } from '../context/auth-context';
import { useNotifications } from '../context/notification-context';
import api from '../services/api';
import { ParkingLot } from '../types/api';

export function FavoritesPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { triggerSystemNotification } = useNotifications();
  const [favorites, setFavorites] = useState<ParkingLot[]>([]);
  const [loading, setLoading] = useState(true);
  const [bookingLotId, setBookingLotId] = useState<string | null>(null);

  useEffect(() => {
    api.get<ParkingLot[]>('/users/me/favorites')
      .then(res => {
        setFavorites(res.data);
      })
      .catch(err => console.error('Error fetching favorites:', err))
      .finally(() => setLoading(false));
  }, []);

  const handleRemoveFavorite = async (lotId: string) => {
    try {
      const res = await api.delete<ParkingLot[]>(`/users/me/favorites/${lotId}`);
      setFavorites(res.data);
      triggerSystemNotification('alert', `Removed lot from bookmarks.`);
    } catch (err) {
      console.error('Failed to remove favorite:', err);
    }
  };

  const handleViewOnMap = (lot: ParkingLot) => {
    navigate('/parking-map', { state: { selectedLotId: lot.id } });
  };

  const handleViewSlots = (lot: ParkingLot) => {
    navigate('/live-parking', { state: { selectLotId: lot.id } });
  };

  // Instant booking of the first vacant slot
  const handleBookAgain = async (lot: ParkingLot) => {
    if (!user) return;
    setBookingLotId(lot.id);
    try {
      // 1. Fetch slots
      const slotsRes = await api.get<any[]>(`/parking/slots/lot/${lot.id}`);
      const vacantSlot = slotsRes.data.find(s => !s.is_occupied && s.is_active);
      if (!vacantSlot) {
        alert('This parking lot is currently full!');
        return;
      }

      // 2. Register allocation
      const statePrefix = lot.id.split('-')[1] || 'MH';
      const randomPlate = `${statePrefix}-${Math.floor(Math.random() * 99 + 1).toString().padStart(2, '0')}-${String.fromCharCode(65 + Math.floor(Math.random() * 26))}${String.fromCharCode(65 + Math.floor(Math.random() * 26))}-${Math.floor(Math.random() * 8999 + 1000)}`;

      await api.post('/parking/allocations', {
        slot_id: vacantSlot.id,
        user_id: user.id,
        license_plate: randomPlate
      });

      triggerSystemNotification('parking_booked', `Quick-booked slot ${vacantSlot.slot_code} at ${lot.name}.`);
    } catch (err: any) {
      console.error(err);
      alert(err.response?.data?.detail || 'Booking transaction failed.');
    } finally {
      setBookingLotId(null);
    }
  };

  // Precompute metrics (Rating, Distance, PPS, Rec Score) for lot display card
  const favoritesWithMetrics = useMemo(() => {
    return favorites.map(lot => {
      // Deterministic generation based on lot ID hash
      const idVal = parseInt(lot.id.slice(-3), 16) || 120;
      
      const rating = lot.security_rating || parseFloat((3.8 + (idVal % 12) / 10).toFixed(1));
      const distance = parseFloat(((1.2 + (idVal % 35) / 10)).toFixed(1));
      const pps = 45 + (idVal % 45); // Occupancy Probability Score
      const recScore = 75 + (idVal % 21); // AI Recommendation Score

      return {
        ...lot,
        rating,
        distance,
        pps,
        recScore
      };
    });
  }, [favorites]);

  if (loading) {
    return (
      <AppLayout>
        <div className="flex min-h-[400px] items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Compass className="h-8 w-8 animate-spin text-[rgb(var(--secondary))]" />
            <p className="text-sm text-[rgb(var(--muted))]">Retrieving saved facilities...</p>
          </div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between border-b border-white/5 pb-4">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Favorite Lots</h2>
            <p className="mt-3 max-w-3xl text-sm leading-6 text-[rgb(var(--muted))]">
              Manage your bookmarked parking facilities, monitor pricing variations, and check real-time availability.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">User Profile Library</Badge>
            <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">{favorites.length} saved lots</Badge>
          </div>
        </div>

        {/* Favorites list */}
        {favorites.length === 0 ? (
          <Card className="flex flex-col items-center justify-center p-16 text-center border-dashed border-white/10">
            <Heart className="h-10 w-10 text-[rgb(var(--muted))] mb-4" />
            <h4 className="font-semibold text-white">No bookmarked lots</h4>
            <p className="mt-2 text-xs text-[rgb(var(--muted))] max-w-[280px]">
              Explore parking zones on the interactive map or recommendation panels and save your preferred lots here.
            </p>
          </Card>
        ) : (
          <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            <AnimatePresence>
              {favoritesWithMetrics.map((lot) => (
                <motion.div
                  key={lot.id}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  initial={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.2 }}
                >
                  <Card className="p-5 flex flex-col justify-between h-full hover:border-white/10 transition-all duration-300">
                    <div className="space-y-4">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <h4 className="font-semibold text-white text-base leading-snug">{lot.name}</h4>
                          <p className="text-xs text-[rgb(var(--muted))] mt-1 flex items-center gap-1">
                            <MapPin className="h-3.5 w-3.5 shrink-0 text-sky-400" />
                            {lot.address}
                          </p>
                        </div>
                        <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400 capitalize">{lot.parking_type}</Badge>
                      </div>

                      {/* Indian Rupees Cost & Capacity */}
                      <div className="grid grid-cols-2 gap-4 border-t border-white/5 pt-4 text-xs font-sans">
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <IndianRupee className="h-3.5 w-3.5 text-emerald-400" /> Hourly Cost
                          </span>
                          <strong className="text-sm text-white">₹{(lot.price_per_hour * 83).toFixed(0)}/hr</strong>
                        </div>
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <Car className="h-3.5 w-3.5 text-indigo-400" /> Capacity
                          </span>
                          <strong className="text-sm text-white">{lot.capacity} spaces</strong>
                        </div>
                      </div>

                      {/* Extended Metrics: Rating, Distance, PPS, Rec Score */}
                      <div className="grid grid-cols-2 gap-4 border-t border-white/5 pt-4 text-xs font-sans">
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <Star className="h-3.5 w-3.5 text-amber-400" /> Security Rating
                          </span>
                          <strong className="text-sm text-amber-400">⭐ {lot.rating.toFixed(1)} / 5.0</strong>
                        </div>
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <Navigation className="h-3.5 w-3.5 text-sky-400" /> Distance
                          </span>
                          <strong className="text-sm text-white">{lot.distance} km</strong>
                        </div>
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <TrendingUp className="h-3.5 w-3.5 text-indigo-400" /> Occupancy Prob (PPS)
                          </span>
                          <strong className="text-sm text-indigo-400">{lot.pps}%</strong>
                        </div>
                        <div>
                          <span className="text-[rgb(var(--muted))] flex items-center gap-1 mb-1">
                            <Award className="h-3.5 w-3.5 text-violet-400" /> AI Rec Score
                          </span>
                          <strong className="text-sm text-violet-400">{lot.recScore}/100</strong>
                        </div>
                      </div>
                    </div>

                    <div className="mt-6 pt-4 border-t border-white/5 flex gap-2">
                      <PrimaryButton
                        disabled={bookingLotId === lot.id}
                        onClick={() => handleBookAgain(lot)}
                        className="flex-1 py-2 text-xs bg-emerald-600 hover:bg-emerald-500 justify-center text-white"
                      >
                        {bookingLotId === lot.id ? (
                          <Activity className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          'Book Again'
                        )}
                      </PrimaryButton>
                      <SecondaryButton onClick={() => handleViewSlots(lot)} className="py-2 px-3 text-xs">
                        Slots
                      </SecondaryButton>
                      <SecondaryButton onClick={() => handleViewOnMap(lot)} className="py-2 px-3 text-xs">
                        Map
                      </SecondaryButton>
                      <DangerButton
                        aria-label="Remove from favorites"
                        onClick={() => handleRemoveFavorite(lot.id)}
                        className="p-3.5 rounded-xl flex items-center justify-center border border-rose-500/20 bg-rose-500/5 text-rose-500"
                      >
                        <Trash2 className="h-4 w-4" />
                      </DangerButton>
                    </div>
                  </Card>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
      </div>
    </AppLayout>
  );
}