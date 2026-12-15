"use client";

import React, { useEffect, useState } from "react";
import { Download, FileSpreadsheet, FileText, BookOpenCheck, CheckCircle2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Badge, Button, Input, PageHeader, Section, Th } from "@/components/ui";
import { apiFetch, downloadFile, formatMoney } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface ReportMeta {
  code: string;
  name: string;
  domain: string;
  formats: string[];
  description: string;
}

interface ReportRunResult {
  code: string;
  title: string;
  columns: string[];
  rows: (string | number)[][];
  row_count: number;
  summary: string[];
}

interface JournalResponse {
  trial_balance: { total_debit: number; total_credit: number; balanced: boolean };
  entries: {
    id: string;
    entry_number: string;
    entry_date: string;
    reference_type: string;
    description: string;
    debit: number;
    credit: number;
  }[];
}

export default function ReportsPage() {
  const { user, locale } = useAuth();
  const [mode, setMode] = useState<"explorer" | "journal">("explorer");
  const [reports, setReports] = useState<ReportMeta[]>([]);
  const [domain, setDomain] = useState("ALL");
  const [search, setSearch] = useState("");
  const [activeReport, setActiveReport] = useState<ReportRunResult | null>(null);
  const [journal, setJournal] = useState<JournalResponse | null>(null);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!user) return;
    apiFetch<{ reports: ReportMeta[] }>("/api/v1/reports").then((r) => setReports(r.reports)).catch(() => {});
    apiFetch<JournalResponse>("/api/v1/finance/journal").then(setJournal).catch(() => {});
  }, [user]);

  const runJson = async (code: string) => {
    setRunning(true);
    try {
      const res = await apiFetch<ReportRunResult>(`/api/v1/reports/${code}/runs`, {
        method: "POST",
        body: JSON.stringify({ format: "json", language: locale, filters: {} }),
      });
      setActiveReport(res);
    } finally {
      setRunning(false);
    }
  };

  const exportFile = async (code: string, fmt: "pdf" | "xlsx") => {
    await downloadFile(`/api/v1/reports/${code}/runs`, `${code}-${locale}.${fmt}`, {
      format: fmt,
      language: locale,
      filters: {},
    });
  };

  const domains = ["ALL", "Students", "Academics", "Finance", "Governance"];
  const filtered = reports.filter(
    (r) =>
      (domain === "ALL" || r.domain === domain) &&
      (r.name.toLowerCase().includes(search.toLowerCase()) || r.code.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <AppShell>
      <PageHeader
        icon={<FileSpreadsheet className="h-5 w-5" />}
        title="Reports & General Ledger"
        subtitle="Parameterized operational reports (A4 PDF / Excel) and double-entry trial balance"
        action={
          <div className="inline-flex rounded-xl border border-border bg-card p-1">
            <button
              type="button"
              onClick={() => setMode("explorer")}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                mode === "explorer" ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
              }`}
            >
              {tr("Report Explorer")}
            </button>
            <button
              type="button"
              onClick={() => setMode("journal")}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                mode === "journal" ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
              }`}
            >
              {tr("Double-Entry Journal")}
            </button>
          </div>
        }
      />

      {mode === "explorer" ? (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-1.5">
              {domains.map((d) => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setDomain(d)}
                  className={`rounded-full border px-3 py-1 text-xs font-medium ${
                    domain === d
                      ? "border-primary bg-accent text-primary"
                      : "border-border bg-card text-fg-muted hover:text-fg"
                  }`}
                >
                  {tr(d)}
                </button>
              ))}
            </div>
            <div className="w-64">
              <Input value={search} onChange={(e) => setSearch(e.target.value)} placeholder={tr("Search reports...")} />
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {filtered.map((r) => (
              <div key={r.code} className="flex flex-col justify-between rounded-2xl border border-border bg-card p-4 shadow-xs">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <Badge tone="info">{r.domain}</Badge>
                    <span className="font-mono text-[11px] text-fg-muted">{r.code}</span>
                  </div>
                  <h3 className="mt-2 text-sm font-semibold text-fg khmer-safe">{tr(r.name)}</h3>
                  <p className="mt-1 text-xs text-fg-muted khmer-safe">{tr(r.description)}</p>
                </div>
                <div className="mt-4 flex flex-wrap gap-2">
                  <Button variant="secondary" className="h-8 px-2.5 text-xs" onClick={() => runJson(r.code)} disabled={running}>
                    {tr("Preview")}
                  </Button>
                  {r.formats.includes("pdf") && (
                    <Button variant="secondary" className="h-8 px-2.5 text-xs" onClick={() => exportFile(r.code, "pdf")}>
                      <FileText className="h-3.5 w-3.5" />
                      PDF
                    </Button>
                  )}
                  {r.formats.includes("xlsx") && (
                    <Button variant="secondary" className="h-8 px-2.5 text-xs" onClick={() => exportFile(r.code, "xlsx")}>
                      <Download className="h-3.5 w-3.5" />
                      Excel
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>

          {activeReport && (
            <Section
              title={`${activeReport.code} — ${activeReport.title}`}
              description={activeReport.summary.join(" • ")}
              flush
            >
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr>
                      {activeReport.columns.map((c) => (
                        <Th key={c}>{c}</Th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {activeReport.rows.map((row, idx) => (
                      <tr key={idx} className="hover:bg-card-muted/40">
                        {row.map((cell, ci) => (
                          <td key={ci} className="px-3.5 py-2 tabular-nums">
                            {String(cell ?? "")}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}
        </div>
      ) : (
        <Section
          title="Double-Entry Accounting Journal"
          description="Immutable general ledger postings with live Trial Balance verification"
          flush
          actions={
            journal && (
              <div className="flex items-center gap-2 text-xs tabular-nums">
                <span>DR: {formatMoney(journal.trial_balance.total_debit)}</span>
                <span>CR: {formatMoney(journal.trial_balance.total_credit)}</span>
                <Badge dot tone={journal.trial_balance.balanced ? "success" : "danger"}>
                  {journal.trial_balance.balanced ? "BALANCED" : "UNBALANCED"}
                </Badge>
              </div>
            )
          }
        >
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead className="border-b border-border bg-card-muted/50">
                <tr>
                  <Th>Entry No</Th>
                  <Th>Date</Th>
                  <Th>Type</Th>
                  <Th>Description</Th>
                  <Th align="right">Debit</Th>
                  <Th align="right">Credit</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(journal?.entries || []).map((e) => (
                  <tr key={e.id} className="hover:bg-card-muted/40">
                    <td className="px-3.5 py-2.5 font-mono font-medium">{e.entry_number}</td>
                    <td className="px-3.5 py-2.5 tabular-nums">{e.entry_date}</td>
                    <td className="px-3.5 py-2.5"><Badge tone="info">{e.reference_type}</Badge></td>
                    <td className="px-3.5 py-2.5">{e.description}</td>
                    <td className="px-3.5 py-2.5 text-right font-semibold tabular-nums">{formatMoney(e.debit)}</td>
                    <td className="px-3.5 py-2.5 text-right font-semibold tabular-nums">{formatMoney(e.credit)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}
    </AppShell>
  );
}
