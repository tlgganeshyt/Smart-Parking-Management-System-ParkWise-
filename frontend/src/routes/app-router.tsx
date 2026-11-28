import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { DashboardPage } from '../pages/dashboard-page';
import { VehiclesPage } from '../pages/vehicles-page';
import { FindParkingPage } from '../pages/find-parking-page';
import { ReachabilityPage } from '../pages/reachability-page';
import { NavigationPage } from '../pages/navigation-page';
import { BookingsPage } from '../pages/bookings-page';
import { AdminPage } from '../pages/admin-page';
import { ProfilePage } from '../pages/profile-page';

export function AppRouter() {
  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Routes>
        <Route element={<DashboardPage />} path="/" />
        <Route element={<DashboardPage />} path="/dashboard" />
        <Route element={<VehiclesPage />} path="/vehicles" />
        <Route element={<FindParkingPage />} path="/find-parking" />
        <Route element={<ReachabilityPage />} path="/reachability" />
        <Route element={<NavigationPage />} path="/navigation" />
        <Route element={<BookingsPage />} path="/bookings" />
        <Route element={<AdminPage />} path="/admin" />
        <Route element={<ProfilePage />} path="/profile" />

        {/* Backward compatibility redirects */}
        <Route element={<Navigate replace to="/find-parking" />} path="/smart-recommendation" />
        <Route element={<Navigate replace to="/find-parking" />} path="/live-parking" />
        <Route element={<Navigate replace to="/navigation" />} path="/parking-map" />
        <Route element={<Navigate replace to="/bookings" />} path="/parking-history" />
        <Route element={<Navigate replace to="/dashboard" />} path="*" />
      </Routes>
    </BrowserRouter>
  );
}
