"use client";

import React, { useEffect, useState } from "react";
import { KeyRound, ShieldCheck, Trash2, UserCircle } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Badge, Button, Input, PageHeader, Section, Th } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function AccountPage() {
  const { user, refreshUser } = useAuth();
  const [sessions, setSessions] = useState<{ id: string; created_at: string; ip_address?: string; revoked_at?: string | null; is_current: boolean }[]>([]);
  const [curPw, setCurPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [pwMsg, setPwMsg] = useState("");
  const [mfaSecret, setMfaSecret] = useState("");
  const [mfaCode, setMfaCode] = useState("");
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>([]);

  const loadSessions = () => {
    apiFetch<typeof sessions>("/api/v1/auth/sessions").then(setSessions).catch(() => {});
  };

  useEffect(() => {
    if (user) loadSessions();
  }, [user]);

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwMsg("");
    try {
      await apiFetch("/api/v1/auth/password/change", {
        method: "POST",
        body: JSON.stringify({ current_password: curPw, new_password: newPw }),
      });
      setCurPw("");
      setNewPw("");
      setPwMsg(tr("Password updated and other sessions revoked"));
      loadSessions();
    } catch (err: unknown) {
      setPwMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  const enrollMfa = async () => {
    const res = await apiFetch<{ secret: string }>("/api/v1/auth/mfa/enrol", { method: "POST" });
    setMfaSecret(res.secret);
  };

  const verifyMfa = async () => {
    const res = await apiFetch<{ recovery_codes: string[] }>("/api/v1/auth/mfa/verify", {
      method: "POST",
      body: JSON.stringify({ totp_code: mfaCode }),
    });
    setRecoveryCodes(res.recovery_codes);
    setMfaSecret("");
    setMfaCode("");
    await refreshUser();
  };

  const disableMfa = async () => {
    await apiFetch("/api/v1/auth/mfa/disable", { method: "POST" });
    await refreshUser();
  };

  const revokeSession = async (id: string) => {
    await apiFetch(`/api/v1/auth/sessions/${id}`, { method: "DELETE" });
    loadSessions();
  };

  return (
    <AppShell>
      <PageHeader
        icon={<UserCircle className="h-5 w-5" />}
        title="My Account & Security"
        subtitle="Manage your password, TOTP two-factor authentication, and active sign-in sessions"
      />

      <div className="grid gap-5 lg:grid-cols-2">
        <Section title="Identity & Password" description="Update your password (minimum 8 characters, upper/lower/digit)">
          <div className="mb-4 rounded-xl border border-border bg-card-muted/40 p-3 text-xs space-y-1">
            <div><span className="text-fg-muted">{tr("Name")}:</span> <strong>{user?.display_name}</strong></div>
            <div><span className="text-fg-muted">{tr("Username")}:</span> <span className="font-mono">{user?.username}</span></div>
            <div><span className="text-fg-muted">{tr("Roles")}:</span> {user?.roles.join(", ")}</div>
          </div>
          <form onSubmit={changePassword} className="space-y-3">
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Current Password")}</label>
              <Input type="password" value={curPw} onChange={(e) => setCurPw(e.target.value)} required />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("New Password")}</label>
              <Input type="password" value={newPw} onChange={(e) => setNewPw(e.target.value)} required />
            </div>
            {pwMsg && <p className="text-xs font-medium text-primary">{pwMsg}</p>}
            <Button type="submit">
              <KeyRound className="h-4 w-4" />
              {tr("Update Password")}
            </Button>
          </form>
        </Section>

        <Section title="Two-Factor Authentication (TOTP)" description="Protect privileged staff accounts with an authenticator app">
          <div className="space-y-3">
            <div className="flex items-center justify-between rounded-xl border border-border bg-card-muted/40 p-3">
              <div className="flex items-center gap-2 text-xs font-semibold">
                <ShieldCheck className="h-4 w-4 text-primary" />
                {tr("Authenticator Status")}
              </div>
              <Badge dot tone={user?.mfa_enabled ? "success" : "warning"}>
                {user?.mfa_enabled ? "Enabled" : "Not Enabled"}
              </Badge>
            </div>

            {!user?.mfa_enabled && !mfaSecret && (
              <Button onClick={enrollMfa}>{tr("Set Up Authenticator")}</Button>
            )}
            {user?.mfa_enabled && (
              <Button variant="danger" onClick={disableMfa}>{tr("Disable 2FA")}</Button>
            )}

            {mfaSecret && (
              <div className="space-y-2.5 rounded-xl border border-border p-3 text-xs">
                <p className="text-fg-muted">{tr("Add this secret to Google Authenticator / Authy:")}</p>
                <div className="rounded-lg bg-card-muted p-2 font-mono font-bold tracking-wider">{mfaSecret}</div>
                <div className="flex gap-2">
                  <Input value={mfaCode} onChange={(e) => setMfaCode(e.target.value)} placeholder={tr("6-digit code")} />
                  <Button onClick={verifyMfa}>{tr("Verify")}</Button>
                </div>
              </div>
            )}

            {recoveryCodes.length > 0 && (
              <div className="rounded-xl border border-warning/30 bg-warning-soft p-3 text-xs">
                <p className="font-semibold text-warning mb-1">{tr("Save these recovery codes once:")}</p>
                <div className="grid grid-cols-2 gap-1 font-mono">{recoveryCodes.map((c) => <span key={c}>{c}</span>)}</div>
              </div>
            )}
          </div>
        </Section>

        <div className="lg:col-span-2">
          <Section title="Active Sessions & Login Audit" description="Revoke any unrecognized device session immediately" flush>
            <table className="w-full text-xs">
              <thead className="border-b border-border bg-card-muted/50">
                <tr>
                  <Th>Created</Th>
                  <Th>IP Address</Th>
                  <Th>Status</Th>
                  <Th align="right">Action</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {sessions.map((s) => (
                  <tr key={s.id}>
                    <td className="px-3.5 py-2.5 font-mono tabular-nums">{s.created_at.slice(0, 19).replace("T", " ")}</td>
                    <td className="px-3.5 py-2.5 font-mono">{s.ip_address || "127.0.0.1"}</td>
                    <td className="px-3.5 py-2.5">
                      <Badge dot tone={s.revoked_at ? "danger" : "success"}>
                        {s.revoked_at ? "Revoked" : s.is_current ? "Current Session" : "Active"}
                      </Badge>
                    </td>
                    <td className="px-3.5 py-2.5 text-right">
                      {!s.revoked_at && !s.is_current && (
                        <Button variant="ghost" className="h-7 px-2 text-xs text-danger" onClick={() => revokeSession(s.id)}>
                          <Trash2 className="h-3.5 w-3.5" />
                          {tr("Revoke")}
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Section>
        </div>
      </div>
    </AppShell>
  );
}
