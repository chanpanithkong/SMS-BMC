"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import {
  BookOpen,
  Briefcase,
  Calendar,
  CheckCircle2,
  ClipboardCheck,
  CreditCard,
  Download,
  FileCheck,
  FileSpreadsheet,
  GraduationCap,
  Megaphone,
  Plus,
  Search,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, Button, Input, Modal, PageHeader, Section, Select, Th } from "@/components/ui";
import { apiFetch, downloadFile, formatMoney } from "@/lib/api";
import { tr } from "@/lib/i18n";
import { useBarcodeScanner } from "@/lib/use-barcode-scanner";

const RESOURCE_META: Record<string, { title: string; subtitle: string; icon: React.FC<{ className?: string }> }> = {
  admissions: { title: "Admissions", subtitle: "Review applications, record decisions, and convert accepted applicants to students", icon: FileCheck },
  students: { title: "Students & Guardians", subtitle: "Student directory, bilingual Khmer/English search, registration, and report cards", icon: GraduationCap },
  academic: { title: "Academic Structure", subtitle: "Academic years, terms, grade levels, classes, and curriculum subjects", icon: BookOpen },
  timetables: { title: "Timetables & Rooms", subtitle: "Published weekly schedules with conflict detection", icon: Calendar },
  attendance: { title: "Attendance Management", subtitle: "Daily class roll call, submission status, and attendance rates", icon: ClipboardCheck },
  exams: { title: "Assessments & Grades", subtitle: "Grading scales, assessments, result batch approvals, and publication", icon: FileSpreadsheet },
  finance: { title: "Fees, Invoices & Payments", subtitle: "Tuition invoicing, FIFO payment allocation, receipts, and reversals", icon: CreditCard },
  staff: { title: "Teachers & Staff", subtitle: "Staff profiles, teaching eligibility, and leave requests", icon: Briefcase },
  comms: { title: "Announcements & Certificates", subtitle: "School-wide announcements and official issued document register", icon: Megaphone },
};

export default function OpsResourcePage() {
  const params = useParams<{ resource: string }>();
  const resource = params?.resource || "students";
  const meta = RESOURCE_META[resource] || RESOURCE_META.students;
  const Icon = meta.icon;
  const { user, locale } = useAuth();

  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [data, setData] = useState<Record<string, unknown>>({});
  const [modalOpen, setModalOpen] = useState(false);
  const [banner, setBanner] = useState("");

  // Quick form state
  const [stuForm, setStuForm] = useState({ first_name_en: "", last_name_en: "", first_name_km: "", last_name_km: "", date_of_birth: "2014-01-15", gender: "FEMALE", guardian_name: "", guardian_phone: "+855 12 " });
  const [payForm, setPayForm] = useState({ student_id: "", amount: "250.00", method: "KHQR", payer_name: "", external_reference: "" });
  const [annForm, setAnnForm] = useState({ title_en: "", title_km: "", body_en: "", priority: "NORMAL" });

  // HID barcode scanner support (<50ms capture) for student ID lookup
  useBarcodeScanner(
    useCallback((code: string) => {
      if (resource === "students") {
        setSearch(code);
        setBanner(`Scanned ID: ${code}`);
      }
    }, [resource]),
    resource === "students"
  );

  const loadData = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    try {
      if (resource === "students") {
        const res = await apiFetch<{ items: unknown[]; total: number }>(`/api/v1/students?q=${encodeURIComponent(search)}`);
        setData({ students: res.items });
      } else if (resource === "admissions") {
        const res = await apiFetch<unknown[]>("/api/v1/admissions");
        setData({ admissions: res });
      } else if (resource === "academic") {
        const [years, classes, subjects] = await Promise.all([
          apiFetch<unknown[]>("/api/v1/academic-years"),
          apiFetch<unknown[]>("/api/v1/classes"),
          apiFetch<unknown[]>("/api/v1/subjects"),
        ]);
        setData({ years, classes, subjects });
      } else if (resource === "timetables") {
        const tt = await apiFetch<unknown>("/api/v1/timetables");
        setData({ timetable: tt });
      } else if (resource === "attendance") {
        const sessions = await apiFetch<unknown[]>("/api/v1/attendance/sessions");
        setData({ sessions });
      } else if (resource === "exams") {
        const [scales, batches, assessments] = await Promise.all([
          apiFetch<unknown[]>("/api/v1/grading-scales"),
          apiFetch<unknown[]>("/api/v1/result-batches"),
          apiFetch<unknown[]>("/api/v1/assessments"),
        ]);
        setData({ scales, batches, assessments });
      } else if (resource === "finance") {
        const [invoices, payments, students] = await Promise.all([
          apiFetch<unknown[]>("/api/v1/invoices"),
          apiFetch<unknown[]>("/api/v1/payments"),
          apiFetch<{ items: { id: string; first_name_en: string; last_name_en: string; student_number: string }[] }>("/api/v1/students").catch(() => ({ items: [] })),
        ]);
        setData({ invoices, payments, students: students.items });
        if (students.items[0] && !payForm.student_id) {
          setPayForm((prev) => ({ ...prev, student_id: students.items[0].id, payer_name: `${students.items[0].first_name_en} Parent` }));
        }
      } else if (resource === "staff") {
        const staff = await apiFetch<unknown[]>("/api/v1/staff");
        setData({ staff });
      } else if (resource === "comms") {
        const [announcements, docs] = await Promise.all([
          apiFetch<unknown[]>("/api/v1/announcements"),
          apiFetch<unknown[]>("/api/v1/issued-documents").catch(() => []),
        ]);
        setData({ announcements, docs });
      }
    } catch {
      // handled
    } finally {
      setLoading(false);
    }
  }, [user, resource, search]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const registerStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/v1/students", {
      method: "POST",
      body: JSON.stringify({
        first_name_en: stuForm.first_name_en,
        last_name_en: stuForm.last_name_en,
        first_name_km: stuForm.first_name_km || undefined,
        last_name_km: stuForm.last_name_km || undefined,
        date_of_birth: stuForm.date_of_birth,
        gender: stuForm.gender,
        guardians: [{ full_name_en: stuForm.guardian_name || "Parent", phone_primary: stuForm.guardian_phone, is_primary_contact: true }],
      }),
    });
    setModalOpen(false);
    setBanner(tr("Student registered successfully"));
    loadData();
  };

  const recordPayment = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/v1/payments", {
      method: "POST",
      headers: { "Idempotency-Key": crypto.randomUUID() },
      body: JSON.stringify({
        student_id: payForm.student_id,
        amount: payForm.amount,
        currency: "USD",
        method: payForm.method,
        payer_name: payForm.payer_name || "Guardian",
        external_reference: payForm.external_reference || undefined,
        auto_allocate: true,
      }),
    });
    setModalOpen(false);
    setBanner(tr("Payment recorded & auto-allocated"));
    loadData();
  };

  const createAnnouncement = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/v1/announcements", {
      method: "POST",
      body: JSON.stringify({ ...annForm, publish_now: true }),
    });
    setModalOpen(false);
    setBanner(tr("Announcement published"));
    loadData();
  };

  const decideAdmission = async (id: string, decision: string) => {
    await apiFetch(`/api/v1/admissions/${id}/decision`, { method: "POST", body: JSON.stringify({ decision, reason: "Reviewed" }) });
    loadData();
  };

  const convertAdmission = async (id: string) => {
    await apiFetch(`/api/v1/admissions/${id}/convert`, { method: "POST" });
    setBanner(tr("Applicant converted to registered student"));
    loadData();
  };

  const approveBatch = async (id: string) => {
    await apiFetch("/api/v1/result-batches/approve", { method: "POST", body: JSON.stringify({ batch_ids: [id] }) });
    loadData();
  };

  const publishBatch = async (id: string) => {
    await apiFetch("/api/v1/result-batches/publish", { method: "POST", body: JSON.stringify({ batch_ids: [id] }) });
    loadData();
  };

  const hasCreateAction = ["students", "finance", "comms"].includes(resource);

  return (
    <AppShell>
      <PageHeader
        icon={<Icon className="h-5 w-5" />}
        title={meta.title}
        subtitle={meta.subtitle}
        action={
          <div className="flex items-center gap-2">
            {resource === "students" && (
              <div className="relative w-56">
                <Input value={search} onChange={(e) => setSearch(e.target.value)} placeholder={tr("Search ID, EN/KM name...")} />
              </div>
            )}
            {hasCreateAction && (
              <Button onClick={() => setModalOpen(true)}>
                <Plus className="h-4 w-4" />
                {resource === "students" ? tr("Register Student") : resource === "finance" ? tr("Record Payment") : tr("New Announcement")}
              </Button>
            )}
          </div>
        }
      />

      {banner && (
        <div className="mb-4 flex items-center justify-between rounded-xl border border-success/25 bg-success-soft px-4 py-2.5 text-xs font-medium text-success">
          <span>{banner}</span>
          <button type="button" onClick={() => setBanner("")} className="underline">{tr("Dismiss")}</button>
        </div>
      )}

      {loading ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          {resource === "students" && (
            <Section title="Student Directory" description="Supports Latin & Khmer Unicode partial search and barcode ID scan" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr>
                      <Th>Student ID</Th>
                      <Th>Name (EN)</Th>
                      <Th>Name (KM)</Th>
                      <Th>DOB</Th>
                      <Th>Gender</Th>
                      <Th>Status</Th>
                      <Th align="right">Report Card</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.students as Record<string, string>[]) || []).map((s) => (
                      <tr key={s.id} className="hover:bg-card-muted/40">
                        <td className="px-3.5 py-2.5 font-mono font-semibold text-primary tabular-nums">{s.student_number}</td>
                        <td className="px-3.5 py-2.5 font-medium">{s.first_name_en} {s.last_name_en}</td>
                        <td className="px-3.5 py-2.5 khmer-safe">{s.first_name_km || ""} {s.last_name_km || ""}</td>
                        <td className="px-3.5 py-2.5 tabular-nums">{s.date_of_birth}</td>
                        <td className="px-3.5 py-2.5">{s.gender}</td>
                        <td className="px-3.5 py-2.5"><Badge dot tone={s.status === "ENROLLED" ? "success" : "info"}>{s.status}</Badge></td>
                        <td className="px-3.5 py-2.5 text-right">
                          <Button
                            variant="secondary"
                            className="h-7 px-2 text-xs"
                            onClick={() => downloadFile(`/api/v1/students/${s.id}/report-card?locale=${locale}`, `report-card-${s.student_number}-${locale}.pdf`)}
                          >
                            <Download className="h-3 w-3" />
                            PDF
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "admissions" && (
            <Section title="Admission Applications" description="Review online and walk-in student applications" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr>
                      <Th>Application No</Th>
                      <Th>Applicant</Th>
                      <Th>DOB</Th>
                      <Th>Previous School</Th>
                      <Th>Status</Th>
                      <Th align="right">Actions</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.admissions as Record<string, string>[]) || []).map((a) => (
                      <tr key={a.id} className="hover:bg-card-muted/40">
                        <td className="px-3.5 py-2.5 font-mono font-medium">{a.application_number}</td>
                        <td className="px-3.5 py-2.5 font-medium">{a.first_name_en} {a.last_name_en}</td>
                        <td className="px-3.5 py-2.5 tabular-nums">{a.date_of_birth}</td>
                        <td className="px-3.5 py-2.5 text-fg-muted">{a.previous_school || "-"}</td>
                        <td className="px-3.5 py-2.5"><Badge dot tone={a.status === "ACCEPTED" || a.status === "CONVERTED" ? "success" : "warning"}>{a.status}</Badge></td>
                        <td className="px-3.5 py-2.5 text-right space-x-1.5 whitespace-nowrap">
                          {(a.status === "SUBMITTED" || a.status === "UNDER_REVIEW") && (
                            <Button variant="secondary" className="h-7 px-2 text-xs" onClick={() => decideAdmission(a.id, "ACCEPTED")}>{tr("Accept")}</Button>
                          )}
                          {a.status === "ACCEPTED" && (
                            <Button className="h-7 px-2 text-xs" onClick={() => convertAdmission(a.id)}>{tr("Convert")}</Button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "academic" && (
            <div className="grid gap-5 lg:grid-cols-2">
              <Section title="Classes & Capacity" flush>
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Class</Th><Th align="right">Enrolled</Th><Th align="right">Capacity</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.classes as { id: string; name: string; active_students: number; capacity: number }[]) || []).map((c) => (
                      <tr key={c.id}><td className="px-3.5 py-2.5 font-semibold">{c.name}</td><td className="px-3.5 py-2.5 text-right tabular-nums">{c.active_students}</td><td className="px-3.5 py-2.5 text-right tabular-nums">{c.capacity}</td></tr>
                    ))}
                  </tbody>
                </table>
              </Section>
              <Section title="Subjects Catalogue" flush>
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Code</Th><Th>Subject (EN)</Th><Th>Subject (KM)</Th><Th>Type</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.subjects as Record<string, string>[]) || []).map((s) => (
                      <tr key={s.id}><td className="px-3.5 py-2.5 font-mono font-semibold">{s.code}</td><td className="px-3.5 py-2.5">{s.name_en}</td><td className="px-3.5 py-2.5 khmer-safe">{s.name_km || "-"}</td><td className="px-3.5 py-2.5"><Badge tone="info">{s.subject_type}</Badge></td></tr>
                    ))}
                  </tbody>
                </table>
              </Section>
            </div>
          )}

          {resource === "timetables" && (
            <Section
              title={((data.timetable as { version?: { name: string } })?.version?.name) || "Master Timetable"}
              description="Conflict-free weekly lesson schedule"
              flush
            >
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Day</Th><Th>Time</Th><Th>Class</Th><Th>Subject</Th><Th>Teacher</Th><Th>Room</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {(((data.timetable as { entries?: Record<string, string | number>[] })?.entries) || []).map((e) => (
                      <tr key={String(e.id)}>
                        <td className="px-3.5 py-2.5 font-medium">{["", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][Number(e.day_of_week)] || e.day_of_week}</td>
                        <td className="px-3.5 py-2.5 font-mono tabular-nums">{e.start_time}–{e.end_time}</td>
                        <td className="px-3.5 py-2.5 font-semibold">{e.class_name}</td>
                        <td className="px-3.5 py-2.5">{e.subject_name}</td>
                        <td className="px-3.5 py-2.5">{e.teacher_name}</td>
                        <td className="px-3.5 py-2.5 text-fg-muted">{e.classroom_name}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "attendance" && (
            <Section title="Attendance Sessions" description="Recorded daily and lesson attendance logs" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Date</Th><Th>Class</Th><Th>Mode</Th><Th>Recorded</Th><Th>Status</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.sessions as { id: string; session_date: string; class_name: string; session_type: string; status: string; records: unknown[] }[]) || []).map((s) => (
                      <tr key={s.id}>
                        <td className="px-3.5 py-2.5 font-mono tabular-nums">{s.session_date}</td>
                        <td className="px-3.5 py-2.5 font-semibold">{s.class_name}</td>
                        <td className="px-3.5 py-2.5">{s.session_type}</td>
                        <td className="px-3.5 py-2.5 tabular-nums">{s.records.length} students</td>
                        <td className="px-3.5 py-2.5"><Badge dot tone={s.status === "SUBMITTED" || s.status === "LOCKED" ? "success" : "warning"}>{s.status}</Badge></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "exams" && (
            <Section title="Result Batches & Publication Workflow" description="Draft → Submitted → Approved → Published" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Class</Th><Th>Subject</Th><Th>Term</Th><Th>Version</Th><Th>Status</Th><Th align="right">Actions</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.batches as Record<string, string | number>[]) || []).map((b) => (
                      <tr key={String(b.id)}>
                        <td className="px-3.5 py-2.5 font-semibold">{b.class_name}</td>
                        <td className="px-3.5 py-2.5">{b.subject_name}</td>
                        <td className="px-3.5 py-2.5">{b.term_name}</td>
                        <td className="px-3.5 py-2.5 tabular-nums">v{b.current_version}</td>
                        <td className="px-3.5 py-2.5"><Badge dot tone={b.status === "PUBLISHED" ? "success" : "warning"}>{String(b.status)}</Badge></td>
                        <td className="px-3.5 py-2.5 text-right space-x-1.5">
                          {b.status === "SUBMITTED" && <Button variant="secondary" className="h-7 px-2 text-xs" onClick={() => approveBatch(String(b.id))}>{tr("Approve")}</Button>}
                          {b.status === "APPROVED" && <Button className="h-7 px-2 text-xs" onClick={() => publishBatch(String(b.id))}>{tr("Publish")}</Button>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "finance" && (
            <div className="space-y-5">
              <Section title="Student Invoices" description="Derived balances reconciled from posted allocations and adjustments" flush>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="border-b border-border bg-card-muted/50">
                      <tr><Th>Invoice No</Th><Th>Student</Th><Th>Due Date</Th><Th align="right">Amount Due</Th><Th align="right">Paid</Th><Th align="right">Outstanding</Th><Th>Status</Th></tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {((data.invoices as Record<string, string | number | boolean>[]) || []).map((inv) => (
                        <tr key={String(inv.id)} className="hover:bg-card-muted/40">
                          <td className="px-3.5 py-2.5 font-mono font-medium">{String(inv.invoice_number || "DRAFT")}</td>
                          <td className="px-3.5 py-2.5">{String(inv.student_name)}</td>
                          <td className="px-3.5 py-2.5 tabular-nums">{String(inv.due_date)}</td>
                          <td className="px-3.5 py-2.5 text-right tabular-nums">{formatMoney(Number(inv.amount_due))}</td>
                          <td className="px-3.5 py-2.5 text-right tabular-nums text-success">{formatMoney(Number(inv.amount_paid))}</td>
                          <td className="px-3.5 py-2.5 text-right font-semibold tabular-nums">{formatMoney(Number(inv.outstanding))}</td>
                          <td className="px-3.5 py-2.5">
                            <Badge dot tone={inv.status === "PAID" ? "success" : inv.is_overdue ? "danger" : "warning"}>
                              {String(inv.status)}
                            </Badge>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>

              <Section title="Posted Payments & Receipts" description="Download localized A5 receipts (EN / KM / ZH)" flush>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="border-b border-border bg-card-muted/50">
                      <tr><Th>Receipt No</Th><Th>Date</Th><Th>Student</Th><Th>Method</Th><Th align="right">Amount</Th><Th>Status</Th><Th align="right">Receipt</Th></tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {((data.payments as Record<string, string | number>[]) || []).map((p) => (
                        <tr key={String(p.id)}>
                          <td className="px-3.5 py-2.5 font-mono font-medium">{p.receipt_number}</td>
                          <td className="px-3.5 py-2.5 tabular-nums">{p.payment_date}</td>
                          <td className="px-3.5 py-2.5">{p.student_name}</td>
                          <td className="px-3.5 py-2.5">{p.method}</td>
                          <td className="px-3.5 py-2.5 text-right font-semibold tabular-nums">{formatMoney(Number(p.amount))}</td>
                          <td className="px-3.5 py-2.5"><Badge dot tone={p.status === "POSTED" ? "success" : "danger"}>{String(p.status)}</Badge></td>
                          <td className="px-3.5 py-2.5 text-right">
                            <Button
                              variant="secondary"
                              className="h-7 px-2 text-xs"
                              onClick={() => downloadFile(`/api/v1/payments/${p.id}/receipt?locale=${locale}`, `receipt-${p.receipt_number}-${locale}.pdf`)}
                            >
                              <Download className="h-3 w-3" />
                              PDF
                            </Button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>
            </div>
          )}

          {resource === "staff" && (
            <Section title="Teachers & Staff Directory" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Staff No</Th><Th>Name</Th><Th>Position</Th><Th>Department</Th><Th>Teaching</Th><Th>Status</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.staff as Record<string, string | boolean>[]) || []).map((s) => (
                      <tr key={String(s.id)}>
                        <td className="px-3.5 py-2.5 font-mono font-semibold">{String(s.staff_number)}</td>
                        <td className="px-3.5 py-2.5 font-medium">{String(s.first_name_en)} {String(s.last_name_en)}</td>
                        <td className="px-3.5 py-2.5">{String(s.position)}</td>
                        <td className="px-3.5 py-2.5 text-fg-muted">{String(s.department || "-")}</td>
                        <td className="px-3.5 py-2.5"><Badge tone={s.is_teaching_eligible ? "info" : "neutral"}>{s.is_teaching_eligible ? "Yes" : "No"}</Badge></td>
                        <td className="px-3.5 py-2.5"><Badge dot tone="success">{String(s.employment_status)}</Badge></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {resource === "comms" && (
            <div className="space-y-5">
              <Section title="School Announcements" description="Published notices appear live on the Public & Parent Portal" flush>
                <div className="divide-y divide-border">
                  {((data.announcements as Record<string, string>[]) || []).map((a) => (
                    <div key={a.id} className="p-4 flex items-start justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-sm font-semibold text-fg khmer-safe">{a.title_en}</h3>
                          <Badge tone={a.priority === "HIGH" ? "warning" : "info"}>{a.priority}</Badge>
                        </div>
                        <p className="mt-1 text-xs text-fg-muted khmer-safe">{a.body_en}</p>
                      </div>
                      <Badge dot tone="success">{a.status}</Badge>
                    </div>
                  ))}
                </div>
              </Section>

              <Section title="Issued Certificates & Documents Register" flush>
                <table className="w-full text-xs">
                  <thead className="border-b border-border bg-card-muted/50">
                    <tr><Th>Serial No</Th><Th>Type</Th><Th>Student</Th><Th>Verification Code</Th><Th>Status</Th><Th align="right">PDF</Th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {((data.docs as Record<string, string>[]) || []).map((d) => (
                      <tr key={d.id}>
                        <td className="px-3.5 py-2.5 font-mono font-medium">{d.serial_number}</td>
                        <td className="px-3.5 py-2.5">{d.document_type}</td>
                        <td className="px-3.5 py-2.5">{d.student_name}</td>
                        <td className="px-3.5 py-2.5 font-mono text-primary">{d.verification_code}</td>
                        <td className="px-3.5 py-2.5"><Badge dot tone={d.status === "VALID" ? "success" : "danger"}>{d.status}</Badge></td>
                        <td className="px-3.5 py-2.5 text-right">
                          <Button variant="secondary" className="h-7 px-2 text-xs" onClick={() => downloadFile(`/api/v1/issued-documents/${d.id}/file?locale=${locale}`, `${d.serial_number}.pdf`)}>
                            <Download className="h-3 w-3" /> PDF
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Section>
            </div>
          )}
        </div>
      )}

      {/* Modals for Create Actions */}
      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title={resource === "students" ? "Register New Student" : resource === "finance" ? "Record Fee Payment" : "Publish Announcement"}
      >
        {resource === "students" && (
          <form onSubmit={registerStudent} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <Input value={stuForm.first_name_en} onChange={(e) => setStuForm({ ...stuForm, first_name_en: e.target.value })} placeholder={tr("First name (EN)")} required />
              <Input value={stuForm.last_name_en} onChange={(e) => setStuForm({ ...stuForm, last_name_en: e.target.value })} placeholder={tr("Last name (EN)")} required />
              <Input value={stuForm.first_name_km} onChange={(e) => setStuForm({ ...stuForm, first_name_km: e.target.value })} placeholder={tr("First name (KM)")} />
              <Input value={stuForm.last_name_km} onChange={(e) => setStuForm({ ...stuForm, last_name_km: e.target.value })} placeholder={tr("Last name (KM)")} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <Input type="date" value={stuForm.date_of_birth} onChange={(e) => setStuForm({ ...stuForm, date_of_birth: e.target.value })} required />
              <Select
                value={stuForm.gender}
                onChange={(v) => setStuForm({ ...stuForm, gender: v })}
                options={[{ value: "FEMALE", label: "Female" }, { value: "MALE", label: "Male" }]}
              />
            </div>
            <Input value={stuForm.guardian_name} onChange={(e) => setStuForm({ ...stuForm, guardian_name: e.target.value })} placeholder={tr("Primary guardian full name")} required />
            <Input value={stuForm.guardian_phone} onChange={(e) => setStuForm({ ...stuForm, guardian_phone: e.target.value })} placeholder={tr("Primary guardian phone")} required />
            <div className="flex justify-end gap-2 pt-2">
              <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>{tr("Cancel")}</Button>
              <Button type="submit">{tr("Register Student")}</Button>
            </div>
          </form>
        )}

        {resource === "finance" && (
          <form onSubmit={recordPayment} className="space-y-3">
            <div>
              <label className="mb-1 block text-xs text-fg-muted">{tr("Student")}</label>
              <Select
                className="w-full"
                value={payForm.student_id}
                onChange={(v) => setPayForm({ ...payForm, student_id: v })}
                options={((data.students as { id: string; first_name_en: string; last_name_en: string; student_number: string }[]) || []).map((s) => ({
                  value: s.id,
                  label: `${s.student_number} — ${s.first_name_en} ${s.last_name_en}`,
                }))}
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <Input value={payForm.amount} onChange={(e) => setPayForm({ ...payForm, amount: e.target.value })} placeholder={tr("Amount (USD)")} required />
              <Select
                value={payForm.method}
                onChange={(v) => setPayForm({ ...payForm, method: v })}
                options={[
                  { value: "KHQR", label: "KHQR" },
                  { value: "BANK_TRANSFER", label: "Bank Transfer" },
                  { value: "CASH", label: "Cash" },
                  { value: "CARD", label: "Card" },
                ]}
              />
            </div>
            <Input value={payForm.payer_name} onChange={(e) => setPayForm({ ...payForm, payer_name: e.target.value })} placeholder={tr("Payer name")} required />
            <Input value={payForm.external_reference} onChange={(e) => setPayForm({ ...payForm, external_reference: e.target.value })} placeholder={tr("Bank / KHQR reference (optional)")} />
            <div className="flex justify-end gap-2 pt-2">
              <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>{tr("Cancel")}</Button>
              <Button type="submit">{tr("Post Payment")}</Button>
            </div>
          </form>
        )}

        {resource === "comms" && (
          <form onSubmit={createAnnouncement} className="space-y-3">
            <Input value={annForm.title_en} onChange={(e) => setAnnForm({ ...annForm, title_en: e.target.value })} placeholder={tr("Announcement title (English)")} required />
            <Input value={annForm.title_km} onChange={(e) => setAnnForm({ ...annForm, title_km: e.target.value })} placeholder={tr("Announcement title (Khmer)")} />
            <textarea
              value={annForm.body_en}
              onChange={(e) => setAnnForm({ ...annForm, body_en: e.target.value })}
              placeholder={tr("Message body...")}
              rows={4}
              required
              className="w-full rounded-lg border border-border bg-card p-3 text-sm text-fg outline-none focus:border-primary"
            />
            <div className="flex justify-end gap-2 pt-2">
              <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>{tr("Cancel")}</Button>
              <Button type="submit">{tr("Publish")}</Button>
            </div>
          </form>
        )}
      </Modal>
    </AppShell>
  );
}
