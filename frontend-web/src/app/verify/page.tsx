"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Search, ShieldCheck, XCircle } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { webFetch } from "@/lib/api";
import { getLocale, Locale, tr } from "@/lib/i18n";

export default function VerifyPage() {
  const [code, setCode] = useState("");
  const [locale, setLocale] = useState<Locale>("en");
  const [result, setResult] = useState<{ serial_number: string; document_type: string; issued_at: string; status: string; valid: boolean } | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    setLocale(getLocale());
    const h = (e: Event) => setLocale((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", h);
    return () => window.removeEventListener("sms-web-locale-change", h);
  }, []);

  const verify = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setResult(null);
    try {
      const res = await webFetch<typeof result>(`/api/v1/public/verify/${encodeURIComponent(code.trim())}`);
      setResult(res);
    } catch {
      setError(tr("Verification code not found", locale));
    }
  };

  return (
    <PortalShell>
      <div className="mx-auto max-w-xl rounded-2xl border border-border bg-card p-6 shadow-xs space-y-5">
        <div className="flex items-center gap-2.5">
          <ShieldCheck className="h-6 w-6 text-primary" />
          <div>
            <h1 className="text-lg font-bold text-fg khmer-safe">{tr("Certificate Verification", locale)}</h1>
            <p className="text-xs text-fg-muted khmer-safe">{tr("Enter the verification code printed on an official school certificate or transcript.", locale)}</p>
          </div>
        </div>

        <form onSubmit={verify} className="flex gap-2">
          <input
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder={tr("VER-XXXXXXXXXXXXXXXX", locale)}
            required
            className="h-10 flex-1 rounded-xl border border-border bg-bg px-3 font-mono text-sm"
          />
          <button type="submit" className="inline-flex h-10 items-center gap-1.5 rounded-xl bg-primary px-4 text-sm font-semibold text-primary-fg">
            <Search className="h-4 w-4" />
            {tr("Verify", locale)}
          </button>
        </form>

        {result && (
          <div className={`rounded-xl border p-4 text-xs space-y-1 ${result.valid ? "border-success/25 bg-success-soft text-success" : "border-danger/25 bg-danger-soft text-danger"}`}>
            <div className="flex items-center gap-2 text-sm font-bold">
              {result.valid ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />}
              {result.valid ? tr("Valid Official Document", locale) : tr("Document Revoked / Invalid", locale)}
            </div>
            <div>{tr("Serial Number", locale)}: <strong className="font-mono">{result.serial_number}</strong></div>
            <div>{tr("Document Type", locale)}: <strong>{result.document_type}</strong></div>
            <div>{tr("Issued Date", locale)}: <strong className="tabular-nums">{result.issued_at}</strong></div>
          </div>
        )}
        {error && <div className="rounded-xl border border-danger/25 bg-danger-soft p-3 text-xs text-danger">{error}</div>}
      </div>
    </PortalShell>
  );
}
