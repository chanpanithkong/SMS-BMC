"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Download, GraduationCap, LogOut } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { clearWebTokens, getWebToken, webDownload, webFetch } from "@/lib/api";
import { getLocale, Locale, tr } from "@/lib/i18n";

interface ChildSummary {
  id: string;
  student_number: string;
  first_name_en: string;
  last_name_en: string;
  class_name: string;
  attendance_rate: number;
  outstanding_balance: number;
}

interface OverviewData {
  student: { id: string; student_number: string; first_name_en: string; last_name_en: string; first_name_km?: string; last_name_km?: string };
  attendance: { summary: { attendance_rate: number; attended_sessions: number; eligible_sessions: number }; recent: { date: string; code: string; label: string }[] };
  results: { subject: string; term: string; final_percent: number; grade: string; is_pass: boolean }[];
  invoices: { id: string; invoice_number: string; due_date: string; amount_due: number; amount_paid: number; outstanding: number; status: string }[];
  payments: { id: string; receipt_number: string; payment_date: string; amount: number; method: string; status: string }[];
  documents: { id: string; serial_number: string; document_type: string; verification_code: string; issued_at: string }[];
}

export default function PortalPage() {
  const router = useRouter();
  const [children, setChildren] = useState<ChildSummary[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [locale, setLocale] = useState<Locale>("en");

  useEffect(() => {
    setLocale(getLocale());
    const h = (e: Event) => setLocale((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", h);

    if (!getWebToken()) {
      router.replace("/login");
      return () => window.removeEventListener("sms-web-locale-change", h);
    }

    webFetch<ChildSummary[]>("/api/v1/portal/children")
      .then((list) => {
        setChildren(list);
        if (list[0]) setSelectedId(list[0].id);
      })
      .catch(() => {
        clearWebTokens();
        router.replace("/login");
      });

    return () => window.removeEventListener("sms-web-locale-change", h);
  }, [router]);

  useEffect(() => {
    if (!selectedId) return;
    webFetch<OverviewData>(`/api/v1/portal/students/${selectedId}/overview`).then(setOverview).catch(() => {});
  }, [selectedId]);

  return (
    <PortalShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <GraduationCap className="h-6 w-6 text-primary" />
            <div>
              <h1 className="text-xl font-bold text-fg khmer-safe">{tr("Parent & Student Portal", locale)}</h1>
              <p className="text-xs text-fg-muted khmer-safe">{tr("View attendance, published academic results, report cards, and tuition statements.", locale)}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => {
              clearWebTokens();
              router.replace("/login");
            }}
            className="inline-flex h-9 items-center gap-1.5 rounded-xl border border-border bg-card px-3 text-xs font-medium text-danger hover:bg-danger-soft"
          >
            <LogOut className="h-3.5 w-3.5" />
            {tr("Sign Out", locale)}
          </button>
        </div>

        {/* Child Selector */}
        {children.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {children.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setSelectedId(c.id)}
                className={`rounded-xl border px-3.5 py-2 text-left text-xs transition ${
                  selectedId === c.id ? "border-primary bg-accent text-primary font-semibold" : "border-border bg-card text-fg hover:bg-card-muted"
                }`}
              >
                <div>{c.first_name_en} {c.last_name_en}</div>
                <div className="text-[11px] opacity-80">{c.student_number} • {c.class_name}</div>
              </button>
            ))}
          </div>
        )}

        {overview && (
          <div className="grid gap-6 lg:grid-cols-2">
            {/* Published Results & Report Card Download */}
            <section className="rounded-2xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold khmer-safe">{tr("Published Academic Results", locale)}</h2>
                <button
                  type="button"
                  onClick={() =>
                    webDownload(
                      `/api/v1/students/${overview.student.id}/report-card?locale=${locale}`,
                      `report-card-${overview.student.student_number}-${locale}.pdf`
                    )
                  }
                  className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-primary px-3 text-xs font-semibold text-primary-fg"
                >
                  <Download className="h-3.5 w-3.5" />
                  {tr("Report Card PDF", locale)}
                </button>
              </div>
              <table className="w-full text-xs">
                <thead className="border-b border-border text-fg-muted">
                  <tr>
                    <th className="py-2 text-left">{tr("Subject", locale)}</th>
                    <th className="py-2 text-right">{tr("Final %", locale)}</th>
                    <th className="py-2 text-center">{tr("Grade", locale)}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {overview.results.map((r, i) => (
                    <tr key={i}>
                      <td className="py-2 font-medium">{r.subject}</td>
                      <td className="py-2 text-right tabular-nums">{r.final_percent.toFixed(2)}%</td>
                      <td className="py-2 text-center font-bold text-primary">{r.grade}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>

            {/* Attendance Summary */}
            <section className="rounded-2xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold khmer-safe">{tr("Attendance Summary", locale)}</h2>
                <span className="rounded-full bg-success-soft px-2.5 py-0.5 text-xs font-bold text-success tabular-nums">
                  {overview.attendance.summary.attendance_rate.toFixed(1)}%
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                {overview.attendance.recent.map((a, idx) => (
                  <div key={idx} className="flex items-center justify-between rounded-lg bg-card-muted px-3 py-1.5">
                    <span className="font-mono tabular-nums">{a.date}</span>
                    <span className="font-semibold">{a.label}</span>
                  </div>
                ))}
              </div>
            </section>

            {/* Invoices & Payments */}
            <section className="lg:col-span-2 rounded-2xl border border-border bg-card p-5 space-y-3">
              <h2 className="text-sm font-semibold khmer-safe">{tr("Tuition Invoices & Payment Receipts", locale)}</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border text-fg-muted">
                    <tr>
                      <th className="py-2 text-left">{tr("Invoice", locale)}</th>
                      <th className="py-2 text-left">{tr("Due Date", locale)}</th>
                      <th className="py-2 text-right">{tr("Amount Due", locale)}</th>
                      <th className="py-2 text-right">{tr("Outstanding", locale)}</th>
                      <th className="py-2 text-left">{tr("Status", locale)}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {overview.invoices.map((inv) => (
                      <tr key={inv.id}>
                        <td className="py-2 font-mono font-medium">{inv.invoice_number}</td>
                        <td className="py-2 tabular-nums">{inv.due_date}</td>
                        <td className="py-2 text-right tabular-nums">${inv.amount_due.toFixed(2)}</td>
                        <td className="py-2 text-right font-semibold tabular-nums">${inv.outstanding.toFixed(2)}</td>
                        <td className="py-2">{inv.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        )}
      </div>
    </PortalShell>
  );
}
