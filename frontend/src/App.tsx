import { ThemeProvider } from './context/theme-context';
import { AuthProvider } from './context/auth-context';
import { GoogleMapsProvider } from './context/google-maps-context';
import { NotificationProvider } from './context/notification-context';
import { AppRouter } from './routes/app-router';

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <GoogleMapsProvider>
          <NotificationProvider>
            <AppRouter />
          </NotificationProvider>
        </GoogleMapsProvider>
      </AuthProvider>
    </ThemeProvider>
  );
}