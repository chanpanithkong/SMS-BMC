"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { apiFetch, clearTokens, getToken } from "@/lib/api";
import { Locale, getLocale } from "@/lib/i18n";

export interface AuthUser {
  id: string;
  username: string;
  display_name: string;
  email?: string;
  phone?: string;
  roles: string[];
  permissions: string[];
  default_scope: string;
  preferred_language: string;
  mfa_enabled: boolean;
  school: { id: string; code: string; name_en: string; name_km?: string };
}

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  locale: Locale;
  can: (perm: string) => boolean;
  refreshUser: () => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  locale: "en",
  can: () => false,
  refreshUser: async () => {},
  logout: async () => {},
});

const STAFF_ROLES = new Set(["SYSADMIN", "DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "ACCOUNTANT", "HR"]);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [locale, setLocaleState] = useState<Locale>("en");
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    setLocaleState(getLocale());
    const handler = (e: Event) => {
      const ce = e as CustomEvent<Locale>;
      setLocaleState(ce.detail);
    };
    window.addEventListener("sms-locale-change", handler);
    return () => window.removeEventListener("sms-locale-change", handler);
  }, []);

  const refreshUser = useCallback(async () => {
    const tok = getToken();
    if (!tok) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiFetch<AuthUser>("/api/v1/auth/me");
      const isStaff = me.roles.some((r) => STAFF_ROLES.has(r));
      if (!isStaff) {
        clearTokens();
        setUser(null);
      } else {
        setUser(me);
      }
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  useEffect(() => {
    if (!loading && !user && pathname !== "/login") {
      router.replace("/login");
    }
  }, [loading, user, pathname, router]);

  const can = useCallback(
    (perm: string) => {
      if (!user) return false;
      return user.permissions.includes(perm) || user.roles.includes("DIRECTOR");
    },
    [user]
  );

  const logout = useCallback(async () => {
    try {
      await apiFetch("/api/v1/auth/logout", { method: "POST" });
    } catch {
      // ignore
    }
    clearTokens();
    setUser(null);
    router.replace("/login");
  }, [router]);

  return (
    <AuthContext.Provider value={{ user, loading, locale, can, refreshUser, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
