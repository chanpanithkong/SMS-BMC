"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, Calendar, GraduationCap, Megaphone, ShieldCheck } from "lucide-react";
import { PortalShell, SchoolContact } from "@/components/portal-shell";
import { webFetch } from "@/lib/api";
import { getLocale, Locale, tr } from "@/lib/i18n";

interface StorefrontData {
  school: SchoolContact | null;
  academic_year: { id: string; name: string; start_date: string; end_date: string } | null;
  programs: { id: string; code: string; name_en: string; name_km?: string; stage: string }[];
  subjects: { code: string; name_en: string; name_km?: string; type: string }[];
  announcements: { id: string; title_en: string; title_km?: string; body_en: string; body_km?: string; priority: string }[];
  calendar: { id: string; title_en: string; title_km?: string; start_date: string; end_date: string; event_type: string }[];
  fee_highlights: { structure: string; description: string; amount: number; currency: string; billing_frequency: string }[];
  stats: { enrolled_students: number; active_classes: number; grade_levels: number; subjects_offered: number };
}

export default function PublicHomePage() {
  const [data, setData] = useState<StorefrontData | null>(null);
  const [locale, setLocale] = useState<Locale>("en");

  useEffect(() => {
    setLocale(getLocale());
    const h = (e: Event) => setLocale((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", h);
    webFetch<StorefrontData>("/api/v1/public/storefront").then(setData).catch(() => {});
    return () => window.removeEventListener("sms-web-locale-change", h);
  }, []);

  return (
    <PortalShell school={data?.school}>
      {!data ? (
        <div className="space-y-5">
          <div className="h-52 rounded-3xl skeleton-shimmer" />
          <div className="grid gap-4 md:grid-cols-4">
            {[0, 1, 2, 3].map((i) => <div key={i} className="h-24 rounded-2xl skeleton-shimmer" />)}
          </div>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Hero */}
          <section className="rounded-3xl border border-border bg-card p-7 shadow-xs">
            <div className="max-w-3xl space-y-4">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/25 bg-accent px-3 py-1 text-xs font-semibold text-primary">
                <GraduationCap className="h-3.5 w-3.5" />
                {tr("Academic Year", locale)} {data.academic_year?.name || "2026-2027"}
              </span>
              <h1 className="text-3xl font-bold tracking-tight text-fg khmer-safe">
                {locale === "km" && data.school?.name_km
                  ? data.school.name_km
                  : locale === "zh" && data.school?.name_zh
                  ? data.school.name_zh
                  : data.school?.name_en || "BMC International School"}
              </h1>
              <p className="text-sm text-fg-muted khmer-safe">
                {tr("Empowering students with bilingual Khmer & English excellence, transparent attendance tracking, and verified academic progress.", locale)}
              </p>
              <div className="flex flex-wrap gap-3 pt-1">
                <Link
                  href="/admissions"
                  className="inline-flex h-10 items-center gap-2 rounded-xl bg-primary px-4 text-sm font-semibold text-primary-fg hover:opacity-95"
                >
                  {tr("Apply Online", locale)}
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/portal"
                  className="inline-flex h-10 items-center gap-2 rounded-xl border border-border bg-card px-4 text-sm font-semibold text-fg hover:bg-card-muted"
                >
                  {tr("Parent & Student Portal", locale)}
                </Link>
                <Link
                  href="/verify"
                  className="inline-flex h-10 items-center gap-2 rounded-xl border border-border bg-card px-4 text-sm font-semibold text-fg hover:bg-card-muted"
                >
                  <ShieldCheck className="h-4 w-4 text-primary" />
                  {tr("Verify Certificate", locale)}
                </Link>
              </div>
            </div>
          </section>

          {/* Live Stats */}
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { label: "Enrolled Students", val: data.stats.enrolled_students },
              { label: "Active Classes", val: data.stats.active_classes },
              { label: "Grade Levels", val: data.stats.grade_levels },
              { label: "Subjects Offered", val: data.stats.subjects_offered },
            ].map((s) => (
              <div key={s.label} className="rounded-2xl border border-border bg-card p-4">
                <div className="text-xs text-fg-muted khmer-safe">{tr(s.label, locale)}</div>
                <div className="mt-1 text-2xl font-bold tabular-nums">{s.val}</div>
              </div>
            ))}
          </section>

          {/* Programs & Announcements */}
          <div className="grid gap-6 lg:grid-cols-3">
            <section className="lg:col-span-2 rounded-2xl border border-border bg-card p-5 space-y-4">
              <div className="flex items-center gap-2">
                <Megaphone className="h-4 w-4 text-primary" />
                <h2 className="text-base font-semibold khmer-safe">{tr("Latest School Announcements", locale)}</h2>
              </div>
              <div className="divide-y divide-border">
                {data.announcements.map((a) => (
                  <article key={a.id} className="py-3 first:pt-0 last:pb-0">
                    <h3 className="text-sm font-semibold text-fg khmer-safe">
                      {locale === "km" && a.title_km ? a.title_km : a.title_en}
                    </h3>
                    <p className="mt-1 text-xs text-fg-muted khmer-safe">
                      {locale === "km" && a.body_km ? a.body_km : a.body_en}
                    </p>
                  </article>
                ))}
              </div>
            </section>

            <section className="rounded-2xl border border-border bg-card p-5 space-y-4">
              <div className="flex items-center gap-2">
                <Calendar className="h-4 w-4 text-primary" />
                <h2 className="text-base font-semibold khmer-safe">{tr("Academic Calendar", locale)}</h2>
              </div>
              <div className="space-y-2.5">
                {data.calendar.map((ev) => (
                  <div key={ev.id} className="rounded-xl border border-border bg-card-muted/40 p-3 text-xs">
                    <div className="font-semibold text-fg khmer-safe">
                      {locale === "km" && ev.title_km ? ev.title_km : ev.title_en}
                    </div>
                    <div className="mt-0.5 text-fg-muted tabular-nums">
                      {ev.start_date} {ev.end_date !== ev.start_date ? `→ ${ev.end_date}` : ""} • {ev.event_type}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* Academic Programs & Tuition Schedule */}
          <div className="grid gap-6 lg:grid-cols-2">
            <section className="rounded-2xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-primary" />
                <h2 className="text-base font-semibold khmer-safe">{tr("Academic Programs", locale)}</h2>
              </div>
              <div className="grid gap-2.5 sm:grid-cols-2">
                {data.programs.map((p) => (
                  <div key={p.id} className="rounded-xl border border-border bg-card-muted/40 p-3">
                    <div className="text-xs font-bold text-primary">{p.code}</div>
                    <div className="text-sm font-semibold text-fg khmer-safe">
                      {locale === "km" && p.name_km ? p.name_km : p.name_en}
                    </div>
                    <div className="text-[11px] text-fg-muted">{p.stage.replace(/_/g, " ")}</div>
                  </div>
                ))}
              </div>
            </section>

            <section className="rounded-2xl border border-border bg-card p-5 space-y-3">
              <h2 className="text-base font-semibold khmer-safe">{tr("Published Tuition & Fee Schedule", locale)}</h2>
              <div className="space-y-2.5">
                {data.fee_highlights.map((f, idx) => (
                  <div key={idx} className="flex items-center justify-between rounded-xl border border-border bg-card-muted/40 p-3 text-xs">
                    <div>
                      <div className="font-semibold text-fg">{f.description}</div>
                      <div className="text-fg-muted">{f.billing_frequency}</div>
                    </div>
                    <div className="text-sm font-bold text-primary tabular-nums">
                      ${f.amount.toFixed(2)} {f.currency}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>
        </div>
      )}
    </PortalShell>
  );
}
