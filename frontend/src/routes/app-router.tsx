import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { DashboardPage } from '../pages/dashboard-page';
import { FavoritesPage } from '../pages/favorites-page';
import { LandingPage } from '../pages/landing-page';
import { LiveParkingPage } from '../pages/live-parking-page';
import { NotFoundPage } from '../pages/not-found-page';
import { ParkingHistoryPage } from '../pages/parking-history-page';
import { ParkingMapPage } from '../pages/parking-map-page';
import { PredictionAnalyticsPage } from '../pages/prediction-analytics-page';
import { ProfilePage } from '../pages/profile-page';
import { SettingsPage } from '../pages/settings-page';
import { SmartRecommendationPage } from '../pages/smart-recommendation-page';
import { CityDigitalTwinPage } from '../pages/city-digital-twin-page';

export function AppRouter() {
  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Routes>
        <Route element={<LandingPage />} path="/" />
        <Route element={<DashboardPage />} path="/dashboard" />
        <Route element={<LiveParkingPage />} path="/live-parking" />
        <Route element={<SmartRecommendationPage />} path="/smart-recommendation" />
        <Route element={<ParkingMapPage />} path="/parking-map" />
        <Route element={<PredictionAnalyticsPage />} path="/prediction-analytics" />
        <Route element={<CityDigitalTwinPage />} path="/city-digital-twin" />
        <Route element={<ParkingHistoryPage />} path="/parking-history" />
        <Route element={<FavoritesPage />} path="/favorites" />
        <Route element={<ProfilePage />} path="/profile" />
        <Route element={<SettingsPage />} path="/settings" />
        <Route element={<Navigate replace to="/" />} path="/landing" />
        <Route element={<NotFoundPage />} path="*" />
      </Routes>
    </BrowserRouter>
  );
}