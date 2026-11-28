import {
  Car,
  CheckCircle2,
  GitFork,
  GraduationCap,
  LayoutDashboard,
  Navigation as NavigationIcon,
  Search,
  ShieldCheck,
  User,
} from 'lucide-react';

export type NavigationItem = {
  label: string;
  path: string;
  icon: any;
  badge?: string;
  hidden?: boolean;
};

export const sidebarNavigation: NavigationItem[] = [
  { label: 'Overview', path: '/dashboard', icon: LayoutDashboard },
  { label: 'My Vehicles', path: '/vehicles', icon: Car },
  { label: 'Find Parking', path: '/find-parking', icon: Search },
  { label: 'Reachability (BFS)', path: '/reachability', icon: GitFork, badge: 'AI' },
  { label: 'Navigation (A*)', path: '/navigation', icon: NavigationIcon, badge: 'A*' },
  { label: 'My Bookings', path: '/bookings', icon: CheckCircle2 },
  { label: 'Admin Dashboard', path: '/admin', icon: ShieldCheck },
  { label: 'Project Info', path: '/profile', icon: GraduationCap },
];
