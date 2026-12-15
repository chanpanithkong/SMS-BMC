"use client";

import React, { useEffect, useRef, useState } from "react";
import { ChevronDown, Check } from "lucide-react";
import { Locale, getLocale, setLocale } from "@/lib/i18n";

function FlagUK() {
  return (
    <svg viewBox="0 0 60 30" className="h-3.5 w-5 rounded-[2px] shrink-0">
      <path d="M0,0 v30 h60 v-30 z" fill="#012169" />
      <path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" strokeWidth="6" />
      <path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" strokeWidth="4" />
      <path d="M30,0 v30 M0,15 h60" stroke="#fff" strokeWidth="10" />
      <path d="M30,0 v30 M0,15 h60" stroke="#C8102E" strokeWidth="6" />
    </svg>
  );
}

function FlagKH() {
  return (
    <svg viewBox="0 0 60 36" className="h-3.5 w-5 rounded-[2px] shrink-0">
      <rect width="60" height="36" fill="#032EA1" />
      <rect y="9" width="60" height="18" fill="#E00025" />
      <path d="M22,24 L22,18 L26,18 L26,14 L30,11 L34,14 L34,18 L38,18 L38,24 Z" fill="#fff" />
    </svg>
  );
}

function FlagCN() {
  return (
    <svg viewBox="0 0 60 40" className="h-3.5 w-5 rounded-[2px] shrink-0">
      <rect width="60" height="40" fill="#DE2910" />
      <polygon points="10,6 12,12 18,12 13,15 15,21 10,17 5,21 7,15 2,12 8,12" fill="#FFDE00" />
    </svg>
  );
}

const ITEMS: { code: Locale; label: string; short: string; Flag: React.FC }[] = [
  { code: "en", label: "English", short: "EN", Flag: FlagUK },
  { code: "km", label: "ភាសាខ្មែរ", short: "KM", Flag: FlagKH },
  { code: "zh", label: "中文", short: "ZH", Flag: FlagCN },
];

export function LanguageSwitcher() {
  const [open, setOpen] = useState(false);
  const [loc, setLoc] = useState<Locale>("en");
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setLoc(getLocale());
    const onDown = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, []);

  const active = ITEMS.find((i) => i.code === loc) || ITEMS[0];

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="inline-flex h-8 items-center gap-1.5 whitespace-nowrap shrink-0 rounded-full border border-border bg-card px-2.5 text-xs font-medium text-fg hover:bg-card-muted"
      >
        <active.Flag />
        <span>{active.short}</span>
        <ChevronDown className="h-3 w-3 text-fg-muted" />
      </button>
      {open && (
        <div className="absolute right-0 mt-1.5 w-36 rounded-xl border border-border bg-card p-1 shadow-xl z-50">
          {ITEMS.map((item) => (
            <button
              key={item.code}
              type="button"
              onClick={() => {
                setLoc(item.code);
                setLocale(item.code);
                setOpen(false);
              }}
              className={`flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-1.5 text-xs ${
                item.code === loc ? "bg-accent font-medium text-primary" : "text-fg hover:bg-card-muted"
              }`}
            >
              <span className="flex items-center gap-2 khmer-safe">
                <item.Flag />
                {item.label}
              </span>
              {item.code === loc && <Check className="h-3.5 w-3.5" />}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
