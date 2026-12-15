"use client";

import React, { useMemo, useState } from "react";
import { ShieldCheck, Save } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Badge, Button, Tooltip } from "@/components/ui";
import { tr } from "@/lib/i18n";

export interface RbacRole {
  id: string;
  code: string;
  name_en: string;
  name_km?: string;
  default_scope: string;
  is_system: boolean;
  permissions: string[];
  user_count: number;
}

export interface RbacModule {
  key: string;
  label: string;
  domain: string;
  perms: Record<string, string[]>;
}

const FLAGS = ["view", "create", "update", "delete", "approve", "export", "extra", "manage"] as const;
const FLAG_SHORT: Record<string, string> = {
  view: "V",
  create: "C",
  update: "U",
  delete: "D",
  approve: "A",
  export: "X",
  extra: "E",
  manage: "M",
};

function computeTier(rolePerms: Set<string>, mod: RbacModule): { code: string; tone: "success" | "info" | "warning" | "neutral"; tip: string } {
  const activeFlags = FLAGS.filter((f) => (mod.perms[f] || []).some((p) => rolePerms.has(p)));
  if (activeFlags.length === 0) return { code: "—", tone: "neutral", tip: "No access" };
  const tip = activeFlags.map((f) => `${FLAG_SHORT[f]} (${f})`).join(", ");
  if (activeFlags.includes("manage")) return { code: "M", tone: "success", tip };
  if (activeFlags.includes("approve")) return { code: "A", tone: "warning", tip };
  if (activeFlags.includes("create") || activeFlags.includes("update") || activeFlags.includes("delete")) return { code: "W", tone: "info", tip };
  return { code: "V", tone: "neutral", tip };
}

export function RbacMatrixPanel({
  roles,
  modules,
  onReload,
}: {
  roles: RbacRole[];
  modules: RbacModule[];
  onReload: () => void;
}) {
  const [view, setView] = useState<"matrix" | "editor" | "directory">("matrix");
  const [selectedRoleId, setSelectedRoleId] = useState<string>(roles[0]?.id || "");
  const [draftPerms, setDraftPerms] = useState<Set<string>>(() => new Set(roles[0]?.permissions || []));
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  const selectedRole = useMemo(() => roles.find((r) => r.id === selectedRoleId) || roles[0], [roles, selectedRoleId]);

  const selectRole = (r: RbacRole) => {
    setSelectedRoleId(r.id);
    setDraftPerms(new Set(r.permissions));
    setMsg("");
  };

  const toggleFlag = (mod: RbacModule, flag: string) => {
    const permList = mod.perms[flag] || [];
    if (!permList.length) return;
    setDraftPerms((prev) => {
      const next = new Set(prev);
      const hasAny = permList.some((p) => next.has(p));
      for (const p of permList) {
        if (hasAny) next.delete(p);
        else next.add(p);
      }
      return next;
    });
  };

  const applyPreset = (mod: RbacModule, preset: "none" | "view" | "edit" | "full") => {
    setDraftPerms((prev) => {
      const next = new Set(prev);
      for (const f of FLAGS) {
        for (const p of mod.perms[f] || []) next.delete(p);
      }
      if (preset === "view") {
        for (const p of mod.perms.view || []) next.add(p);
      } else if (preset === "edit") {
        for (const f of ["view", "create", "update"] as const) {
          for (const p of mod.perms[f] || []) next.add(p);
        }
      } else if (preset === "full") {
        for (const f of FLAGS) {
          for (const p of mod.perms[f] || []) next.add(p);
        }
      }
      return next;
    });
  };

  const saveRole = async () => {
    if (!selectedRole) return;
    setSaving(true);
    setMsg("");
    try {
      await apiFetch(`/api/v1/roles/${selectedRole.id}/permissions`, {
        method: "PUT",
        body: JSON.stringify({ permission_codes: Array.from(draftPerms), reason: "Updated via RBAC Matrix Editor" }),
      });
      setMsg(tr("Role permissions saved"));
      onReload();
    } catch (e: unknown) {
      setMsg(e instanceof Error ? e.message : "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  const totalUniquePerms = useMemo(() => {
    const s = new Set<string>();
    for (const m of modules) {
      for (const list of Object.values(m.perms)) list.forEach((p) => s.add(p));
    }
    return Math.max(s.size, 1);
  }, [modules]);

  return (
    <div className="space-y-4">
      {/* 3-View Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded-xl border border-border bg-card-muted p-1">
          {[
            { id: "matrix", label: "Cross-Role Matrix" },
            { id: "editor", label: "Role Editor" },
            { id: "directory", label: "Role Directory" },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setView(tab.id as "matrix" | "editor" | "directory")}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                view === tab.id ? "bg-card text-fg shadow-xs" : "text-fg-muted hover:text-fg"
              }`}
            >
              {tr(tab.label)}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 text-[11px] text-fg-muted">
          <Badge tone="success">M = Manage</Badge>
          <Badge tone="warning">A = Approve</Badge>
          <Badge tone="info">W = Write</Badge>
          <Badge tone="neutral">V = View</Badge>
        </div>
      </div>

      {/* View 1: Cross-Role Matrix Grid */}
      {view === "matrix" && (
        <div className="overflow-x-auto rounded-xl border border-border">
          <table className="w-full text-xs">
            <thead className="border-b border-border bg-card-muted/60">
              <tr>
                <th className="sticky left-0 z-10 bg-card-muted px-3.5 py-2.5 text-left font-semibold text-fg">
                  {tr("Module")}
                </th>
                {roles.map((r) => (
                  <th key={r.id} className="px-2.5 py-2.5 text-center font-semibold text-fg whitespace-nowrap">
                    {r.code}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {modules.map((mod) => (
                <tr key={mod.key} className="hover:bg-card-muted/40">
                  <td className="sticky left-0 z-10 bg-card px-3.5 py-2 font-medium text-fg whitespace-nowrap">
                    <div>{tr(mod.label)}</div>
                    <div className="text-[10px] text-fg-muted">{tr(mod.domain)}</div>
                  </td>
                  {roles.map((r) => {
                    const tier = computeTier(new Set(r.permissions), mod);
                    return (
                      <td key={r.id} className="px-2.5 py-2 text-center">
                        <Tooltip content={`${r.code}: ${tier.tip}`}>
                          <Badge tone={tier.tone}>{tier.code}</Badge>
                        </Tooltip>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* View 2: Inline 2-Pane Role Editor */}
      {view === "editor" && selectedRole && (
        <div className="grid gap-4 lg:grid-cols-12">
          <div className="space-y-1.5 lg:col-span-4">
            {roles.map((r) => {
              const pct = Math.min(100, Math.round((r.permissions.length / totalUniquePerms) * 100));
              const active = r.id === selectedRole.id;
              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => selectRole(r)}
                  className={`w-full rounded-xl border p-3 text-left transition ${
                    active ? "border-primary bg-accent/60" : "border-border bg-card hover:bg-card-muted"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-fg">{r.name_en}</span>
                    <Badge tone="info">{r.default_scope}</Badge>
                  </div>
                  <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-card-muted">
                    <div className="h-full rounded-full bg-primary" style={{ width: `${pct}%` }} />
                  </div>
                  <div className="mt-1 flex justify-between text-[10px] text-fg-muted tabular-nums">
                    <span>{r.code}</span>
                    <span>{r.permissions.length} {tr("permissions")}</span>
                  </div>
                </button>
              );
            })}
          </div>

          <div className="space-y-3 lg:col-span-8">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border bg-card-muted/40 px-4 py-2.5">
              <div>
                <div className="text-sm font-semibold text-fg">{selectedRole.name_en}</div>
                <div className="text-xs text-fg-muted">{tr("Scope")}: {selectedRole.default_scope}</div>
              </div>
              <div className="flex items-center gap-2">
                {msg && <span className="text-xs font-medium text-success">{msg}</span>}
                <Button onClick={saveRole} disabled={saving}>
                  <Save className="h-3.5 w-3.5" />
                  {saving ? tr("Saving...") : tr("Save Permissions")}
                </Button>
              </div>
            </div>

            <div className="overflow-x-auto rounded-xl border border-border">
              <table className="w-full text-xs">
                <thead className="border-b border-border bg-card-muted/60">
                  <tr>
                    <th className="px-3 py-2 text-left font-semibold">{tr("Module")}</th>
                    <th className="px-3 py-2 text-left font-semibold">{tr("Capabilities")}</th>
                    <th className="px-3 py-2 text-right font-semibold">{tr("Presets")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {modules.map((mod) => (
                    <tr key={mod.key}>
                      <td className="px-3 py-2 font-medium text-fg whitespace-nowrap">{tr(mod.label)}</td>
                      <td className="px-3 py-2">
                        <div className="flex flex-wrap gap-1">
                          {FLAGS.map((flag) => {
                            const plist = mod.perms[flag] || [];
                            if (!plist.length) return null;
                            const on = plist.some((p) => draftPerms.has(p));
                            return (
                              <Tooltip key={flag} content={`${flag}: ${plist.join(", ")}`}>
                                <button
                                  type="button"
                                  onClick={() => toggleFlag(mod, flag)}
                                  className={`h-6 w-7 rounded-md border text-[11px] font-bold transition ${
                                    on
                                      ? "border-primary bg-primary text-primary-fg"
                                      : "border-border bg-card text-fg-muted hover:bg-card-muted"
                                  }`}
                                >
                                  {FLAG_SHORT[flag]}
                                </button>
                              </Tooltip>
                            );
                          })}
                        </div>
                      </td>
                      <td className="px-3 py-2 text-right whitespace-nowrap">
                        <div className="inline-flex gap-1">
                          {(["none", "view", "edit", "full"] as const).map((p) => (
                            <button
                              key={p}
                              type="button"
                              onClick={() => applyPreset(mod, p)}
                              className="rounded border border-border px-1.5 py-0.5 text-[10px] text-fg-muted hover:bg-card-muted hover:text-fg"
                            >
                              {tr(p)}
                            </button>
                          ))}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* View 3: Role Directory with Coverage Bars */}
      {view === "directory" && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {roles.map((r) => {
            const pct = Math.min(100, Math.round((r.permissions.length / totalUniquePerms) * 100));
            return (
              <div key={r.id} className="rounded-xl border border-border bg-card p-4 space-y-2.5">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-1.5 text-sm font-semibold text-fg">
                      <ShieldCheck className="h-4 w-4 text-primary" />
                      {r.name_en}
                    </div>
                    <div className="text-xs text-fg-muted">{r.code} • {r.default_scope}</div>
                  </div>
                  <Badge tone="info">{r.user_count} {tr("users")}</Badge>
                </div>
                <div>
                  <div className="mb-1 flex justify-between text-[11px] text-fg-muted tabular-nums">
                    <span>{tr("Coverage")}</span>
                    <span>{pct}% ({r.permissions.length})</span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-card-muted">
                    <div className="h-full rounded-full bg-primary" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
