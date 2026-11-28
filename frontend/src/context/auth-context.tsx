import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import api from '../services/api';

export type User = {
  id: number;
  full_name: string;
  email: string;
  role: 'user' | 'admin';
};

type AuthContextType = {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password?: string) => Promise<void>;
  register: (email: string, fullName: string, password?: string) => Promise<void>;
  logout: () => void;
  switchRole: (role: 'user' | 'admin') => void;
};

const DEFAULT_DEMO_USER: User = {
  id: 1,
  full_name: 'Alex Morgan',
  email: 'alex.morgan@example.com',
  role: 'user',
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('parkwise-token') || 'demo-token');
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('parkwise-user');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch {
        return DEFAULT_DEMO_USER;
      }
    }
    return DEFAULT_DEMO_USER;
  });
  const [loading, setLoading] = useState<boolean>(false);

  const login = async (email: string, password = 'password123') => {
    setLoading(true);
    try {
      const res = await api.post('/auth/login', { email, password });
      const authUser = res.data.user;
      const authToken = res.data.access_token;
      setUser(authUser);
      setToken(authToken);
      localStorage.setItem('parkwise-token', authToken);
      localStorage.setItem('parkwise-user', JSON.stringify(authUser));
    } catch {
      // Fallback demo login for offline presentation
      const role = email.includes('admin') ? 'admin' : 'user';
      const demoUser: User = {
        id: role === 'admin' ? 2 : 1,
        full_name: role === 'admin' ? 'System Administrator' : 'Alex Morgan',
        email,
        role,
      };
      setUser(demoUser);
      setToken('demo-jwt-token');
      localStorage.setItem('parkwise-token', 'demo-jwt-token');
      localStorage.setItem('parkwise-user', JSON.stringify(demoUser));
    } finally {
      setLoading(false);
    }
  };

  const register = async (email: string, fullName: string, password = 'password123') => {
    setLoading(true);
    try {
      const res = await api.post('/auth/register', { full_name: fullName, email, password });
      const authUser = res.data.user;
      const authToken = res.data.access_token;
      setUser(authUser);
      setToken(authToken);
      localStorage.setItem('parkwise-token', authToken);
      localStorage.setItem('parkwise-user', JSON.stringify(authUser));
    } catch {
      const demoUser: User = {
        id: 3,
        full_name: fullName || 'Registered User',
        email,
        role: 'user',
      };
      setUser(demoUser);
      setToken('demo-jwt-token');
      localStorage.setItem('parkwise-token', 'demo-jwt-token');
      localStorage.setItem('parkwise-user', JSON.stringify(demoUser));
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('parkwise-token');
    localStorage.removeItem('parkwise-user');
  };

  const switchRole = (newRole: 'user' | 'admin') => {
    if (newRole === 'admin') {
      const adminUser: User = {
        id: 2,
        full_name: 'System Administrator',
        email: 'admin@mits.ac.in',
        role: 'admin',
      };
      setUser(adminUser);
      localStorage.setItem('parkwise-user', JSON.stringify(adminUser));
    } else {
      const normalUser: User = {
        id: 1,
        full_name: 'Alex Morgan',
        email: 'alex.morgan@example.com',
        role: 'user',
      };
      setUser(normalUser);
      localStorage.setItem('parkwise-user', JSON.stringify(normalUser));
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
        switchRole,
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
