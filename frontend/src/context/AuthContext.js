import React, { createContext, useCallback, useMemo, useState } from 'react';


export const AuthContext = createContext();

export function isTokenValid(token) {
  if (!token) return false;
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    return typeof payload.exp === 'number' && payload.exp * 1000 > Date.now();
  } catch {
    return false;
  }
}

function initialToken() {
  const token = localStorage.getItem('auth_token');
  if (isTokenValid(token)) return token;
  localStorage.removeItem('auth_token');
  return null;
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(initialToken);

  const login = useCallback((newToken) => {
    if (!isTokenValid(newToken)) {
      throw new Error('Invalid authentication token');
    }
    localStorage.setItem('auth_token', newToken);
    setToken(newToken);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('auth_token');
    setToken(null);
  }, []);

  const value = useMemo(
    () => ({ token, isLoggedIn: isTokenValid(token), login, logout }),
    [token, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
