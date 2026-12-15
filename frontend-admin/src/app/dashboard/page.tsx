"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  ClipboardCheck,
  CreditCard,
  GraduationCap,
  LayoutDashboard,
  TrendingUp,
  UserPlus,
  AlertTriangle,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { DonutChart, TrendChart } from "@/components/charts";
import { DashboardSkeleton } from "@/components/skeletons";
import { Badge, Button, PageHeader, Section, StatCard, Th } from "@/components/ui";
import { apiFetch, formatMoney } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface DashboardData {
  period: string;
  as_of: string;
  kpis: {
    active_students: number;
    total_staff: number;
    attendance_rate: number;
    term_pass_rate: number;
    period_invoiced: number;
    period_collected: number;
    total_outstanding: number;
    overdue_invoices: number;
    pending_admissions: number;
    pending_approvals: number;
  };
  trend: { label: string; invoiced: number; collected: number }[];
  revenue_mix: { name: string; value: number }[];
  class_utilisation: { name: string; enrolled: number; capacity: number; pct: number }[];
  recent_payments: {
    id: string;
    receipt_number: string;
    student_name: string;
    method: string;
    amount: number;
    currency: string;
    payment_date: string;
    status: string;
  }[];
}

const PERIODS = ["TODAY", "7D", "MTD", "YTD"] as const;

export default function DashboardPage() {
  const { user } = useAuth();
  const [period, setPeriod] = useState<(typeof PERIODS)[number]>("YTD");
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    apiFetch<DashboardData>(`/api/v1/dashboard/summary?period=${period}`)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [user, period]);

  return (
    <AppShell>
      <PageHeader
        icon={<LayoutDashboard className="h-5 w-5" />}
        title={`Welcome back, ${user?.display_name?.split(" ")[0] || "Staff"}`}
        subtitle="Real-time academic, attendance, and financial operations overview"
        action={
          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex h-9 items-center rounded-lg border border-border bg-card p-0.5">
              {PERIODS.map((p) => (
                <button
                  key={p}
                  type="button"
                  onClick={() => setPeriod(p)}
                  className={`h-8 rounded-md px-2.5 text-xs font-semibold transition ${
                    period === p ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
                  }`}
                >
                  {p}
                </button>
              ))}
            </div>
            <Link href="/ops/students">
              <Button variant="secondary">
                <UserPlus className="h-4 w-4" />
                {tr("Register Student")}
              </Button>
            </Link>
            <Link href="/ops/finance">
              <Button>
                <CreditCard className="h-4 w-4" />
                {tr("Record Payment")}
              </Button>
            </Link>
          </div>
        }
      />

      {loading || !data ? (
        <DashboardSkeleton />
      ) : (
        <div className="space-y-5">
          {/* KPI Grid */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="Active Students"
              value={data.kpis.active_students}
              subvalue={`${data.kpis.pending_admissions} pending admissions`}
              icon={<GraduationCap className="h-4 w-4" />}
              tone="primary"
            />
            <StatCard
              label="Attendance Rate"
              value={`${data.kpis.attendance_rate.toFixed(1)}%`}
              subvalue={`Term Pass Rate: ${data.kpis.term_pass_rate}%`}
              icon={<ClipboardCheck className="h-4 w-4" />}
              tone="success"
            />
            <StatCard
              label={`Collected (${period})`}
              value={formatMoney(data.kpis.period_collected)}
              subvalue={`Invoiced: ${formatMoney(data.kpis.period_invoiced)}`}
              icon={<TrendingUp className="h-4 w-4" />}
              tone="info"
            />
            <StatCard
              label="Outstanding Balance"
              value={formatMoney(data.kpis.total_outstanding)}
              subvalue={`${data.kpis.overdue_invoices} overdue invoices`}
              icon={<AlertTriangle className="h-4 w-4" />}
              tone={data.kpis.overdue_invoices > 0 ? "warning" : "success"}
            />
          </div>

          {/* Recharts Analytics */}
          <div className="grid gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <Section title="Invoiced vs Collected Trend" description="Monthly tuition billing and cash settlements">
                <TrendChart data={data.trend} />
              </Section>
            </div>
            <Section title="Payment Method Mix" description="Collections by settlement channel">
              <DonutChart data={data.revenue_mix} />
            </Section>
          </div>

          {/* Bottom Grid: Class Utilisation + Recent Payments */}
          <div className="grid gap-4 lg:grid-cols-3">
            <Section title="Class Capacity Utilisation" description="Active enrolments vs room capacity">
              <div className="space-y-3">
                {data.class_utilisation.map((c) => (
                  <div key={c.name}>
                    <div className="mb-1 flex justify-between text-xs">
                      <span className="font-medium text-fg">{c.name}</span>
                      <span className="text-fg-muted tabular-nums">
                        {c.enrolled} / {c.capacity} ({c.pct}%)
                      </span>
                    </div>
                    <div className="h-2 w-full overflow-hidden rounded-full bg-card-muted">
                      <div className="h-full rounded-full bg-primary" style={{ width: `${Math.min(100, c.pct)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </Section>

            <div className="lg:col-span-2">
              <Section
                title="Recent Fee Payments"
                description="Latest posted receipts reconciled to student invoices"
                flush
                actions={
                  <Link href="/ops/finance" className="text-xs font-medium text-primary hover:underline">
                    {tr("View all")}
                  </Link>
                }
              >
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="border-b border-border bg-card-muted/50">
                      <tr>
                        <Th>Receipt</Th>
                        <Th>Student</Th>
                        <Th>Method</Th>
                        <Th align="right">Amount</Th>
                        <Th>Status</Th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {data.recent_payments.map((p) => (
                        <tr key={p.id} className="hover:bg-card-muted/40">
                          <td className="px-3.5 py-2.5 font-mono font-medium text-fg tabular-nums">{p.receipt_number}</td>
                          <td className="px-3.5 py-2.5 text-fg">{p.student_name}</td>
                          <td className="px-3.5 py-2.5 text-fg-muted">{p.method}</td>
                          <td className="px-3.5 py-2.5 text-right font-semibold tabular-nums">{formatMoney(p.amount, p.currency)}</td>
                          <td className="px-3.5 py-2.5">
                            <Badge dot tone={p.status === "POSTED" ? "success" : "danger"}>
                              {p.status}
                            </Badge>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
