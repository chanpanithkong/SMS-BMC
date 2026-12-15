"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Send } from "lucide-react";
import { PortalShell, SchoolContact } from "@/components/portal-shell";
import { webFetch } from "@/lib/api";
import { getLocale, Locale, tr } from "@/lib/i18n";

export default function AdmissionsPage() {
  const [school, setSchool] = useState<SchoolContact | null>(null);
  const [programs, setPrograms] = useState<{ id: string; name_en: string; name_km?: string }[]>([]);
  const [locale, setLocale] = useState<Locale>("en");
  const [form, setForm] = useState({
    grade_level_id: "",
    first_name_en: "",
    last_name_en: "",
    first_name_km: "",
    last_name_km: "",
    date_of_birth: "2014-05-01",
    gender: "FEMALE",
    previous_school: "",
    guardian_name: "",
    guardian_phone: "+855 12 ",
    guardian_email: "",
    relationship: "FATHER",
  });
  const [submitted, setSubmitted] = useState<{ application_number: string; status: string } | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    setLocale(getLocale());
    const h = (e: Event) => setLocale((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", h);
    webFetch<{ school: SchoolContact; programs: { id: string; name_en: string; name_km?: string }[] }>("/api/v1/public/storefront")
      .then((d) => {
        setSchool(d.school);
        setPrograms(d.programs);
        if (d.programs[0]) setForm((prev) => ({ ...prev, grade_level_id: d.programs[0].id }));
      })
      .catch(() => {});
    return () => window.removeEventListener("sms-web-locale-change", h);
  }, []);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await webFetch<{ application_number: string; status: string }>("/api/v1/public/admissions", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setSubmitted(res);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Submission failed");
    }
  };

  return (
    <PortalShell school={school}>
      <div className="mx-auto max-w-2xl rounded-2xl border border-border bg-card p-6 shadow-xs space-y-5">
        <div>
          <h1 className="text-xl font-bold text-fg khmer-safe">{tr("Online Admissions Application", locale)}</h1>
          <p className="text-xs text-fg-muted khmer-safe">
            {tr("Submit a new student application directly to our Admissions Office.", locale)}
          </p>
        </div>

        {submitted ? (
          <div className="rounded-2xl border border-success/25 bg-success-soft p-5 text-sm text-success space-y-2">
            <div className="flex items-center gap-2 font-bold">
              <CheckCircle2 className="h-5 w-5" />
              {tr("Application Submitted Successfully", locale)}
            </div>
            <p>
              {tr("Application Number", locale)}: <strong className="font-mono">{submitted.application_number}</strong> ({submitted.status})
            </p>
          </div>
        ) : (
          <form onSubmit={onSubmit} className="space-y-4 text-sm">
            <div className="grid gap-3 sm:grid-cols-2">
              <input value={form.first_name_en} onChange={(e) => setForm({ ...form, first_name_en: e.target.value })} placeholder={tr("First Name (English)", locale)} required className="h-9 rounded-lg border border-border bg-bg px-3" />
              <input value={form.last_name_en} onChange={(e) => setForm({ ...form, last_name_en: e.target.value })} placeholder={tr("Last Name (English)", locale)} required className="h-9 rounded-lg border border-border bg-bg px-3" />
              <input value={form.first_name_km} onChange={(e) => setForm({ ...form, first_name_km: e.target.value })} placeholder={tr("First Name (Khmer)", locale)} className="h-9 rounded-lg border border-border bg-bg px-3" />
              <input value={form.last_name_km} onChange={(e) => setForm({ ...form, last_name_km: e.target.value })} placeholder={tr("Last Name (Khmer)", locale)} className="h-9 rounded-lg border border-border bg-bg px-3" />
            </div>

            <div className="grid gap-3 sm:grid-cols-3">
              <input type="date" value={form.date_of_birth} onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })} required className="h-9 rounded-lg border border-border bg-bg px-3" />
              <div className="flex gap-1.5">
                {["FEMALE", "MALE"].map((g) => (
                  <button
                    key={g}
                    type="button"
                    onClick={() => setForm({ ...form, gender: g })}
                    className={`flex-1 rounded-lg border text-xs font-medium ${form.gender === g ? "border-primary bg-accent text-primary" : "border-border bg-bg text-fg-muted"}`}
                  >
                    {tr(g, locale)}
                  </button>
                ))}
              </div>
              <input value={form.previous_school} onChange={(e) => setForm({ ...form, previous_school: e.target.value })} placeholder={tr("Previous School", locale)} className="h-9 rounded-lg border border-border bg-bg px-3" />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Applying For Grade Level", locale)}</label>
              <div className="flex flex-wrap gap-2">
                {programs.map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setForm({ ...form, grade_level_id: p.id })}
                    className={`rounded-lg border px-3 py-1.5 text-xs font-medium ${
                      form.grade_level_id === p.id ? "border-primary bg-accent text-primary" : "border-border bg-bg text-fg-muted"
                    }`}
                  >
                    {locale === "km" && p.name_km ? p.name_km : p.name_en}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <input value={form.guardian_name} onChange={(e) => setForm({ ...form, guardian_name: e.target.value })} placeholder={tr("Parent / Guardian Full Name", locale)} required className="h-9 rounded-lg border border-border bg-bg px-3" />
              <input value={form.guardian_phone} onChange={(e) => setForm({ ...form, guardian_phone: e.target.value })} placeholder={tr("Guardian Phone", locale)} required className="h-9 rounded-lg border border-border bg-bg px-3" />
            </div>

            {error && <div className="rounded-xl border border-danger/25 bg-danger-soft p-3 text-xs text-danger">{error}</div>}

            <button type="submit" className="inline-flex h-10 items-center gap-2 rounded-xl bg-primary px-5 text-sm font-semibold text-primary-fg hover:opacity-95">
              <Send className="h-4 w-4" />
              {tr("Submit Application", locale)}
            </button>
          </form>
        )}
      </div>
    </PortalShell>
  );
}
