import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, post, tokenStore, type User } from "./api";

type AuthCtx = {
  user: User | null;
  ready: boolean;
  login: (email: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
};

const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);

  const refresh = useCallback(async () => {
    if (!tokenStore.get()) { setUser(null); setReady(true); return; }
    try { setUser(await api<User>("/api/auth/me")); } catch { tokenStore.clear(); setUser(null); }
    setReady(true);
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  const login = async (email: string, password: string) => {
    const res = await post<{ access_token: string; user: User }>("/api/auth/login", { email, password });
    tokenStore.set(res.access_token);
    setUser(res.user);
    return res.user;
  };
  const logout = async () => {
    try { await post("/api/auth/logout"); } catch { /* token may be expired */ }
    tokenStore.clear();
    setUser(null);
  };
  return <Ctx.Provider value={{ user, ready, login, logout, refresh }}>{children}</Ctx.Provider>;
}

export function useAuth(): AuthCtx {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useAuth outside provider");
  return ctx;
}
