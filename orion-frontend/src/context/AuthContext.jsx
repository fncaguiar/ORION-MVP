import { createContext, useContext, useState, useCallback } from 'react';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => localStorage.getItem('orion_user') || '');
  const [token, setToken] = useState(() => localStorage.getItem('orion_token') || '');

  const login = useCallback((username, authToken = '') => {
    localStorage.setItem('orion_user', username);
    if (authToken) localStorage.setItem('orion_token', authToken);
    setUser(username);
    if (authToken) setToken(authToken);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('orion_user');
    localStorage.removeItem('orion_token');
    setUser('');
    setToken('');
  }, []);

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
