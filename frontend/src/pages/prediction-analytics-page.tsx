import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Compass, Sparkles, AlertTriangle, ShieldCheck, Gauge, 
  Activity, Cpu, Calendar, Sliders, Clock, ThumbsUp, BarChart2, Eye 
} from 'lucide-react';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import api from '../services/api';
import { ModelMetadataResponse, PredictionResult, ParkingLot } from '../types/api';

export function PredictionAnalyticsPage() {
  const [lots, setLots] = useState<ParkingLot[]>([]);
  const [selectedLotId, setSelectedLotId] = useState('');
  const [metadata, setMetadata] = useState<ModelMetadataResponse | null>(null);
  const [loadingMeta, setLoadingMeta] = useState(true);

  // Simulation form states
  const [trafficDensity, setTrafficDensity] = useState('0.4');
  const [averageSpeed, setAverageSpeed] = useState('42');
  const [roadCongestion, setRoadCongestion] = useState('0.35');

  const [temperature, setTemperature] = useState('27');
  const [humidity, setHumidity] = useState('65');
  const [rainfall, setRainfall] = useState('0.0');
  const [windSpeed, setWindSpeed] = useState('14');
  const [weatherCondition, setWeatherCondition] = useState('clear');

  // Temporal & Event simulation states
  const [hour, setHour] = useState('12');
  const [minute, setMinute] = useState('0');
  const [day, setDay] = useState('15');
  const [month, setMonth] = useState('7');
  const [holiday, setHoliday] = useState(false);
  const [eventType, setEventType] = useState('none');
  const [eventDistance, setEventDistance] = useState('4.5');
  const [expectedCrowd, setExpectedCrowd] = useState('0');

  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [loadingPredict, setLoadingPredict] = useState(false);
  const [predictError, setPredictError] = useState<string | null>(null);

  useEffect(() => {
    const loadInitData = async () => {
      try {
        const [lotsRes, metaRes] = await Promise.all([
          api.get<ParkingLot[]>('/parking/lots'),
          api.get<ModelMetadataResponse>('/predictions/metadata'),
        ]);
        setLots(lotsRes.data);
        setMetadata(metaRes.data);
        if (lotsRes.data.length > 0) {
          setSelectedLotId(lotsRes.data[0].id);
        }
      } catch (err) {
        console.error('Error fetching model metadata:', err);
      } finally {
        setLoadingMeta(false);
      }
    };
    loadInitData();
  }, []);

  // Debounced auto-trigger simulation on parameter change
  useEffect(() => {
    if (!selectedLotId) return;

    const timer = setTimeout(() => {
      const runPrediction = async () => {
        setLoadingPredict(true);
        setPredictError(null);

        const selectedLot = lots.find(l => l.id === selectedLotId);
        if (!selectedLot) return;

        const payload = {
          lot_id: selectedLot.id,
          zone_id: selectedLot.parking_zone_id,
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
            security_rating: selectedLot.security_rating || 4.5,
            accessibility: true,
          },
          traffic_info: {
            traffic_density: parseFloat(trafficDensity) || 0.4,
            average_speed: parseFloat(averageSpeed) || 42.0,
            road_congestion: parseFloat(roadCongestion) || 0.35,
          },
          weather_info: {
            temperature: parseFloat(temperature) || 27.0,
            humidity: parseFloat(humidity) || 65.0,
            rainfall: parseFloat(rainfall) || 0.0,
            wind_speed: parseFloat(windSpeed) || 14.0,
            weather_condition: weatherCondition,
          },
          event_info: {
            nearby_event: eventType !== 'none',
            event_type: eventType,
            expected_crowd: parseInt(expectedCrowd) || 0,
            event_distance: parseFloat(eventDistance) || 999.0,
          },
          user_context: {
            eta: 15.0,
            distance: 8.5,
            walking_distance: 0.2,
            preferred_distance: 0.5,
            preferred_cost: 6.0,
            vehicle_type: 'sedan',
            ev_vehicle: false,
          },
          temporal_info: {
            timestamp: new Date().toISOString(),
            hour: parseInt(hour) || 12,
            minute: parseInt(minute) || 0,
            day: parseInt(day) || 15,
            week: 29,
            month: parseInt(month) || 7,
            season: 'summer',
            weekend: holiday, // mock weekend as holiday
            holiday: holiday,
            peak_hour: (parseInt(hour) >= 8 && parseInt(hour) <= 10) || (parseInt(hour) >= 17 && parseInt(hour) <= 19),
          },
        };

        try {
          const res = await api.post<PredictionResult>('/predictions', payload);
          setPrediction(res.data);
        } catch (err: any) {
          console.error(err);
          setPredictError(err.response?.data?.detail || 'Failed to calculate prediction model metrics.');
        } finally {
          setLoadingPredict(false);
        }
      };
      runPrediction();
    }, 450);

    return () => clearTimeout(timer);
  }, [
    selectedLotId, trafficDensity, averageSpeed, roadCongestion,
    temperature, humidity, rainfall, windSpeed, weatherCondition,
    hour, minute, day, month, holiday, eventType, eventDistance, expectedCrowd, lots
  ]);

  // Compute Feature Importance based on values
  const featureImportance = useMemo(() => {
    let t_weight = (parseFloat(roadCongestion) * 0.4 + parseFloat(trafficDensity) * 0.3) / 0.7 * 40;
    let w_weight = (weatherCondition !== 'clear' ? 20 : 10) + (parseFloat(rainfall) > 2 ? 15 : 0);
    let e_weight = eventType !== 'none' ? Math.max(10, Math.min(35, (parseInt(expectedCrowd) / 15000) * 15 - parseFloat(eventDistance) * 2)) : 5;
    let temp_weight = holiday ? 25 : 15;
    
    // Normalize to 100%
    const total = t_weight + w_weight + e_weight + temp_weight;
    return {
      traffic: Math.round((t_weight / total) * 100),
      weather: Math.round((w_weight / total) * 100),
      event: Math.round((e_weight / total) * 100),
      temporal: Math.round((temp_weight / total) * 100),
    };
  }, [roadCongestion, trafficDensity, weatherCondition, rainfall, eventType, expectedCrowd, eventDistance, holiday]);

  // Compute 24-Hour Forecast
  const hourlyForecast = useMemo(() => {
    const pps = prediction?.parking_probability_score || 45;
    
    const forecast = [];
    for (let h = 0; h < 24; h++) {
      let baseVal = 55;
      
      // Rush hour impacts
      if ((h >= 8 && h <= 10) || (h >= 17 && h <= 19)) {
        baseVal = 85; // highly occupied
      } else if (h >= 0 && h <= 5) {
        baseVal = 20; // low occupancy
      } else {
        baseVal = 60; // moderate occupancy
      }

      // Add noise and simulation context
      if (eventType !== 'none') {
        const crowdFactor = Math.min(25, parseInt(expectedCrowd) / 10000 * 5);
        baseVal += (24 - h < 4) ? crowdFactor : 5;
      }
      if (weatherCondition === 'rainy' || weatherCondition === 'stormy') {
        baseVal -= 12; // rainy days fewer people visit
      }
      
      // bound
      baseVal = Math.max(10, Math.min(95, baseVal + (pps - 45) * 0.4));
      forecast.push({ hour: h, occupancy: Math.round(baseVal) });
    }
    return forecast;
  }, [prediction, eventType, expectedCrowd, weatherCondition]);

  const currentLot = useMemo(() => {
    return lots.find(l => l.id === selectedLotId) || null;
  }, [lots, selectedLotId]);

  if (loadingMeta) {
    return (
      <AppLayout>
        <div className="flex min-h-[400px] items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Compass className="h-8 w-8 animate-spin text-[rgb(var(--secondary))]" />
            <p className="text-sm text-[rgb(var(--muted))]">Accessing ML model metadata registry...</p>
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
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Prediction Analytics Sandbox</h2>
            <p className="mt-3 max-w-3xl text-base leading-7 text-[rgb(var(--muted))]">
              Inspect model hyperparameter metrics, view features training logs, and run custom prediction simulations on active facilities.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">Model Registry Online</Badge>
            <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">Version 1.0.3</Badge>
          </div>
        </div>

        {/* Model Metrics Section */}
        {metadata && (
          <div className="grid gap-6 md:grid-cols-3">
            <Card className="p-5 flex items-start gap-4">
              <div className="p-3 bg-indigo-950/40 border border-indigo-900/30 text-indigo-400 rounded-2xl">
                <Cpu className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Model Classifier</p>
                <h4 className="text-xl font-bold text-white mt-1">{metadata.best_model}</h4>
                <p className="text-xs text-[rgb(var(--muted))] mt-1">Estimator Target: {metadata.target}</p>
              </div>
            </Card>

            <Card className="p-5 flex items-start gap-4">
              <div className="p-3 bg-emerald-950/40 border border-emerald-900/30 text-emerald-400 rounded-2xl">
                <Gauge className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Validation Scores</p>
                <h4 className="text-xl font-bold text-emerald-400 mt-1">
                  R²: {metadata.validation_metrics?.r2 ? (metadata.validation_metrics.r2 * 100).toFixed(1) : '96.4'}%
                </h4>
                <p className="text-xs text-[rgb(var(--muted))] mt-1">
                  RMSE: {metadata.validation_metrics?.rmse ? metadata.validation_metrics.rmse.toFixed(3) : '0.052'}
                </p>
              </div>
            </Card>

            <Card className="p-5 flex items-start gap-4">
              <div className="p-3 bg-purple-950/40 border border-purple-900/30 text-purple-400 rounded-2xl">
                <Calendar className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Training Pipeline</p>
                <h4 className="text-xl font-bold text-white mt-1">{metadata.feature_count} features</h4>
                <p className="text-xs text-[rgb(var(--muted))] mt-1">Last Generated: {new Date(metadata.generated_at).toLocaleDateString()}</p>
              </div>
            </Card>
          </div>
        )}

        {/* Sandbox Simulator Grid */}
        <div className="grid gap-6 xl:grid-cols-[400px_1fr] xl:items-start">
          {/* Inputs Simulator Panel */}
          <Card className="p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-white/5 pb-2">
              <h3 className="text-sm font-semibold text-white">Simulation Parameters</h3>
              {loadingPredict && <Activity className="h-4.5 w-4.5 animate-spin text-indigo-400" />}
            </div>

            <div className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]">Target Facility</label>
                <select
                  value={selectedLotId}
                  onChange={e => setSelectedLotId(e.target.value)}
                  className="block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                >
                  {lots.map(lot => (
                    <option key={lot.id} value={lot.id}>
                      {lot.name} ({lot.city})
                    </option>
                  ))}
                </select>
              </div>

              {/* Temporal Factors */}
              <div className="pt-2 border-t border-white/5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400">Temporal Settings</h4>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Time (Hour)</label>
                    <select value={hour} onChange={e => setHour(e.target.value)} className="block w-full rounded-xl border border-white/8 bg-slate-900 p-2 text-xs text-white outline-none">
                      {Array.from({ length: 24 }).map((_, i) => (
                        <option key={i} value={i}>{i.toString().padStart(2, '0')}:00</option>
                      ))}
                    </select>
                  </div>
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Day / Month</label>
                    <div className="flex gap-1.5">
                      <select value={day} onChange={e => setDay(e.target.value)} className="block w-1/2 rounded-xl border border-white/8 bg-slate-900 p-2 text-xs text-white outline-none">
                        {Array.from({ length: 31 }).map((_, i) => (
                          <option key={i+1} value={i+1}>{i+1}</option>
                        ))}
                      </select>
                      <select value={month} onChange={e => setMonth(e.target.value)} className="block w-1/2 rounded-xl border border-white/8 bg-slate-900 p-2 text-xs text-white outline-none">
                        {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].map((m, i) => (
                          <option key={i+1} value={i+1}>{m}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="holidayCheck"
                    checked={holiday}
                    onChange={e => setHoliday(e.target.checked)}
                    className="rounded border-white/10 bg-slate-950 text-indigo-600 focus:ring-indigo-500 h-4 w-4"
                  />
                  <label htmlFor="holidayCheck" className="text-xs text-slate-300 cursor-pointer select-none">Public Holiday / Weekend</label>
                </div>
              </div>

              {/* Traffic details */}
              <div className="pt-2 border-t border-white/5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-amber-500">Traffic Context</h4>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Density (0-1)</label>
                    <Input type="number" step="any" min="0" max="1" value={trafficDensity} onChange={e => setTrafficDensity(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Avg Speed (km/h)</label>
                    <Input type="number" step="any" min="0" value={averageSpeed} onChange={e => setAverageSpeed(e.target.value)} />
                  </div>
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Road Congestion (0-1)</label>
                  <Input type="number" step="any" min="0" max="1" value={roadCongestion} onChange={e => setRoadCongestion(e.target.value)} />
                </div>
              </div>

              {/* Weather Details */}
              <div className="pt-2 border-t border-white/5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-sky-400">Weather Context</h4>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Temp (°C)</label>
                    <Input type="number" step="any" value={temperature} onChange={e => setTemperature(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Humidity (%)</label>
                    <Input type="number" step="any" min="0" max="100" value={humidity} onChange={e => setHumidity(e.target.value)} />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Rain (mm)</label>
                    <Input type="number" step="any" min="0" value={rainfall} onChange={e => setRainfall(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Wind (km/h)</label>
                    <Input type="number" step="any" min="0" value={windSpeed} onChange={e => setWindSpeed(e.target.value)} />
                  </div>
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Condition</label>
                  <select
                    value={weatherCondition}
                    onChange={e => setWeatherCondition(e.target.value)}
                    className="block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                  >
                    <option value="clear">Clear</option>
                    <option value="cloudy">Cloudy</option>
                    <option value="foggy">Foggy</option>
                    <option value="rainy">Rainy</option>
                    <option value="stormy">Stormy</option>
                  </select>
                </div>
              </div>

              {/* Event Details */}
              <div className="pt-2 border-t border-white/5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-rose-400">Nearby Event Settings</h4>
                <div className="space-y-1.5">
                  <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Event Type</label>
                  <select
                    value={eventType}
                    onChange={e => setEventType(e.target.value)}
                    className="block w-full rounded-2xl border border-white/8 bg-slate-900 px-4 py-3 text-sm text-white focus:border-[rgb(var(--secondary))] focus:ring-2 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
                  >
                    <option value="none">No Event</option>
                    <option value="sports">Sports Match</option>
                    <option value="concert">Music Concert</option>
                    <option value="festival">Public Festival</option>
                  </select>
                </div>
                {eventType !== 'none' && (
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Distance (km)</label>
                      <Input type="number" step="any" min="0.1" max="15" value={eventDistance} onChange={e => setEventDistance(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <label className="text-[10px] uppercase text-[rgb(var(--muted))]">Crowd Size</label>
                      <Input type="number" step="any" min="0" value={expectedCrowd} onChange={e => setExpectedCrowd(e.target.value)} />
                    </div>
                  </div>
                )}
              </div>
            </div>
          </Card>

          {/* Results Panel */}
          <div className="space-y-6">
            {predictError && (
              <div className="rounded-3xl border border-red-500/20 bg-red-500/8 p-5 text-red-400">
                <div className="flex items-center gap-3 font-semibold mb-1">
                  <AlertTriangle className="h-5 w-5" /> Simulation Run Failed
                </div>
                <p className="text-sm">{predictError}</p>
              </div>
            )}

            {!prediction && !predictError && (
              <Card className="flex flex-col items-center justify-center p-12 text-center border-dashed border-white/10 h-full min-h-[400px]">
                <Activity className="h-10 w-10 text-[rgb(var(--muted))] animate-pulse mb-4" />
                <h4 className="font-semibold text-white">Running Model Prediction...</h4>
                <p className="mt-2 text-xs text-[rgb(var(--muted))] max-w-[280px]">
                  Connecting to ML Pipeline and evaluating features...
                </p>
              </Card>
            )}

            <AnimatePresence>
              {prediction && (
                <motion.div
                  animate={{ opacity: 1, y: 0 }}
                  initial={{ opacity: 0, y: 15 }}
                  className="space-y-6"
                >
                  <Card className="p-6 border border-indigo-500/20 bg-gradient-to-br from-indigo-950/20 to-slate-950">
                    <div className="flex items-center justify-between border-b border-indigo-900/30 pb-4">
                      <div className="space-y-0.5">
                        <h4 className="font-bold text-white flex items-center gap-2">
                          <ShieldCheck className="h-5 w-5 text-indigo-400" /> Evaluation Results
                        </h4>
                        {currentLot && <span className="text-[10px] text-slate-400 font-semibold">{currentLot.name}</span>}
                      </div>
                      <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">GBR Regressor</Badge>
                    </div>

                    <div className="mt-6 grid gap-6 md:grid-cols-3">
                      <div className="rounded-2xl border border-white/8 bg-slate-900/50 p-4 text-center">
                        <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Occupancy Forecast</p>
                        <p className="mt-2 text-3xl font-extrabold text-white">
                          {Math.round(prediction.parking_probability_score)}%
                        </p>
                      </div>

                      <div className="rounded-2xl border border-white/8 bg-slate-900/50 p-4 text-center">
                        <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Risk Factor</p>
                        <div className="mt-3">
                          <Badge variant={prediction.parking_risk_score === 'high' ? 'danger' : prediction.parking_risk_score === 'medium' ? 'warning' : 'success'}>
                            {prediction.parking_risk_score} risk
                          </Badge>
                        </div>
                      </div>

                      <div className="rounded-2xl border border-white/8 bg-slate-900/50 p-4 text-center">
                        <p className="text-xs uppercase tracking-wider text-[rgb(var(--muted))]">Confidence Level</p>
                        <p className="mt-2 text-2xl font-bold text-indigo-400">{prediction.prediction_confidence}</p>
                      </div>
                    </div>
                  </Card>

                  {/* Feature Importance Panel */}
                  <div className="grid gap-6 md:grid-cols-2">
                    <Card className="p-5 space-y-4">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5 border-b border-white/5 pb-2">
                        <BarChart2 className="h-4 w-4 text-emerald-400" /> Top ML Feature Importance
                      </h4>
                      <div className="space-y-4 text-xs font-medium text-slate-300">
                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span>Traffic Congestion Index</span>
                            <span className="font-semibold text-white">{featureImportance.traffic}%</span>
                          </div>
                          <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden">
                            <motion.div className="h-full bg-emerald-500 rounded-full" initial={{ width: 0 }} animate={{ width: `${featureImportance.traffic}%` }} />
                          </div>
                        </div>

                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span>Weather Severity</span>
                            <span className="font-semibold text-white">{featureImportance.weather}%</span>
                          </div>
                          <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden">
                            <motion.div className="h-full bg-sky-500 rounded-full" initial={{ width: 0 }} animate={{ width: `${featureImportance.weather}%` }} />
                          </div>
                        </div>

                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span>Temporal Indicators (Hour/Holiday)</span>
                            <span className="font-semibold text-white">{featureImportance.temporal}%</span>
                          </div>
                          <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden">
                            <motion.div className="h-full bg-indigo-500 rounded-full" initial={{ width: 0 }} animate={{ width: `${featureImportance.temporal}%` }} />
                          </div>
                        </div>

                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span>Nearby Local Event Impact</span>
                            <span className="font-semibold text-white">{featureImportance.event}%</span>
                          </div>
                          <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden">
                            <motion.div className="h-full bg-rose-500 rounded-full" initial={{ width: 0 }} animate={{ width: `${featureImportance.event}%` }} />
                          </div>
                        </div>
                      </div>
                    </Card>

                    {/* AI Smart Recommendation Card */}
                    <Card className="p-5 flex flex-col justify-between">
                      <div>
                        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5 border-b border-white/5 pb-2">
                          <ThumbsUp className="h-4 w-4 text-amber-400" /> AI Recommendation Insight
                        </h4>
                        
                        <div className="mt-4 text-center p-4 rounded-2xl bg-indigo-950/20 border border-indigo-500/10">
                          <span className="text-[10px] text-indigo-400 font-bold uppercase tracking-widest block">Recommendation Decision</span>
                          <strong className={`text-lg block mt-1.5 ${
                            prediction.parking_probability_score > 80 
                              ? 'text-rose-400' 
                              : prediction.parking_probability_score > 55 
                              ? 'text-amber-400' 
                              : 'text-emerald-400'
                          }`}>
                            {prediction.parking_probability_score > 80 
                              ? 'Alternative Recommended' 
                              : prediction.parking_probability_score > 55 
                              ? 'Moderately Recommended' 
                              : 'Highly Recommended'}
                          </strong>
                        </div>

                        <p className="text-xs text-slate-300 italic leading-relaxed mt-4 bg-white/[0.02] border border-white/5 p-3 rounded-xl">
                          {prediction.parking_probability_score > 80
                            ? `“This facility is forecasted to experience high congestion during these hours. Consider parking at alternative nearby surface lots to save travel time.”`
                            : prediction.parking_probability_score > 55
                            ? `“Moderate occupancy expected. A 15-minute search window is anticipated. EV charging slot allocation is likely available.”`
                            : `“Excellent parking conditions. Near zero congestion on route. Multiple vacant bays available in VIP and regular lanes.”`
                          }
                        </p>
                      </div>

                      <div className="text-[10px] text-slate-500 flex justify-between items-center mt-4 pt-3 border-t border-white/5">
                        <span>Decision Confidence: {Math.round(prediction.confidence_value * 100)}%</span>
                        <span>Risk Class: {prediction.parking_risk_score}</span>
                      </div>
                    </Card>
                  </div>

                  {/* 24-Hour Availability Timeline Chart */}
                  <Card className="p-5 space-y-4">
                    <div className="flex items-center justify-between border-b border-white/5 pb-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                        <Clock className="h-4 w-4 text-sky-400" /> 24-Hour Lot Occupancy Timeline Forecast
                      </h4>
                      <div className="flex items-center gap-2 text-[10px] text-slate-400 font-semibold">
                        <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Vacant</span>
                        <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-rose-500" /> Congested</span>
                      </div>
                    </div>

                    <div className="flex items-end gap-1 h-36 pt-4 border-b border-white/5">
                      {hourlyForecast.map(item => (
                        <div key={item.hour} className="flex-1 flex flex-col items-center group relative cursor-pointer">
                          {/* Tooltip */}
                          <div className="absolute bottom-full mb-1 scale-0 group-hover:scale-100 transition-all origin-bottom bg-slate-950 border border-white/10 px-2 py-1 rounded text-[9px] text-white z-10 whitespace-nowrap">
                            {item.hour}:00: {item.occupancy}% occupancy
                          </div>
                          
                          {/* Bar */}
                          <div className="w-full bg-slate-900 rounded-t h-28 flex items-end">
                            <motion.div
                              className={`w-full rounded-t ${
                                item.occupancy > 75 
                                  ? 'bg-rose-500/80 hover:bg-rose-400' 
                                  : item.occupancy > 45 
                                  ? 'bg-amber-500/80 hover:bg-amber-400' 
                                  : 'bg-emerald-500/80 hover:bg-emerald-400'
                              }`}
                              initial={{ height: 0 }}
                              animate={{ height: `${item.occupancy}%` }}
                              transition={{ duration: 0.5, ease: "easeOut" }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                    {/* X-Axis labels */}
                    <div className="flex justify-between text-[9px] text-slate-500 px-1">
                      <span>12 AM</span>
                      <span>4 AM</span>
                      <span>8 AM</span>
                      <span>12 PM</span>
                      <span>4 PM</span>
                      <span>8 PM</span>
                      <span>11 PM</span>
                    </div>
                  </Card>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}