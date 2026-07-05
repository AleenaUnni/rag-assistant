import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { authApi } from '../api/auth';

interface AuthState {
  token: string;
  userId: string;
  email: string;
  displayName: string;
}

interface AuthContextType {
  user: AuthState | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string, displayName?: string) => Promise<void>;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthState | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      authApi.me()
        .then((u) => {
          setUser({
            token,
            userId: u.id,
            email: u.email,
            displayName: u.display_name,
          });
        })
        .catch(() => {
          localStorage.removeItem('token');
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    const res = await authApi.login({ email, password });
    localStorage.setItem('token', res.access_token);
    setUser({
      token: res.access_token,
      userId: res.user_id,
      email: res.email,
      displayName: res.display_name,
    });
  };

  const signup = async (email: string, password: string, displayName?: string) => {
    const res = await authApi.signup({ email, password, display_name: displayName });
    localStorage.setItem('token', res.access_token);
    setUser({
      token: res.access_token,
      userId: res.user_id,
      email: res.email,
      displayName: res.display_name,
    });
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, signup, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
