"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ChevronDown, Check, Search, X, ArrowUpDown } from "lucide-react";
import { tr } from "@/lib/i18n";

export function useDismissPopover(open: boolean, onClose: () => void, ref: React.RefObject<HTMLElement | null>) {
  useEffect(() => {
    if (!open) return;
    const onPointerDown = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) onClose();
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("mousedown", onPointerDown);
    document.addEventListener("keydown", onKeyDown, true);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown, true);
    };
  }, [open, onClose, ref]);
}

export function Tooltip({ content, children }: { content: string; children: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  const [coords, setCoords] = useState({ top: 0, left: 0 });
  const triggerRef = useRef<HTMLSpanElement>(null);

  const show = () => {
    if (!triggerRef.current) return;
    const rect = triggerRef.current.getBoundingClientRect();
    const top = rect.top > 44 ? rect.top - 8 : rect.bottom + 8;
    const left = Math.min(Math.max(rect.left + rect.width / 2, 72), window.innerWidth - 72);
    setCoords({ top, left });
    setOpen(true);
  };

  return (
    <span
      ref={triggerRef}
      onMouseEnter={show}
      onMouseLeave={() => setOpen(false)}
      onFocus={show}
      onBlur={() => setOpen(false)}
      className="inline-flex items-center"
    >
      {children}
      {open &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            style={{ top: coords.top, left: coords.left, transform: "translate(-50%, -100%)" }}
            className="fixed z-[140] pointer-events-none rounded-lg border border-border bg-fg px-2.5 py-1 text-xs font-medium text-bg shadow-lg whitespace-nowrap"
          >
            {tr(content)}
          </div>,
          document.body
        )}
    </span>
  );
}

export interface SelectOption {
  value: string;
  label: string;
  group?: string;
}

export function Select({
  value,
  onChange,
  options,
  placeholder = "Select...",
  compact = false,
  searchable,
  className = "",
}: {
  value: string;
  onChange: (val: string) => void;
  options: SelectOption[];
  placeholder?: string;
  compact?: boolean;
  searchable?: boolean;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [pos, setPos] = useState({ top: 0, left: 0, width: 200 });
  const triggerRef = useRef<HTMLButtonElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  const enableSearch = searchable ?? options.length >= 8;
  const selected = options.find((o) => o.value === value);

  const filtered = useMemo(() => {
    if (!query.trim()) return options;
    const q = query.toLowerCase();
    return options.filter((o) => tr(o.label).toLowerCase().includes(q) || o.value.toLowerCase().includes(q));
  }, [options, query]);

  useEffect(() => {
    if (!open) return;
    const updatePos = () => {
      if (!triggerRef.current) return;
      const r = triggerRef.current.getBoundingClientRect();
      const spaceBelow = window.innerHeight - r.bottom;
      const top = spaceBelow < 220 && r.top > 220 ? Math.max(8, r.top - 220) : r.bottom + 4;
      setPos({ top, left: r.left, width: Math.max(r.width, 160) });
    };
    updatePos();
    const onDown = (e: MouseEvent) => {
      if (
        triggerRef.current &&
        !triggerRef.current.contains(e.target as Node) &&
        menuRef.current &&
        !menuRef.current.contains(e.target as Node)
      ) {
        setOpen(false);
      }
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onEsc, true);
    window.addEventListener("resize", updatePos);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onEsc, true);
      window.removeEventListener("resize", updatePos);
    };
  }, [open]);

  return (
    <>
      <button
        ref={triggerRef}
        type="button"
        onClick={() => setOpen((o) => !o)}
        className={`inline-flex items-center justify-between gap-2 rounded-lg border border-border bg-card text-fg transition hover:border-primary/50 focus:outline-none focus:ring-2 focus:ring-primary/30 ${
          compact ? "h-8 px-2.5 text-xs" : "h-9 px-3 text-sm"
        } ${className}`}
      >
        <span className="truncate khmer-safe">{selected ? tr(selected.label) : tr(placeholder)}</span>
        <ChevronDown className="h-3.5 w-3.5 shrink-0 text-fg-muted" />
      </button>
      {open &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            ref={menuRef}
            style={{ top: pos.top, left: pos.left, minWidth: pos.width }}
            className="fixed z-[130] max-h-64 overflow-hidden rounded-xl border border-border bg-card shadow-xl"
          >
            {enableSearch && (
              <div className="flex items-center gap-1.5 border-b border-border px-2.5 py-1.5">
                <Search className="h-3.5 w-3.5 text-fg-muted" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={tr("Search...")}
                  className="w-full bg-transparent text-xs text-fg outline-none placeholder:text-fg-muted"
                  autoFocus
                />
              </div>
            )}
            <div className="max-h-52 overflow-y-auto p-1">
              {filtered.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => {
                    onChange(opt.value);
                    setOpen(false);
                    setQuery("");
                  }}
                  className={`flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-1.5 text-left text-xs transition ${
                    opt.value === value ? "bg-accent font-medium text-primary" : "text-fg hover:bg-card-muted"
                  }`}
                >
                  <span className="truncate khmer-safe">{tr(opt.label)}</span>
                  {opt.value === value && <Check className="h-3.5 w-3.5 shrink-0" />}
                </button>
              ))}
              {filtered.length === 0 && (
                <div className="px-3 py-2 text-xs text-fg-muted">{tr("No options found")}</div>
              )}
            </div>
          </div>,
          document.body
        )}
    </>
  );
}

export function Input({
  className = "",
  placeholder,
  ...props
}: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      placeholder={placeholder ? tr(placeholder) : undefined}
      className={`h-9 w-full rounded-lg border border-border bg-card px-3 text-sm text-fg placeholder:text-fg-muted focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/25 ${className}`}
    />
  );
}

export function Button({
  variant = "primary",
  className = "",
  children,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
}) {
  const styles = {
    primary: "bg-primary text-primary-fg hover:opacity-95 border-transparent",
    secondary: "bg-card text-fg border-border hover:bg-card-muted",
    ghost: "bg-transparent text-fg-muted border-transparent hover:bg-card-muted hover:text-fg",
    danger: "bg-danger text-white border-transparent hover:opacity-95",
  }[variant];

  return (
    <button
      {...props}
      className={`inline-flex h-9 items-center justify-center gap-2 whitespace-nowrap shrink-0 rounded-lg border px-3.5 text-sm font-medium transition disabled:opacity-50 ${styles} ${className}`}
    >
      {children}
    </button>
  );
}

export function Badge({
  tone = "neutral",
  dot = false,
  children,
}: {
  tone?: "success" | "warning" | "danger" | "info" | "neutral";
  dot?: boolean;
  children: React.ReactNode;
}) {
  const toneClass = {
    success: "border-success/25 bg-success-soft text-success",
    warning: "border-warning/30 bg-warning-soft text-warning",
    danger: "border-danger/25 bg-danger-soft text-danger",
    info: "border-info/25 bg-info-soft text-info",
    neutral: "border-border bg-card-muted text-fg-muted",
  }[tone];

  return (
    <span className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-0.5 text-xs font-medium khmer-safe ${toneClass}`}>
      {dot && <span className="h-1.5 w-1.5 rounded-full bg-current" />}
      {typeof children === "string" ? tr(children) : children}
    </span>
  );
}

export function PageHeader({
  icon,
  title,
  subtitle,
  action,
}: {
  icon: React.ReactNode;
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
      <div className="flex min-w-0 items-center gap-3">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-accent text-primary">
          {icon}
        </div>
        <div className="min-w-0">
          <h1 className="truncate text-lg font-semibold tracking-tight text-fg khmer-safe">{tr(title)}</h1>
          {subtitle && <p className="truncate text-xs text-fg-muted khmer-safe">{tr(subtitle)}</p>}
        </div>
      </div>
      {action && <div className="flex items-center gap-2">{action}</div>}
    </div>
  );
}

export function StatCard({
  label,
  value,
  subvalue,
  icon,
  tone = "primary",
}: {
  label: string;
  value: string | number;
  subvalue?: string;
  icon: React.ReactNode;
  tone?: "primary" | "success" | "warning" | "danger" | "info";
}) {
  const iconBg = {
    primary: "bg-accent text-primary",
    success: "bg-success-soft text-success",
    warning: "bg-warning-soft text-warning",
    danger: "bg-danger-soft text-danger",
    info: "bg-info-soft text-info",
  }[tone];

  return (
    <div className="rounded-2xl border border-border bg-card p-4 shadow-xs transition hover:border-primary/40">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-medium text-fg-muted khmer-safe">{tr(label)}</p>
          <p className="mt-1.5 text-2xl font-bold tracking-tight text-fg tabular-nums">{value}</p>
          {subvalue && <p className="mt-1 text-xs text-fg-muted khmer-safe tabular-nums">{tr(subvalue)}</p>}
        </div>
        <div className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${iconBg}`}>{icon}</div>
      </div>
    </div>
  );
}

export function Section({
  title,
  description,
  actions,
  flush = false,
  children,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
  flush?: boolean;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-2xl border border-border bg-card shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold text-fg khmer-safe">{tr(title)}</h2>
          {description && <p className="text-xs text-fg-muted khmer-safe">{tr(description)}</p>}
        </div>
        {actions && <div className="flex items-center gap-2">{actions}</div>}
      </div>
      <div className={flush ? "" : "p-4"}>{children}</div>
    </section>
  );
}

export function Th({
  children,
  align = "left",
  onSort,
}: {
  children: React.ReactNode;
  align?: "left" | "right" | "center";
  onSort?: () => void;
}) {
  const alignCls = align === "right" ? "text-right" : align === "center" ? "text-center" : "text-left";
  return (
    <th className={`px-3.5 py-2.5 text-xs font-semibold uppercase tracking-wider text-fg-muted whitespace-nowrap ${alignCls}`}>
      {onSort ? (
        <button type="button" onClick={onSort} className="inline-flex items-center gap-1 hover:text-fg">
          {typeof children === "string" ? tr(children) : children}
          <ArrowUpDown className="h-3 w-3" />
        </button>
      ) : typeof children === "string" ? (
        tr(children)
      ) : (
        children
      )}
    </th>
  );
}

export function PaginationBar({
  page,
  pageSize,
  total,
  onPageChange,
  onPageSizeChange,
}: {
  page: number;
  pageSize: number;
  total: number;
  onPageChange: (p: number) => void;
  onPageSizeChange?: (s: number) => void;
}) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border px-4 py-2.5 text-xs text-fg-muted">
      <span className="tabular-nums">
        {tr("Showing")} {total === 0 ? 0 : (page - 1) * pageSize + 1}–{Math.min(page * pageSize, total)} {tr("of")} {total}
      </span>
      <div className="flex items-center gap-2">
        {onPageSizeChange && (
          <Select
            compact
            value={String(pageSize)}
            onChange={(v) => onPageSizeChange(Number(v))}
            options={[
              { value: "10", label: "10 / page" },
              { value: "25", label: "25 / page" },
              { value: "50", label: "50 / page" },
            ]}
          />
        )}
        <Button variant="secondary" className="h-8 px-2.5 text-xs" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
          {tr("Previous")}
        </Button>
        <span className="tabular-nums">
          {page} / {totalPages}
        </span>
        <Button variant="secondary" className="h-8 px-2.5 text-xs" disabled={page >= totalPages} onClick={() => onPageChange(page + 1)}>
          {tr("Next")}
        </Button>
      </div>
    </div>
  );
}

export function Modal({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}) {
  if (!open || typeof document === "undefined") return null;
  return createPortal(
    <div className="fixed inset-0 z-[120] flex items-center justify-center bg-black/50 p-4 backdrop-blur-xs">
      <div className="w-full max-w-lg rounded-2xl border border-border bg-card shadow-2xl">
        <div className="flex items-center justify-between border-b border-border px-5 py-3.5">
          <h3 className="text-base font-semibold text-fg khmer-safe">{tr(title)}</h3>
          <button type="button" onClick={onClose} className="rounded-lg p-1 text-fg-muted hover:bg-card-muted hover:text-fg">
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="max-h-[80vh] overflow-y-auto p-5">{children}</div>
      </div>
    </div>,
    document.body
  );
}
