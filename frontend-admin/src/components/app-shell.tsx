"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bell,
  BookOpen,
  Building2,
  Calendar,
  Check,
  ChevronDown,
  ClipboardCheck,
  CreditCard,
  FileCheck,
  FileSpreadsheet,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Maximize2,
  Megaphone,
  Moon,
  PanelLeft,
  Plus,
  Search,
  Settings,
  Sun,
  UserCircle,
  Users,
  Briefcase,
} from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { Modal, Tooltip, useDismissPopover } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface NavItem {
  href: string;
  label: string;
  icon: React.FC<{ className?: string }>;
  perm?: string;
  group: string;
}

const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard, group: "Overview" },
  { href: "/ops/admissions", label: "Admissions", icon: FileCheck, perm: "admission.view", group: "Students" },
  { href: "/ops/students", label: "Students & Guardians", icon: GraduationCap, perm: "student.view", group: "Students" },
  { href: "/ops/academic", label: "Academic Structure", icon: BookOpen, perm: "academic.view", group: "Academics" },
  { href: "/ops/timetables", label: "Timetables", icon: Calendar, perm: "timetable.view", group: "Academics" },
  { href: "/ops/attendance", label: "Attendance", icon: ClipboardCheck, perm: "attendance.view", group: "Academics" },
  { href: "/ops/exams", label: "Assessments & Grades", icon: FileSpreadsheet, perm: "result.view", group: "Academics" },
  { href: "/ops/finance", label: "Fees & Payments", icon: CreditCard, perm: "invoice.view", group: "Finance" },
  { href: "/ops/staff", label: "Teachers & Staff", icon: Briefcase, perm: "staff.view", group: "Operations" },
  { href: "/ops/comms", label: "Announcements & Docs", icon: Megaphone, perm: "announcement.view", group: "Operations" },
  { href: "/reports", label: "Reports & Ledger", icon: FileSpreadsheet, group: "Governance" },
  { href: "/settings", label: "Settings & RBAC", icon: Settings, perm: "settings.view", group: "Governance" },
];

const ACCENTS = [
  { id: "blue", color: "#2563eb" },
  { id: "emerald", color: "#059669" },
  { id: "violet", color: "#7c3aed" },
  { id: "amber", color: "#d97706" },
  { id: "rose", color: "#e11d48" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, can, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const [collapsed, setCollapsed] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQ, setSearchQ] = useState("");
  const [quickOpen, setQuickOpen] = useState(false);
  const [campusOpen, setCampusOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const [dark, setDark] = useState(false);
  const [accent, setAccent] = useState("blue");
  const [fontSize, setFontSize] = useState("md");
  const [schools, setSchools] = useState<{ id: string; code: string; name_en: string; name_km?: string }[]>([]);
  const [activeCampus, setActiveCampus] = useState<string>("");
  const [notifs, setNotifs] = useState<{ id: string; title: string; body: string; link_path?: string; read_at?: string | null }[]>([]);

  const sidebarRef = useRef<HTMLDivElement>(null);
  const quickRef = useRef<HTMLDivElement>(null);
  const campusRef = useRef<HTMLDivElement>(null);
  const notifRef = useRef<HTMLDivElement>(null);
  const userRef = useRef<HTMLDivElement>(null);

  useDismissPopover(quickOpen, () => setQuickOpen(false), quickRef);
  useDismissPopover(campusOpen, () => setCampusOpen(false), campusRef);
  useDismissPopover(notifOpen, () => setNotifOpen(false), notifRef);
  useDismissPopover(userOpen, () => setUserOpen(false), userRef);

  // Restore sidebar scroll position across route transitions
  useEffect(() => {
    const saved = sessionStorage.getItem("sms_sidebar_scroll");
    if (saved && sidebarRef.current) {
      sidebarRef.current.scrollTop = Number(saved);
    }
  }, [pathname]);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    setAccent(document.documentElement.getAttribute("data-accent") || "blue");
    setFontSize(document.documentElement.getAttribute("data-font-size") || "md");

    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((o) => !o);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (!user) return;
    apiFetch<{ id: string; code: string; name_en: string; name_km?: string }[]>("/api/v1/system/schools")
      .then((list) => {
        setSchools(list);
        setActiveCampus(user.school?.code || list[0]?.code || "BMC-MAIN");
      })
      .catch(() => {});
    apiFetch<{ id: string; title: string; body: string; link_path?: string; read_at?: string | null }[]>("/api/v1/notifications")
      .then(setNotifs)
      .catch(() => {});
  }, [user]);

  const visibleNav = useMemo(
    () => NAV_ITEMS.filter((n) => !n.perm || can(n.perm) || user?.roles.includes("SYSADMIN")),
    [can, user]
  );

  const groupedNav = useMemo(() => {
    const map: Record<string, NavItem[]> = {};
    for (const item of visibleNav) {
      (map[item.group] ||= []).push(item);
    }
    return Object.entries(map);
  }, [visibleNav]);

  const unreadCount = notifs.filter((n) => !n.read_at).length;

  const toggleTheme = (isDark: boolean) => {
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
    localStorage.setItem("sms_admin_theme", isDark ? "dark" : "light");
  };

  const applyAccent = (acc: string) => {
    setAccent(acc);
    document.documentElement.setAttribute("data-accent", acc);
    localStorage.setItem("sms_admin_accent", acc);
  };

  const applyFontSize = (fs: string) => {
    setFontSize(fs);
    document.documentElement.setAttribute("data-font-size", fs);
    localStorage.setItem("sms_admin_font_size", fs);
  };

  const markAllRead = async () => {
    await apiFetch("/api/v1/notifications/read-all", { method: "POST" });
    setNotifs((prev) => prev.map((n) => ({ ...n, read_at: new Date().toISOString() })));
  };

  const currentSchool = schools.find((s) => s.code === activeCampus) || user?.school;
  const initials = (user?.display_name || "AD")
    .split(" ")
    .slice(0, 2)
    .map((p) => p[0])
    .join("")
    .toUpperCase();

  return (
    <div className="flex min-h-screen bg-bg text-fg">
      {/* Sticky 100vh Collapsible Sidebar */}
      <aside
        className={`sticky top-0 flex h-screen shrink-0 flex-col border-r border-border bg-card transition-all duration-200 ${
          collapsed ? "w-[68px]" : "w-64"
        }`}
      >
        {/* Brand */}
        <div className="flex h-14 items-center gap-2.5 border-b border-border px-3.5">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-primary text-primary-fg font-bold">
            <GraduationCap className="h-5 w-5" />
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <div className="truncate text-sm font-bold tracking-tight text-fg">SMS-BMC</div>
              <div className="truncate text-[11px] text-fg-muted khmer-safe">{tr("School Console")}</div>
            </div>
          )}
        </div>

        {/* Scroll-Preserved Nav */}
        <div
          ref={sidebarRef}
          onScroll={(e) => sessionStorage.setItem("sms_sidebar_scroll", String(e.currentTarget.scrollTop))}
          className="flex-1 overflow-y-auto px-2.5 py-3 space-y-4"
        >
          {groupedNav.map(([group, items]) => (
            <div key={group}>
              {!collapsed && (
                <div className="mb-1.5 px-2.5 text-[10px] font-semibold uppercase tracking-wider text-fg-muted">
                  {tr(group)}
                </div>
              )}
              <div className="space-y-0.5">
                {items.map((item) => {
                  const active = pathname === item.href || pathname.startsWith(item.href + "/");
                  const Icon = item.icon;
                  const linkEl = (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`flex items-center gap-2.5 rounded-xl px-2.5 py-2 text-xs font-medium transition ${
                        active
                          ? "bg-accent text-primary font-semibold"
                          : "text-fg-muted hover:bg-card-muted hover:text-fg"
                      } ${collapsed ? "justify-center" : ""}`}
                    >
                      <Icon className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate khmer-safe">{tr(item.label)}</span>}
                    </Link>
                  );
                  return collapsed ? (
                    <Tooltip key={item.href} content={item.label}>
                      {linkEl}
                    </Tooltip>
                  ) : (
                    linkEl
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {/* Bottom-of-Sidebar Identity / Role / Campus Card */}
        <div className="border-t border-border p-2.5">
          <Link
            href="/account"
            className={`flex items-center gap-2.5 rounded-xl bg-card-muted/70 p-2 transition hover:bg-card-muted ${
              collapsed ? "justify-center" : ""
            }`}
          >
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-xs font-bold text-primary-fg">
              {initials}
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="truncate text-xs font-semibold text-fg">{user?.display_name || "Staff"}</div>
                <div className="truncate text-[10px] text-fg-muted">
                  {user?.roles?.join(", ")} • {activeCampus || "BMC-MAIN"}
                </div>
              </div>
            )}
          </Link>
        </div>
      </aside>

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Single-Line Top Bar */}
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between gap-2 border-b border-border bg-card/95 px-4 backdrop-blur-xs">
          <div className="flex items-center gap-2 min-w-0">
            <Tooltip content={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
              <button
                type="button"
                onClick={() => setCollapsed((c) => !c)}
                className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-card text-fg-muted hover:bg-card-muted hover:text-fg shrink-0"
              >
                <PanelLeft className="h-4 w-4" />
              </button>
            </Tooltip>

            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="inline-flex h-8 items-center gap-2 whitespace-nowrap shrink-0 rounded-lg border border-border bg-card-muted/60 px-3 text-xs text-fg-muted hover:border-primary/40 hover:text-fg"
            >
              <Search className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">{tr("Search...")}</span>
              <kbd className="rounded border border-border bg-card px-1.5 py-0.5 text-[10px] font-mono">Ctrl+K</kbd>
            </button>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {/* Quick Create (+) */}
            <div ref={quickRef} className="relative">
              <Tooltip content="Quick create">
                <button
                  type="button"
                  onClick={() => setQuickOpen((o) => !o)}
                  className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-fg hover:opacity-95 shrink-0"
                >
                  <Plus className="h-4 w-4" />
                </button>
              </Tooltip>
              {quickOpen && (
                <div className="absolute right-0 mt-1.5 w-52 rounded-xl border border-border bg-card p-1.5 shadow-xl z-50">
                  {[
                    { label: "Register Student", href: "/ops/students" },
                    { label: "Record Attendance", href: "/ops/attendance" },
                    { label: "Record Payment", href: "/ops/finance" },
                    { label: "New Announcement", href: "/ops/comms" },
                  ].map((q) => (
                    <button
                      key={q.href}
                      type="button"
                      onClick={() => {
                        setQuickOpen(false);
                        router.push(q.href);
                      }}
                      className="flex w-full items-center rounded-lg px-2.5 py-1.5 text-left text-xs text-fg hover:bg-card-muted khmer-safe"
                    >
                      {tr(q.label)}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Custom Campus / Branch Switcher Popover */}
            <div ref={campusRef} className="relative hidden md:block">
              <button
                type="button"
                onClick={() => setCampusOpen((o) => !o)}
                className="inline-flex h-8 items-center gap-1.5 whitespace-nowrap shrink-0 rounded-full border border-border bg-card px-2.5 text-xs font-medium text-fg hover:bg-card-muted"
              >
                <Building2 className="h-3.5 w-3.5 text-primary" />
                <span className="rounded bg-accent px-1.5 py-0.5 text-[10px] font-bold text-primary">
                  {currentSchool?.code || "BMC-MAIN"}
                </span>
                <span className="max-w-[130px] truncate khmer-safe">{currentSchool?.name_en || "Main Campus"}</span>
                <ChevronDown className="h-3 w-3 text-fg-muted" />
              </button>
              {campusOpen && (
                <div role="listbox" className="absolute right-0 mt-1.5 w-64 rounded-xl border border-border bg-card p-1 shadow-xl z-50">
                  {schools.map((s) => (
                    <button
                      key={s.id}
                      type="button"
                      role="option"
                      aria-selected={s.code === activeCampus}
                      onClick={() => {
                        setActiveCampus(s.code);
                        setCampusOpen(false);
                      }}
                      className={`flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs ${
                        s.code === activeCampus ? "bg-accent text-primary font-medium" : "text-fg hover:bg-card-muted"
                      }`}
                    >
                      <div className="min-w-0">
                        <div className="font-semibold">{s.code}</div>
                        <div className="truncate text-[11px] opacity-80 khmer-safe">{s.name_en}</div>
                      </div>
                      {s.code === activeCampus && <Check className="h-3.5 w-3.5 shrink-0" />}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Exchange Rate Pill */}
            <span className="hidden xl:inline-flex h-8 items-center whitespace-nowrap shrink-0 rounded-full border border-border bg-card-muted px-2.5 text-[11px] font-medium text-fg-muted tabular-nums">
              1 USD = 4,100 ៛
            </span>

            {/* Country Flag SVG Dropdown */}
            <LanguageSwitcher />

            {/* Notifications Dropdown */}
            <div ref={notifRef} className="relative">
              <Tooltip content="Notifications">
                <button
                  type="button"
                  onClick={() => setNotifOpen((o) => !o)}
                  className="relative inline-flex h-8 w-8 items-center justify-center rounded-full border border-border bg-card text-fg-muted hover:bg-card-muted hover:text-fg shrink-0"
                >
                  <Bell className="h-4 w-4" />
                  {unreadCount > 0 && (
                    <span className="absolute -top-0.5 -right-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-danger px-1 text-[10px] font-bold text-white">
                      {unreadCount}
                    </span>
                  )}
                </button>
              </Tooltip>
              {notifOpen && (
                <div className="absolute right-0 mt-1.5 w-80 rounded-xl border border-border bg-card shadow-xl z-50">
                  <div className="flex items-center justify-between border-b border-border px-3.5 py-2.5">
                    <span className="text-xs font-semibold text-fg">{tr("Notifications")}</span>
                    {unreadCount > 0 && (
                      <button type="button" onClick={markAllRead} className="text-[11px] font-medium text-primary hover:underline">
                        {tr("Mark all read")}
                      </button>
                    )}
                  </div>
                  <div className="max-h-72 divide-y divide-border overflow-y-auto">
                    {notifs.length === 0 ? (
                      <div className="p-4 text-center text-xs text-fg-muted">{tr("All caught up")}</div>
                    ) : (
                      notifs.map((n) => (
                        <button
                          key={n.id}
                          type="button"
                          onClick={() => {
                            setNotifOpen(false);
                            if (n.link_path) router.push(n.link_path);
                          }}
                          className="block w-full px-3.5 py-2.5 text-left hover:bg-card-muted"
                        >
                          <div className="flex items-center gap-2">
                            {!n.read_at && <span className="h-1.5 w-1.5 rounded-full bg-primary shrink-0" />}
                            <span className="truncate text-xs font-medium text-fg">{n.title}</span>
                          </div>
                          <p className="mt-0.5 line-clamp-2 text-[11px] text-fg-muted">{n.body}</p>
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* User Menu */}
            <div ref={userRef} className="relative">
              <button
                type="button"
                onClick={() => setUserOpen((o) => !o)}
                className="inline-flex h-8 items-center gap-1.5 whitespace-nowrap shrink-0 rounded-full border border-border bg-card pl-1 pr-2.5 text-xs font-medium text-fg hover:bg-card-muted"
              >
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-primary-fg">
                  {initials}
                </span>
                <ChevronDown className="h-3 w-3 text-fg-muted" />
              </button>
              {userOpen && (
                <div className="absolute right-0 mt-1.5 w-64 rounded-xl border border-border bg-card p-2 shadow-xl z-50 space-y-2">
                  <div className="border-b border-border px-2 pb-2">
                    <div className="text-xs font-semibold text-fg">{user?.display_name}</div>
                    <div className="text-[11px] text-fg-muted">{user?.email || user?.username}</div>
                  </div>
                  {/* Theme */}
                  <div className="flex items-center justify-between px-2">
                    <span className="text-xs text-fg-muted">{tr("Theme")}</span>
                    <div className="flex gap-1">
                      <button
                        type="button"
                        onClick={() => toggleTheme(false)}
                        className={`rounded-lg p-1.5 ${!dark ? "bg-accent text-primary" : "text-fg-muted hover:bg-card-muted"}`}
                      >
                        <Sun className="h-3.5 w-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => toggleTheme(true)}
                        className={`rounded-lg p-1.5 ${dark ? "bg-accent text-primary" : "text-fg-muted hover:bg-card-muted"}`}
                      >
                        <Moon className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                  {/* Accents */}
                  <div className="flex items-center justify-between px-2">
                    <span className="text-xs text-fg-muted">{tr("Accent")}</span>
                    <div className="flex gap-1.5">
                      {ACCENTS.map((a) => (
                        <button
                          key={a.id}
                          type="button"
                          onClick={() => applyAccent(a.id)}
                          style={{ backgroundColor: a.color }}
                          className={`h-4 w-4 rounded-full ${accent === a.id ? "ring-2 ring-fg ring-offset-2 ring-offset-card" : ""}`}
                        />
                      ))}
                    </div>
                  </div>
                  {/* Font Size */}
                  <div className="flex items-center justify-between px-2">
                    <span className="text-xs text-fg-muted">{tr("Text Size")}</span>
                    <div className="flex gap-1">
                      {["sm", "md", "lg", "xl"].map((fs) => (
                        <button
                          key={fs}
                          type="button"
                          onClick={() => applyFontSize(fs)}
                          className={`rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase ${
                            fontSize === fs ? "bg-accent text-primary" : "text-fg-muted hover:bg-card-muted"
                          }`}
                        >
                          {fs}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="border-t border-border pt-1.5 space-y-0.5">
                    <button
                      type="button"
                      onClick={() => {
                        if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
                        else document.exitFullscreen().catch(() => {});
                        setUserOpen(false);
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-fg hover:bg-card-muted"
                    >
                      <Maximize2 className="h-3.5 w-3.5 text-fg-muted" />
                      {tr("Toggle Fullscreen")}
                    </button>
                    <Link
                      href="/account"
                      onClick={() => setUserOpen(false)}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-fg hover:bg-card-muted"
                    >
                      <UserCircle className="h-3.5 w-3.5 text-fg-muted" />
                      {tr("My Account")}
                    </Link>
                    <button
                      type="button"
                      onClick={() => {
                        setUserOpen(false);
                        logout();
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-danger hover:bg-danger-soft"
                    >
                      <LogOut className="h-3.5 w-3.5" />
                      {tr("Sign Out")}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1440px] flex-1 p-5">{children}</main>
      </div>

      {/* Ctrl+K Global Search Modal */}
      <Modal open={searchOpen} onClose={() => setSearchOpen(false)} title="Quick Navigation">
        <input
          value={searchQ}
          onChange={(e) => setSearchQ(e.target.value)}
          placeholder={tr("Jump to a module...")}
          autoFocus
          className="mb-3 h-10 w-full rounded-xl border border-border bg-bg px-3 text-sm text-fg outline-none focus:border-primary"
        />
        <div className="space-y-1">
          {visibleNav
            .filter((n) => tr(n.label).toLowerCase().includes(searchQ.toLowerCase()))
            .map((n) => (
              <button
                key={n.href}
                type="button"
                onClick={() => {
                  setSearchOpen(false);
                  setSearchQ("");
                  router.push(n.href);
                }}
                className="flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm hover:bg-card-muted"
              >
                <span className="flex items-center gap-2.5">
                  <n.icon className="h-4 w-4 text-primary" />
                  <span className="khmer-safe">{tr(n.label)}</span>
                </span>
                <span className="text-xs text-fg-muted">{tr(n.group)}</span>
              </button>
            ))}
        </div>
      </Modal>
    </div>
  );
}
