"use client";

import React, { useEffect, useState } from "react";
import { Building2, Database, FileSearch, Save, Settings, ShieldCheck, Users } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { RbacMatrixPanel, RbacModule, RbacRole } from "@/components/settings/rbac-matrix-panel";
import { Badge, Button, Input, PageHeader, Section, StatCard, Th } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

type TabId = "profile" | "users" | "rbac" | "system" | "audit";

export default function SettingsPage() {
  const { user } = useAuth();
  const [tab, setTab] = useState<TabId>("profile");
  const [roles, setRoles] = useState<RbacRole[]>([]);
  const [modules, setModules] = useState<RbacModule[]>([]);
  const [users, setUsers] = useState<{ id: string; username: string; display_name: string; email?: string; status: string; mfa_enabled: boolean; roles: { code: string }[] }[]>([]);
  const [health, setHealth] = useState<{ integrations: Record<string, string>; counts: Record<string, number>; latest_backup?: string; sequences: { key: string; period: string; next_value: number; pattern: string }[] } | null>(null);
  const [audits, setAudits] = useState<{ id: number; occurred_at: string; actor_name: string; action: string; entity_type: string; outcome: string; reason?: string }[]>([]);
  const [schoolForm, setSchoolForm] = useState({ name_en: "", name_km: "", phone: "", email: "", address: "" });
  const [savedMsg, setSavedMsg] = useState("");

  const loadAll = () => {
    apiFetch<{ roles: RbacRole[]; modules: RbacModule[] }>("/api/v1/roles")
      .then((d) => {
        setRoles(d.roles);
        setModules(d.modules);
      })
      .catch(() => {});
    apiFetch<{ items: typeof users }>("/api/v1/users").then((d) => setUsers(d.items)).catch(() => {});
    apiFetch<typeof health>("/api/v1/system/health").then(setHealth).catch(() => {});
    apiFetch<{ items: typeof audits }>("/api/v1/audit-logs?page_size=30").then((d) => setAudits(d.items)).catch(() => {});
    apiFetch<{ name_en: string; name_km?: string; phone?: string; email?: string; address?: string }[]>("/api/v1/system/schools")
      .then((list) => {
        if (list[0]) {
          setSchoolForm({
            name_en: list[0].name_en || "",
            name_km: list[0].name_km || "",
            phone: list[0].phone || "",
            email: list[0].email || "",
            address: list[0].address || "",
          });
        }
      })
      .catch(() => {});
  };

  useEffect(() => {
    if (user) loadAll();
  }, [user]);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg("");
    await apiFetch("/api/v1/school-profile", { method: "PATCH", body: JSON.stringify(schoolForm) });
    setSavedMsg(tr("School profile updated — live on Public Portal"));
  };

  const tabs: { id: TabId; label: string; icon: React.FC<{ className?: string }>; count?: number }[] = [
    { id: "profile", label: "School Profile", icon: Building2 },
    { id: "users", label: "Users & Accounts", icon: Users, count: users.length },
    { id: "rbac", label: "RBAC Matrix", icon: ShieldCheck, count: roles.length },
    { id: "system", label: "System & Backup", icon: Database },
    { id: "audit", label: "Audit Trail", icon: FileSearch, count: audits.length },
  ];

  return (
    <AppShell>
      <PageHeader
        icon={<Settings className="h-5 w-5" />}
        title="System Settings & Governance"
        subtitle="School profile, user accounts, 3-view RBAC matrix, backups, and immutable audit trail"
      />

      {/* Top 4-Card KPI Strip */}
      <div className="mb-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Active Users" value={health?.counts?.users ?? users.length} icon={<Users className="h-4 w-4" />} tone="primary" />
        <StatCard label="Configured Roles" value={roles.length} icon={<ShieldCheck className="h-4 w-4" />} tone="info" />
        <StatCard label="Audit Log Events" value={health?.counts?.audit_logs ?? audits.length} icon={<FileSearch className="h-4 w-4" />} tone="success" />
        <StatCard
          label="Backup Status"
          value={health?.integrations?.PG_BACKUP || "PENDING"}
          subvalue={health?.latest_backup || "Daily pg_dump"}
          icon={<Database className="h-4 w-4" />}
          tone={health?.integrations?.PG_BACKUP === "UP" ? "success" : "warning"}
        />
      </div>

      {/* Categorized Icon Tab Rail */}
      <div className="mb-5 flex flex-wrap gap-2">
        {tabs.map((t) => {
          const Icon = t.icon;
          const active = tab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-xs font-medium transition ${
                active
                  ? "border-primary bg-accent text-primary"
                  : "border-border bg-card text-fg-muted hover:bg-card-muted hover:text-fg"
              }`}
            >
              <Icon className="h-4 w-4" />
              <span className="khmer-safe">{tr(t.label)}</span>
              {t.count !== undefined && (
                <span className="rounded-full bg-card-muted px-1.5 py-0.5 text-[10px] font-bold tabular-nums">{t.count}</span>
              )}
            </button>
          );
        })}
      </div>

      {tab === "profile" && (
        <Section title="School Identity & Contact Details" description="Changes immediately propagate to the Public Portal footer and PDF headers">
          <form onSubmit={saveProfile} className="grid gap-4 md:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("School Name (English)")}</label>
              <Input value={schoolForm.name_en} onChange={(e) => setSchoolForm({ ...schoolForm, name_en: e.target.value })} />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("School Name (Khmer)")}</label>
              <Input value={schoolForm.name_km} onChange={(e) => setSchoolForm({ ...schoolForm, name_km: e.target.value })} />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Phone")}</label>
              <Input value={schoolForm.phone} onChange={(e) => setSchoolForm({ ...schoolForm, phone: e.target.value })} />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Email")}</label>
              <Input value={schoolForm.email} onChange={(e) => setSchoolForm({ ...schoolForm, email: e.target.value })} />
            </div>
            <div className="md:col-span-2">
              <label className="mb-1 block text-xs font-medium text-fg-muted">{tr("Campus Address")}</label>
              <Input value={schoolForm.address} onChange={(e) => setSchoolForm({ ...schoolForm, address: e.target.value })} />
            </div>
            <div className="md:col-span-2 flex items-center justify-between">
              <span className="text-xs font-medium text-success">{savedMsg}</span>
              <Button type="submit">
                <Save className="h-4 w-4" />
                {tr("Save Profile")}
              </Button>
            </div>
          </form>
        </Section>
      )}

      {tab === "users" && (
        <Section title="User Directory" description="All active staff, student, and guardian accounts" flush>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead className="border-b border-border bg-card-muted/50">
                <tr>
                  <Th>Username</Th>
                  <Th>Display Name</Th>
                  <Th>Roles</Th>
                  <Th>MFA</Th>
                  <Th>Status</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {users.map((u) => (
                  <tr key={u.id} className="hover:bg-card-muted/40">
                    <td className="px-3.5 py-2.5 font-mono font-medium">{u.username}</td>
                    <td className="px-3.5 py-2.5">{u.display_name}</td>
                    <td className="px-3.5 py-2.5">
                      <div className="flex flex-wrap gap-1">
                        {u.roles.map((r) => (
                          <Badge key={r.code} tone="info">{r.code}</Badge>
                        ))}
                      </div>
                    </td>
                    <td className="px-3.5 py-2.5">
                      <Badge tone={u.mfa_enabled ? "success" : "neutral"}>{u.mfa_enabled ? "Enabled" : "Off"}</Badge>
                    </td>
                    <td className="px-3.5 py-2.5">
                      <Badge dot tone={u.status === "ACTIVE" ? "success" : "danger"}>{u.status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "rbac" && (
        <Section title="Role-Based Access Control Matrix" description="Compare, edit, and audit permissions across all 9 school roles">
          <RbacMatrixPanel roles={roles} modules={modules} onReload={loadAll} />
        </Section>
      )}

      {tab === "system" && (
        <div className="grid gap-4 lg:grid-cols-2">
          <Section title="Infrastructure & Integrations" description="Live health probes across services">
            <div className="grid gap-2.5 sm:grid-cols-2">
              {Object.entries(health?.integrations || {}).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between rounded-xl border border-border bg-card-muted/40 px-3.5 py-2.5">
                  <span className="text-xs font-semibold">{k}</span>
                  <Badge dot tone={v === "UP" ? "success" : "warning"}>{v}</Badge>
                </div>
              ))}
            </div>
          </Section>
          <Section title="Document Numbering Sequences" description="Concurrency-safe sequential counters" flush>
            <table className="w-full text-xs">
              <thead className="border-b border-border bg-card-muted/50">
                <tr>
                  <Th>Key</Th>
                  <Th>Period</Th>
                  <Th>Pattern</Th>
                  <Th align="right">Next</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(health?.sequences || []).map((s) => (
                  <tr key={`${s.key}-${s.period}`}>
                    <td className="px-3.5 py-2 font-semibold">{s.key}</td>
                    <td className="px-3.5 py-2 tabular-nums">{s.period}</td>
                    <td className="px-3.5 py-2 font-mono text-fg-muted">{s.pattern}</td>
                    <td className="px-3.5 py-2 text-right font-semibold tabular-nums">{s.next_value}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Section>
        </div>
      )}

      {tab === "audit" && (
        <Section title="Immutable Audit Trail" description="Append-only security and operational event log" flush>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead className="border-b border-border bg-card-muted/50">
                <tr>
                  <Th>Timestamp</Th>
                  <Th>Actor</Th>
                  <Th>Action</Th>
                  <Th>Entity</Th>
                  <Th>Outcome</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {audits.map((a) => (
                  <tr key={a.id} className="hover:bg-card-muted/40">
                    <td className="px-3.5 py-2 font-mono text-[11px] tabular-nums">{a.occurred_at.slice(0, 19).replace("T", " ")}</td>
                    <td className="px-3.5 py-2 font-medium">{a.actor_name}</td>
                    <td className="px-3.5 py-2 font-mono text-primary">{a.action}</td>
                    <td className="px-3.5 py-2">{a.entity_type}</td>
                    <td className="px-3.5 py-2">
                      <Badge dot tone={a.outcome === "SUCCESS" ? "success" : "danger"}>{a.outcome}</Badge>
                    </td>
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
