"use client";

import * as React from "react";

interface User {
  role: "admin" | "reviewer";
  email: string;
}

interface AuthContextType {
  token: string | null;
  user: User | null;
  login: (token: string, user: User) => void;
  logout: () => void;
}

const AuthContext = React.createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setToken] = React.useState<string | null>(null);
  const [user, setUser] = React.useState<User | null>(null);

  // Initialize from localStorage so state survives refresh/incognito session
  React.useEffect(() => {
    try {
      const storedToken = localStorage.getItem("token");
      const storedRole = localStorage.getItem("role");
      const storedEmail = localStorage.getItem("email");
      if (storedToken && storedRole) {
        setToken(storedToken);
        setUser({ role: storedRole as User["role"], email: storedEmail || "" });
      }
    } catch (e) {
      // ignore (e.g., SSR)
    }
  }, []);

  const login = React.useCallback((newToken: string, newUser: User) => {
    setToken(newToken);
    setUser(newUser);
    try {
      localStorage.setItem("token", newToken);
      localStorage.setItem("role", newUser.role);
      localStorage.setItem("email", newUser.email);
    } catch (e) {}
  }, []);

  const logout = React.useCallback(() => {
    setToken(null);
    setUser(null);
    try {
      localStorage.removeItem("token");
      localStorage.removeItem("role");
      localStorage.removeItem("email");
    } catch (e) {}
  }, []);

  const value = React.useMemo(() => ({ token, user, login, logout }), [token, user, login, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = React.useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}