"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Lock } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { setWebTokens, webFetch } from "@/lib/api";
import { getLocale, Locale, tr } from "@/lib/i18n";

export default function PortalLoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("guardian");
  const [password, setPassword] = useState("Password123!");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [locale, setLocale] = useState<Locale>("en");

  useEffect(() => {
    setLocale(getLocale());
    const h = (e: Event) => setLocale((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", h);
    return () => window.removeEventListener("sms-web-locale-change", h);
  }, []);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await webFetch<{ access_token: string; refresh_token: string }>("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
      });
      setWebTokens(res.access_token, res.refresh_token);
      router.replace("/portal");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <PortalShell>
      <div className="mx-auto max-w-md rounded-2xl border border-border bg-card p-6 shadow-xs space-y-5">
        <div>
          <h1 className="text-lg font-bold text-fg khmer-safe">{tr("Parent & Student Portal Sign In", locale)}</h1>
          <p className="text-xs text-fg-muted khmer-safe">{tr("Access attendance, published report cards, and fee statements.", locale)}</p>
        </div>

        <form onSubmit={onSubmit} className="space-y-3 text-sm">
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder={tr("Username", locale)} required className="h-9 w-full rounded-lg border border-border bg-bg px-3" />
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder={tr("Password", locale)} required className="h-9 w-full rounded-lg border border-border bg-bg px-3" />
          {error && <div className="rounded-xl border border-danger/25 bg-danger-soft p-2.5 text-xs text-danger">{error}</div>}
          <button type="submit" disabled={busy} className="inline-flex h-10 w-full items-center justify-center gap-2 rounded-xl bg-primary text-sm font-semibold text-primary-fg">
            <Lock className="h-4 w-4" />
            {busy ? tr("Signing in...", locale) : tr("Sign In", locale)}
          </button>
        </form>

        <div className="border-t border-border pt-3 flex gap-2 text-xs">
          <button type="button" onClick={() => { setUsername("guardian"); setPassword("Password123!"); }} className="rounded-lg border border-border bg-card-muted px-2.5 py-1 hover:border-primary/50">
            {tr("Demo Parent", locale)} (guardian)
          </button>
          <button type="button" onClick={() => { setUsername("student"); setPassword("Password123!"); }} className="rounded-lg border border-border bg-card-muted px-2.5 py-1 hover:border-primary/50">
            {tr("Demo Student", locale)} (student)
          </button>
        </div>
      </div>
    </PortalShell>
  );
}
