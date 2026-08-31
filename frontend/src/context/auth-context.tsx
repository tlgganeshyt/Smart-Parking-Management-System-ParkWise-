import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import api from '../services/api';
import { User, UserPreference } from '../types/api';

type AuthContextType = {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, fullName: string, password: string) => Promise<void>;
  logout: () => void;
  updatePreferences: (prefs: Partial<UserPreference>) => Promise<void>;
  refreshUser: () => Promise<void>;
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('parksense-token'));
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const fetchProfile = async (authToken: string) => {
    try {
      const res = await api.get<User>('/users/me', {
        headers: {
          Authorization: `Bearer ${authToken}`,
        },
      });
      setUser(res.data);
    } catch (err) {
      console.error('Error fetching user profile:', err);
      logout();
    }
  };

  useEffect(() => {
    const initAuth = async () => {
      if (token) {
        await fetchProfile(token);
      }
      setLoading(false);
    };

    initAuth();

    // Listen to token expiration custom event from Axios interceptor
    const handleAuthExpired = () => {
      setToken(null);
      setUser(null);
      localStorage.removeItem('parksense-token');
    };
    window.addEventListener('auth-expired', handleAuthExpired);

    return () => {
      window.removeEventListener('auth-expired', handleAuthExpired);
    };
  }, [token]);

  const login = async (email: string, password: string) => {
    setLoading(true);
    try {
      const formData = new URLSearchParams();
      formData.append('username', email);
      formData.append('password', password);

      const res = await api.post<{ access_token: string }>('/auth/token', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      });

      const accessToken = res.data.access_token;
      localStorage.setItem('parksense-token', accessToken);
      setToken(accessToken);
      await fetchProfile(accessToken);
    } catch (err) {
      localStorage.removeItem('parksense-token');
      setToken(null);
      setUser(null);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const register = async (email: string, fullName: string, password: string) => {
    setLoading(true);
    try {
      await api.post('/auth/register', {
        email,
        full_name: fullName,
        password,
      });
      // Automatically log in after registration
      await login(email, password);
    } catch (err) {
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('parksense-token');
    setToken(null);
    setUser(null);
  };

  const updatePreferences = async (prefs: Partial<UserPreference>) => {
    try {
      const res = await api.put<UserPreference>('/users/me/preferences', prefs);
      if (user) {
        setUser({
          ...user,
          preference: res.data,
        });
      }
    } catch (err) {
      console.error('Failed to update preferences:', err);
      throw err;
    }
  };

  const refreshUser = async () => {
    if (token) {
      await fetchProfile(token);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        loading,
        login,
        register,
        logout,
        updatePreferences,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
