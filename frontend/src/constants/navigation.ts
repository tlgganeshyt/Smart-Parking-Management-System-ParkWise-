import {
  BarChart3,
  BookMarked,
  Building,
  CarFront,
  Gauge,
  Heart,
  Home,
  MapPinned,
  MessageSquareMore,
  Settings,
  User,
} from 'lucide-react';

export type NavigationItem = {
  label: string;
  path: string;
  icon: typeof Home;
  hidden?: boolean;
};

export const sidebarNavigation: NavigationItem[] = [
  { label: 'Dashboard', path: '/dashboard', icon: Home },
  { label: 'Live Parking', path: '/live-parking', icon: CarFront },
  { label: 'Smart Recommendation', path: '/smart-recommendation', icon: MessageSquareMore },
  { label: 'Parking Map', path: '/parking-map', icon: MapPinned },
  { label: 'Prediction Analytics', path: '/prediction-analytics', icon: BarChart3 },
  { label: 'City Digital Twin', path: '/city-digital-twin', icon: Building },
  { label: 'Parking History', path: '/parking-history', icon: BookMarked },
  { label: 'Favorites', path: '/favorites', icon: Heart },
  { label: 'Profile', path: '/profile', icon: User },
  { label: 'Settings', path: '/settings', icon: Settings },
  { label: 'Admin', path: '/admin', icon: Gauge, hidden: true },
];