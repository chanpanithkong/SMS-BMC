"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { GraduationCap, Lock, ShieldCheck } from "lucide-react";
import { apiFetch, setTokens } from "@/lib/api";
import { useAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { Button, Input } from "@/components/ui";
import { tr } from "@/lib/i18n";

const DEMO_ROLES = [
  { label: "Director", user: "director" },
  { label: "SysAdmin", user: "sysadmin" },
  { label: "Academic", user: "acadadmin" },
  { label: "Registrar", user: "registrar" },
  { label: "Accountant", user: "accountant" },
  { label: "Teacher", user: "teacher" },
  { label: "HR", user: "hr" },
];

export default function LoginPage() {
  const router = useRouter();
  const { refreshUser } = useAuth();
  const [username, setUsername] = useState("director");
  const [password, setPassword] = useState("Password123!");
  const [totp, setTotp] = useState("");
  const [needMfa, setNeedMfa] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<{ mfa_required?: boolean; access_token?: string; refresh_token?: string }>(
        "/api/v1/auth/login",
        {
          method: "POST",
          body: JSON.stringify({ username, password, totp_code: totp || undefined }),
        }
      );
      if (res.mfa_required) {
        setNeedMfa(true);
        return;
      }
      if (res.access_token) {
        setTokens(res.access_token, res.refresh_token);
        await refreshUser();
        router.replace("/dashboard");
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-bg p-4">
      <div className="w-full max-w-md rounded-2xl border border-border bg-card p-6 shadow-xl space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary text-primary-fg">
              <GraduationCap className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-fg">SMS-BMC</h1>
              <p className="text-xs text-fg-muted khmer-safe">{tr("Staff Administration Console")}</p>
            </div>
          </div>
          <LanguageSwitcher />
        </div>

        <form onSubmit={onSubmit} className="space-y-3.5">
          <div>
            <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Username")}</label>
            <Input value={username} onChange={(e) => setUsername(e.target.value)} placeholder={tr("Enter username")} required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Password")}</label>
            <Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder={tr("Enter password")} required />
          </div>
          {needMfa && (
            <div>
              <label className="mb-1 flex items-center gap-1 text-xs font-medium text-primary">
                <ShieldCheck className="h-3.5 w-3.5" />
                {tr("Authenticator Code (TOTP)")}
              </label>
              <Input value={totp} onChange={(e) => setTotp(e.target.value)} placeholder={tr("6-digit code")} required />
            </div>
          )}
          {error && (
            <div className="rounded-xl border border-danger/25 bg-danger-soft px-3 py-2 text-xs text-danger">
              {error}
            </div>
          )}
          <Button type="submit" disabled={busy} className="w-full">
            <Lock className="h-4 w-4" />
            {busy ? tr("Signing in...") : tr("Sign In")}
          </Button>
        </form>

        <div className="border-t border-border pt-3.5">
          <p className="mb-2 text-[11px] font-medium text-fg-muted">{tr("Demo Staff Accounts")} (Password123!):</p>
          <div className="flex flex-wrap gap-1.5">
            {DEMO_ROLES.map((d) => (
              <button
                key={d.user}
                type="button"
                onClick={() => {
                  setUsername(d.user);
                  setPassword("Password123!");
                }}
                className="rounded-lg border border-border bg-card-muted px-2 py-1 text-[11px] font-medium text-fg hover:border-primary/50"
              >
                {tr(d.label)}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
