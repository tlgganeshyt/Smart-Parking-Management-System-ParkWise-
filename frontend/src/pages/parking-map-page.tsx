import { useEffect, useState, useCallback, useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  GoogleMap, 
  MarkerF, 
  InfoWindowF, 
  DirectionsRenderer 
} from '@react-google-maps/api';
import { useGoogleMaps } from '../context/google-maps-context';
import { useAuth } from '../context/auth-context';
import { useNotifications } from '../context/notification-context';
import { 
  MapPin, 
  Navigation, 
  Cloud, 
  CloudRain, 
  Sun, 
  Wind, 
  Car, 
  IndianRupee, 
  Activity, 
  ChevronRight, 
  Info, 
  Compass,
  AlertTriangle,
  Award
} from 'lucide-react';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { useSlotWebSocket } from '../hooks/use-websocket';
import api from '../services/api';

interface ParkingSpace {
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
  district?: string;
  state?: string;
  pin_code?: string;
  covered_open?: string;
  security_rating?: number;
  weather_compatibility?: string;
  popular_landmarks?: string;
}

export function ParkingMapPage() {
  const { user } = useAuth();
  const { triggerSystemNotification } = useNotifications();
  const location = useLocation();
  const [lots, setLots] = useState<ParkingSpace[]>([]);
  const [selectedLot, setSelectedLot] = useState<ParkingSpace | null>(null);
  const [userLocation, setUserLocation] = useState<google.maps.LatLngLiteral | null>(null);
  const [mapCenter, setMapCenter] = useState<google.maps.LatLngLiteral>({ lat: 28.6139, lng: 77.2090 });
  const [slots, setSlots] = useState<any[]>([]);
  const [weather, setWeather] = useState<any | null>(null);
  const [traffic, setTraffic] = useState<any | null>(null);
  const [prediction, setPrediction] = useState<any | null>(null);
  const [travelMode, setTravelMode] = useState<string>('DRIVING');
  const [directions, setDirections] = useState<google.maps.DirectionsResult | null>(null);
  const [loadingWeather, setLoadingWeather] = useState(false);
  const [loadingTraffic, setLoadingTraffic] = useState(false);
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  const [booking, setBooking] = useState(false);

  const [map, setMap] = useState<google.maps.Map | null>(null);
  const [localSearchQuery, setLocalSearchQuery] = useState('');

  const onLoad = useCallback((mapInstance: google.maps.Map) => {
    setMap(mapInstance);
  }, []);

  const onUnmount = useCallback(() => {
    setMap(null);
  }, []);

  const selectAndHighlightLot = useCallback((lot: ParkingSpace) => {
    setSelectedLot(lot);
    const loc = { lat: lot.latitude, lng: lot.longitude };
    setMapCenter(loc);
    if (map) {
      map.panTo(loc);
      map.setZoom(16);
    }
  }, [map]);

  const filteredLots = useMemo(() => {
    if (!localSearchQuery.trim()) return [];
    const queryLower = localSearchQuery.toLowerCase();
    return lots.filter(lot => 
      lot.name.toLowerCase().includes(queryLower) ||
      lot.parking_zone_id.toLowerCase().includes(queryLower) ||
      lot.address.toLowerCase().includes(queryLower) ||
      (lot.city && lot.city.toLowerCase().includes(queryLower)) ||
      (lot.district && lot.district.toLowerCase().includes(queryLower)) ||
      (lot.state && lot.state.toLowerCase().includes(queryLower)) ||
      (lot.pin_code && lot.pin_code.toLowerCase().includes(queryLower)) ||
      (lot.popular_landmarks && lot.popular_landmarks.toLowerCase().includes(queryLower))
    );
  }, [lots, localSearchQuery]);

  // Map settings
  const { isLoaded } = useGoogleMaps();

  // Fetch all lots on mount
  useEffect(() => {
    api.get('/parking/lots')
      .then(res => setLots(res.data))
      .catch(err => console.error('Error loading lots:', err));
  }, []);

  // Detect user location
  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const loc = {
            lat: position.coords.latitude,
            lng: position.coords.longitude
          };
          setUserLocation(loc);
          setMapCenter(loc);
        },
        (error) => {
          console.warn('Geolocation permission denied or failed:', error);
          if (lots.length > 0) {
            const loc = { lat: lots[0].latitude, lng: lots[0].longitude };
            setMapCenter(loc);
          }
        }
      );
    }
  }, [lots]);

  // Select lot from navigation state if redirected
  useEffect(() => {
    const stateLotId = (location.state as any)?.selectedLotId;
    if (stateLotId && lots.length > 0) {
      const lot = lots.find(l => l.id === stateLotId);
      if (lot) {
        selectAndHighlightLot(lot);
      }
    }
  }, [location, lots, selectAndHighlightLot]);

  // Parse URL search query parameters (e.g. ?search=PK-HOS-0000014)
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const searchQuery = params.get('search');
    if (searchQuery && lots.length > 0) {
      const queryLower = searchQuery.toLowerCase();
      const foundLot = lots.find(lot => 
        lot.name.toLowerCase().includes(queryLower) ||
        lot.parking_zone_id.toLowerCase().includes(queryLower) ||
        lot.address.toLowerCase().includes(queryLower) ||
        (lot.city && lot.city.toLowerCase().includes(queryLower)) ||
        (lot.district && lot.district.toLowerCase().includes(queryLower)) ||
        (lot.state && lot.state.toLowerCase().includes(queryLower)) ||
        (lot.pin_code && lot.pin_code.toLowerCase().includes(queryLower)) ||
        (lot.popular_landmarks && lot.popular_landmarks.toLowerCase().includes(queryLower))
      );
      if (foundLot) {
        selectAndHighlightLot(foundLot);
      }
    }
  }, [location.search, lots, selectAndHighlightLot]);

  // Fetch slots and weather/traffic when lot is selected
  useEffect(() => {
    if (!selectedLot) return;

    // Reset details
    setSlots([]);
    setWeather(null);
    setTraffic(null);
    setPrediction(null);
    setDirections(null);

    // Fetch slot listing
    api.get(`/parking/slots/lot/${selectedLot.id}`)
      .then(res => setSlots(res.data))
      .catch(err => console.error(err));

    // Fetch Weather Proxy
    setLoadingWeather(true);
    api.get(`/external/weather?lat=${selectedLot.latitude}&lon=${selectedLot.longitude}`)
      .then(res => setWeather(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoadingWeather(false));

    // Fetch Traffic Proxy (if user location is available)
    if (userLocation) {
      setLoadingTraffic(true);
      const originStr = `${userLocation.lat},${userLocation.lng}`;
      const destStr = `${selectedLot.latitude},${selectedLot.longitude}`;
      api.get(`/external/traffic?origin=${originStr}&destination=${destStr}&mode=${travelMode.toLowerCase()}`)
        .then(res => {
          setTraffic(res.data);
          // If live maps script is loaded, render live directions routing too
          if (isLoaded) {
            const directionsService = new window.google.maps.DirectionsService();
            directionsService.route(
              {
                origin: userLocation,
                destination: { lat: selectedLot.latitude, lng: selectedLot.longitude },
                travelMode: window.google.maps.TravelMode[travelMode as keyof typeof window.google.maps.TravelMode]
              },
              (result, status) => {
                if (status === 'OK') {
                  setDirections(result);
                } else {
                  console.error('Directions request failed:', status);
                }
              }
            );
          }
        })
        .catch(err => console.error(err))
        .finally(() => setLoadingTraffic(false));
    }
  }, [selectedLot, userLocation, travelMode, isLoaded]);

  // Live WebSocket listener for slot updates
  const handleWebSocketUpdate = useCallback((update: any) => {
    if (selectedLot && update.lot_id === selectedLot.id) {
      setSlots(prev => prev.map(s => s.id === update.slot_id ? { ...s, is_occupied: update.is_occupied } : s));
    }
  }, [selectedLot]);

  useSlotWebSocket(selectedLot?.id || null, handleWebSocketUpdate);

  // Calculate live vacancies
  const vacantCount = useMemo(() => {
    if (slots.length === 0) return selectedLot?.capacity || 0;
    return slots.filter(s => !s.is_occupied && s.is_active).length;
  }, [slots, selectedLot]);

  // Handle Predict Spot Availability
  const handlePredictAvailability = async () => {
    if (!selectedLot || !weather) return;

    setLoadingPrediction(true);
    const trafficDensity = traffic?.traffic?.traffic_density || 0.1;
    const avgSpeed = traffic?.traffic?.average_speed || 40.0;
    const congestion = traffic?.traffic?.road_congestion || 0.15;

    const payload = {
      parking_info: {
        parking_type: selectedLot.parking_type,
        parking_zone: selectedLot.parking_zone_id.replace('zone_', ''),
        city: selectedLot.city || 'Kolkata',
        latitude: selectedLot.latitude,
        longitude: selectedLot.longitude,
        capacity: selectedLot.capacity,
        parking_cost: selectedLot.price_per_hour,
        covered_parking: selectedLot.covered_open === 'Covered',
        ev_charging: true,
        security_rating: selectedLot.security_rating || 4.0,
        accessibility: true
      },
      traffic_info: {
        traffic_density: trafficDensity,
        average_speed: avgSpeed,
        road_congestion: congestion
      },
      weather_info: {
        temperature: weather.temperature,
        humidity: weather.humidity,
        rainfall: weather.rainfall,
        wind_speed: weather.wind_speed,
        weather_condition: weather.weather_condition
      },
      event_info: {
        nearby_event: false,
        event_type: 'none',
        expected_crowd: 0,
        event_distance: 999.0
      },
      target_timestamp: new Date().toISOString()
    };

    try {
      const response = await api.post('/predictions', payload);
      setPrediction(response.data);
    } catch (e) {
      console.error('Prediction query failed:', e);
    } finally {
      setLoadingPrediction(false);
    }
  };

  // Book the first vacant slot
  const handleBookNow = async () => {
    if (!selectedLot || !user) return;
    const vacantSlot = slots.find(s => !s.is_occupied && s.is_active);
    if (!vacantSlot) {
      alert('No vacant slots available in this lot!');
      return;
    }

    setBooking(true);
    const statePrefix = selectedLot.id.split('-')[1] || 'MH';
    const randomPlate = `${statePrefix}-${Math.floor(Math.random() * 99 + 1).toString().padStart(2, '0')}-${String.fromCharCode(65 + Math.floor(Math.random() * 26))}${String.fromCharCode(65 + Math.floor(Math.random() * 26))}-${Math.floor(Math.random() * 8999 + 1000)}`;

    try {
      await api.post('/parking/allocations', {
        slot_id: vacantSlot.id,
        user_id: user.id,
        license_plate: randomPlate
      });
      // Optimistic state update
      setSlots(prev => prev.map(s => s.id === vacantSlot.id ? { ...s, is_occupied: true } : s));
      triggerSystemNotification('parking_booked', `Successfully booked slot ${vacantSlot.slot_code} at ${selectedLot.name} via map interface.`);
    } catch (err: any) {
      console.error(err);
      alert(err.response?.data?.detail || 'Booking transaction failed.');
    } finally {
      setBooking(false);
    }
  };

  const mapOptions = useMemo(() => ({
    styles: [
      { elementType: 'geometry', stylers: [{ color: '#0f172a' }] },
      { elementType: 'labels.text.stroke', stylers: [{ color: '#0f172a' }] },
      { elementType: 'labels.text.fill', stylers: [{ color: '#64748b' }] },
      { featureType: 'administrative.locality', elementType: 'labels.text.fill', stylers: [{ color: '#e2e8f0' }] },
      { featureType: 'poi', elementType: 'labels.text.fill', stylers: [{ color: '#94a3b8' }] },
      { featureType: 'poi.park', elementType: 'geometry', stylers: [{ color: '#1e293b' }] },
      { featureType: 'poi.park', elementType: 'labels.text.fill', stylers: [{ color: '#475569' }] },
      { featureType: 'road', elementType: 'geometry', stylers: [{ color: '#1e293b' }] },
      { featureType: 'road', elementType: 'geometry.stroke', stylers: [{ color: '#334155' }] },
      { featureType: 'road', elementType: 'labels.text.fill', stylers: [{ color: '#64748b' }] },
      { featureType: 'transit', elementType: 'geometry', stylers: [{ color: '#1e293b' }] },
      { featureType: 'water', elementType: 'geometry', stylers: [{ color: '#020617' }] }
    ],
    disableDefaultUI: false,
    mapTypeControl: true,
    streetViewControl: false,
    fullscreenControl: true
  }), []);

  return (
    <AppLayout>
      <div className="grid h-[calc(100vh-8.5rem)] gap-6 lg:grid-cols-[1fr_380px] xl:grid-cols-[1fr_420px]">
        {/* Map Panel */}
        <Card className="relative overflow-hidden border-[rgb(var(--border))] bg-slate-950 p-0">
          {!isLoaded ? (
            <div className="flex h-full items-center justify-center text-[rgb(var(--muted))]">
              <Compass className="h-8 w-8 animate-spin" />
              <span className="ml-3 text-lg">Initializing Google Maps...</span>
            </div>
          ) : (
            <GoogleMap
              onLoad={onLoad}
              onUnmount={onUnmount}
              center={mapCenter}
              zoom={13}
              mapContainerClassName="h-full w-full"
              options={mapOptions}
            >
              {/* User location pulse marker */}
              {userLocation && (
                <MarkerF
                  position={userLocation}
                  icon={{
                    path: window.google.maps.SymbolPath.CIRCLE,
                    scale: 7,
                    fillColor: '#3b82f6',
                    fillOpacity: 1,
                    strokeColor: '#ffffff',
                    strokeWeight: 2
                  }}
                  title="Your Location"
                />
              )}

              {/* Parking lot markers */}
              {lots.map(lot => {
                const isSelected = selectedLot?.id === lot.id;
                return (
                  <MarkerF
                    key={lot.id}
                    position={{ lat: lot.latitude, lng: lot.longitude }}
                    onClick={() => selectAndHighlightLot(lot)}
                    icon={{
                      path: 'M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z',
                      fillColor: isSelected ? '#10b981' : '#f59e0b',
                      fillOpacity: 0.9,
                      strokeWeight: 1,
                      strokeColor: '#ffffff',
                      scale: 1.5,
                      anchor: { x: 12, y: 22 } as any
                    }}
                  />
                );
              })}

              {/* Render route directions */}
              {directions && (
                <DirectionsRenderer
                  directions={directions}
                  options={{
                    suppressMarkers: true,
                    polylineOptions: {
                      strokeColor: '#10b981',
                      strokeWeight: 5,
                      strokeOpacity: 0.8
                    }
                  }}
                />
              )}
              {/* Selected Lot Info Window */}
              {selectedLot && (
                <InfoWindowF
                  position={{ lat: selectedLot.latitude, lng: selectedLot.longitude }}
                  onCloseClick={() => setSelectedLot(null)}
                >
                  <div className="p-2 text-slate-900 max-w-[200px]">
                    <h5 className="font-bold text-sm">{selectedLot.name}</h5>
                    <p className="text-xs mt-1 text-slate-700">{selectedLot.address}</p>
                    <div className="mt-2 flex justify-between text-xs font-semibold">
                      <span className="text-indigo-600">₹{(selectedLot.price_per_hour * 83).toFixed(0)}/hr</span>
                      <span className="text-emerald-600">Cap: {selectedLot.capacity}</span>
                    </div>
                  </div>
                </InfoWindowF>
              )}
            </GoogleMap>
          )}

          {/* Map Overlay Badge */}
          <div className="absolute left-4 top-4 z-10 flex gap-2">
            <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">Live Map Telemetry</Badge>
            <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">WebSockets Active</Badge>
          </div>
        </Card>

        {/* Selected Lot Sidebar */}
        <div className="flex flex-col gap-6 overflow-y-auto pr-1">
          {/* Sidebar Search Box */}
          <Card className="p-4 flex flex-col gap-2">
            <h4 className="text-xs font-semibold text-white uppercase tracking-wider">Search Parking Facilities</h4>
            <div className="relative flex w-full items-center">
              <Compass className="pointer-events-none absolute left-3.5 h-4 w-4 text-[rgb(var(--muted))]" />
              <input
                type="text"
                placeholder="Search by name, state, city, landmark..."
                className="block w-full rounded-xl border border-white/8 bg-slate-900 pl-10 pr-4 py-2.5 text-xs text-white placeholder-slate-400 focus:border-[rgb(var(--secondary))] focus:ring-1 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                value={localSearchQuery}
                onChange={(e) => setLocalSearchQuery(e.target.value)}
              />
            </div>
            {localSearchQuery && filteredLots.length > 0 && (
              <div className="mt-2 max-h-40 overflow-y-auto rounded-lg border border-white/5 bg-slate-900 p-1 divide-y divide-white/5 z-10">
                {filteredLots.map(lot => (
                  <button
                    key={lot.id}
                    onClick={() => {
                      selectAndHighlightLot(lot);
                      setLocalSearchQuery('');
                    }}
                    className="w-full text-left px-3 py-2 text-xs text-slate-300 hover:bg-white/5 hover:text-white rounded-md transition-colors"
                    type="button"
                  >
                    <div className="font-semibold">{lot.name}</div>
                    <div className="text-[10px] text-slate-400">{lot.city}, {lot.state}</div>
                  </button>
                ))}
              </div>
            )}
            {localSearchQuery && filteredLots.length === 0 && (
              <div className="mt-2 text-center text-xs text-[rgb(var(--muted))] py-2">
                No matching parking lots found.
              </div>
            )}
          </Card>

          <AnimatePresence mode="wait">
            {selectedLot ? (
              <motion.div
                key={selectedLot.id}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 15 }}
                initial={{ opacity: 0, y: 15 }}
                transition={{ duration: 0.2 }}
                className="flex flex-col gap-6"
              >
                {/* Lot Header info */}
                <Card className="space-y-4 p-5">
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <h3 className="text-xl font-semibold text-white">{selectedLot.name}</h3>
                      <p className="mt-1.5 text-sm text-[rgb(var(--muted))]">{selectedLot.address}</p>
                    </div>
                    <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400 capitalize">{selectedLot.parking_type}</Badge>
                  </div>

                  <div className="grid grid-cols-2 gap-4 border-t border-[rgb(var(--border))] pt-4">
                    <div>
                      <div className="flex items-center gap-1.5 text-xs text-[rgb(var(--muted))]">
                        <IndianRupee className="h-3.5 w-3.5 text-emerald-400" /> Hourly Cost
                      </div>
                      <div className="mt-1 text-lg font-medium text-white">₹{(selectedLot.price_per_hour * 83).toFixed(0)}/hr</div>
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5 text-xs text-[rgb(var(--muted))]">
                        <Car className="h-3.5 w-3.5 text-indigo-400" /> Vacant Slots
                      </div>
                      <div className="mt-1 text-lg font-medium text-emerald-400">
                        {vacantCount} <span className="text-xs text-[rgb(var(--muted))]">/ {selectedLot.capacity}</span>
                      </div>
                    </div>
                  </div>

                  {/* Book Now Button */}
                  <button
                    onClick={handleBookNow}
                    disabled={booking || vacantCount === 0}
                    className="w-full mt-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 py-3 text-xs font-semibold text-white shadow-lg transition-all flex items-center justify-center gap-2 disabled:bg-emerald-950/20 disabled:text-emerald-500/50"
                  >
                    {booking ? (
                      <>
                        <Activity className="h-4 w-4 animate-spin" /> Processing booking...
                      </>
                    ) : vacantCount === 0 ? (
                      'Lot Full'
                    ) : (
                      <>
                        <Car className="h-4 w-4" /> BOOK NOW
                      </>
                    )}
                  </button>

                  {/* Detailed Specs */}
                  <div className="mt-4 grid grid-cols-2 gap-3 border-t border-[rgb(var(--border))] pt-4 text-xs text-slate-300 font-sans">
                    {selectedLot.district && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">District</span>
                        <div className="font-semibold text-white mt-0.5">{selectedLot.district}</div>
                      </div>
                    )}
                    {selectedLot.state && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">State / UT</span>
                        <div className="font-semibold text-white mt-0.5">{selectedLot.state}</div>
                      </div>
                    )}
                    {selectedLot.pin_code && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">PIN Code</span>
                        <div className="font-semibold text-white mt-0.5">{selectedLot.pin_code}</div>
                      </div>
                    )}
                    {selectedLot.covered_open && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">Structure</span>
                        <div className="font-semibold text-white mt-0.5">{selectedLot.covered_open}</div>
                      </div>
                    )}
                    {selectedLot.security_rating && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">Security Rating</span>
                        <div className="font-semibold text-amber-400 mt-0.5">⭐ {selectedLot.security_rating.toFixed(1)} / 5.0</div>
                      </div>
                    )}
                    {selectedLot.weather_compatibility && (
                      <div>
                        <span className="text-[rgb(var(--muted))] font-medium block">Weather Suitability</span>
                        <div className="font-semibold text-white mt-0.5">{selectedLot.weather_compatibility}</div>
                      </div>
                    )}
                    {selectedLot.popular_landmarks && (
                      <div className="col-span-2">
                        <span className="text-[rgb(var(--muted))] font-medium block">Nearby Landmarks</span>
                        <div className="font-semibold text-white mt-0.5 leading-normal">{selectedLot.popular_landmarks}</div>
                      </div>
                    )}
                  </div>
                </Card>

                {/* Routing & ETA Widget */}
                {userLocation && (
                  <Card className="p-5">
                    <div className="flex items-center justify-between border-b border-[rgb(var(--border))] pb-3.5">
                      <div className="flex items-center gap-2 font-medium text-white">
                        <Navigation className="h-4.5 w-4.5 text-sky-400" /> Route & Travel Time
                      </div>
                      {/* Travel Mode Toggle */}
                      <div className="flex gap-1 bg-slate-900 p-0.5 rounded-lg border border-[rgb(var(--border))]">
                        {['DRIVING', 'WALKING', 'BICYCLING'].map(mode => (
                          <button
                            key={mode}
                            onClick={() => setTravelMode(mode)}
                            className={`px-2 py-1 text-xs rounded-md transition-all ${
                              travelMode === mode 
                                ? 'bg-sky-500 text-white font-medium shadow-sm' 
                                : 'text-[rgb(var(--muted))] hover:text-white'
                            }`}
                          >
                            {mode.charAt(0)}
                          </button>
                        ))}
                      </div>
                    </div>

                    {loadingTraffic ? (
                      <div className="flex justify-center py-6 text-sm text-[rgb(var(--muted))]">
                        <Activity className="h-4 w-4 animate-spin mr-2" /> Calculating ETA...
                      </div>
                    ) : traffic ? (
                      <div className="mt-4 space-y-3.5">
                        <div className="flex justify-between items-end">
                          <div>
                            <div className="text-xs text-[rgb(var(--muted))]">Estimated ETA</div>
                            <div className="text-2xl font-bold text-sky-400 mt-1">
                              {Math.round(traffic.duration_s / 60)} mins
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="text-xs text-[rgb(var(--muted))]">Distance</div>
                            <div className="text-sm font-medium text-white mt-1">
                              {(traffic.distance_m / 1000).toFixed(1)} km
                            </div>
                          </div>
                        </div>

                        {/* Traffic congestion indicator */}
                        <div className="bg-slate-900 border border-[rgb(var(--border))] rounded-lg p-3">
                          <div className="flex justify-between text-xs mb-1.5">
                            <span className="text-[rgb(var(--muted))]">Road Congestion</span>
                            <span className="font-medium text-white">
                              {Math.round(traffic.traffic.road_congestion * 100)}%
                            </span>
                          </div>
                          <div className="w-full bg-slate-800 rounded-full h-1.5">
                            <div 
                              className={`h-1.5 rounded-full ${
                                traffic.traffic.road_congestion > 0.5 
                                  ? 'bg-red-500' 
                                  : traffic.traffic.road_congestion > 0.2 
                                  ? 'bg-amber-500' 
                                  : 'bg-emerald-500'
                              }`} 
                              style={{ width: `${traffic.traffic.road_congestion * 100}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    ) : (
                      <p className="mt-3.5 text-xs text-[rgb(var(--muted))] text-center">Share location to see route parameters.</p>
                    )}
                  </Card>
                )}

                {/* Weather Widget */}
                <Card className="p-5">
                  <h4 className="flex items-center gap-2 font-medium text-white border-b border-[rgb(var(--border))] pb-3.5">
                    <Cloud className="h-4.5 w-4.5 text-indigo-400" /> Current Local Weather
                  </h4>

                  {loadingWeather ? (
                    <div className="flex justify-center py-6 text-sm text-[rgb(var(--muted))]">
                      <Activity className="h-4 w-4 animate-spin mr-2" /> Querying weather...
                    </div>
                  ) : weather ? (
                    <div className="mt-4 grid grid-cols-2 gap-4">
                      <div className="flex items-center gap-3">
                        <div className="p-2 bg-indigo-950 border border-indigo-900 rounded-lg text-indigo-400">
                          {weather.rainfall > 0 ? <CloudRain className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
                        </div>
                        <div>
                          <div className="text-[10px] uppercase tracking-wider text-[rgb(var(--muted))]">Temperature</div>
                          <div className="text-base font-semibold text-white">{weather.temperature}°C</div>
                        </div>
                      </div>

                      <div className="flex items-center gap-3">
                        <div className="p-2 bg-indigo-950 border border-indigo-900 rounded-lg text-indigo-400">
                          <Wind className="h-5 w-5" />
                        </div>
                        <div>
                          <div className="text-[10px] uppercase tracking-wider text-[rgb(var(--muted))]">Wind Speed</div>
                          <div className="text-base font-semibold text-white">{weather.wind_speed.toFixed(0)} km/h</div>
                        </div>
                      </div>

                      <div className="col-span-2 flex justify-between bg-slate-900 border border-[rgb(var(--border))] rounded-lg p-2.5 text-xs text-white">
                        <span>Rainfall: {weather.rainfall.toFixed(1)} mm</span>
                        <span>Humidity: {weather.humidity}%</span>
                        <span className="capitalize font-medium text-indigo-400">{weather.weather_condition}</span>
                      </div>
                    </div>
                  ) : (
                    <p className="mt-3.5 text-xs text-[rgb(var(--muted))] text-center">No weather data retrieved.</p>
                  )}
                </Card>

                {/* Predict Spot Availability Button */}
                <Card className="p-5 border border-indigo-500/20 bg-gradient-to-br from-indigo-950/20 to-slate-950">
                  <button
                    onClick={handlePredictAvailability}
                    disabled={loadingPrediction || !weather}
                    className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-md transition-all hover:bg-indigo-500 disabled:bg-indigo-950/30 disabled:text-indigo-400/50"
                  >
                    {loadingPrediction ? (
                      <>
                        <Activity className="h-4 w-4 animate-spin" /> Calibrating AI Model...
                      </>
                    ) : (
                      <>
                        <Award className="h-4.5 w-4.5" /> Predict Spot Availability
                      </>
                    )}
                  </button>

                  {/* Render Prediction Results */}
                  {prediction && (
                    <motion.div
                      animate={{ opacity: 1, height: 'auto' }}
                      initial={{ opacity: 0, height: 0 }}
                      className="mt-4 border-t border-indigo-900/50 pt-4 space-y-4 overflow-hidden"
                    >
                      <div className="flex justify-between items-center bg-indigo-950/30 border border-indigo-900/40 p-3 rounded-lg">
                        <div>
                          <div className="text-xs text-[rgb(var(--muted))]">Occupancy Rate Forecast</div>
                          <div className="text-2xl font-bold text-white mt-1">
                            {Math.round(prediction.occupancy_rate * 100)}%
                          </div>
                        </div>
                        <Badge variant={prediction.risk_score === 'high' ? 'danger' : prediction.risk_score === 'medium' ? 'warning' : 'success'}>
                          {prediction.risk_score} risk
                        </Badge>
                      </div>

                      <div className="grid grid-cols-2 gap-3 text-xs">
                        <div className="bg-slate-900 p-2 border border-[rgb(var(--border))] rounded-lg">
                          <span className="text-[rgb(var(--muted))]">Confidence Score</span>
                          <div className="font-semibold text-white mt-1">
                            {Math.round(prediction.confidence_score * 100)}%
                          </div>
                        </div>
                        <div className="bg-slate-900 p-2 border border-[rgb(var(--border))] rounded-lg">
                          <span className="text-[rgb(var(--muted))]">Estimated Vacancies</span>
                          <div className="font-semibold text-emerald-400 mt-1">
                            {prediction.predicted_vacant_spots} spots
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </Card>
              </motion.div>
            ) : (
              <motion.div
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                initial={{ opacity: 0 }}
                className="flex flex-col items-center justify-center text-center p-8 h-full Card border border-[rgb(var(--border))] bg-slate-950/50 rounded-xl"
              >
                <div className="p-3 bg-amber-950/30 border border-amber-900/30 text-amber-500 rounded-full mb-4">
                  <MapPin className="h-6 w-6" />
                </div>
                <h4 className="text-base font-semibold text-white">No parking lot selected</h4>
                <p className="mt-2 text-xs text-[rgb(var(--muted))] max-w-[240px]">
                  Select any parking lot marker on the interactive map to view vacancies, check real-time traffic/weather, and predict spot availability.
                </p>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </AppLayout>
  );
}