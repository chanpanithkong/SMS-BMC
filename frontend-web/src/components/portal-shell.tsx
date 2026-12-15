"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { GraduationCap, Moon, Sun, ShieldCheck, UserCircle } from "lucide-react";
import { LanguageSwitcher } from "@/components/language-switcher";
import { getLocale, Locale, tr } from "@/lib/i18n";

export interface SchoolContact {
  name_en: string;
  name_km?: string;
  name_zh?: string;
  address?: string;
  phone?: string;
  email?: string;
}

export function PortalShell({
  school,
  children,
}: {
  school?: SchoolContact | null;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const [dark, setDark] = useState(false);
  const [locale, setLocaleState] = useState<Locale>("en");

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    setLocaleState(getLocale());
    const handler = (e: Event) => setLocaleState((e as CustomEvent<Locale>).detail);
    window.addEventListener("sms-web-locale-change", handler);
    return () => window.removeEventListener("sms-web-locale-change", handler);
  }, []);

  const toggleDark = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("sms_web_theme", next ? "dark" : "light");
  };

  const navLinks = [
    { href: "/", label: "Home" },
    { href: "/admissions", label: "Online Admissions" },
    { href: "/verify", label: "Verify Certificate" },
    { href: "/portal", label: "Parent & Student Portal" },
  ];

  const schoolName =
    locale === "km" && school?.name_km
      ? school.name_km
      : locale === "zh" && school?.name_zh
      ? school.name_zh
      : school?.name_en || "BMC International School";

  return (
    <div className="flex min-h-screen flex-col bg-bg text-fg">
      <header className="sticky top-0 z-30 border-b border-border bg-card/95 backdrop-blur-xs">
        <div className="mx-auto flex h-15 max-w-7xl items-center justify-between gap-4 px-4">
          <Link href="/" className="flex items-center gap-2.5 shrink-0">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary text-primary-fg">
              <GraduationCap className="h-5 w-5" />
            </div>
            <span className="text-sm font-bold tracking-tight text-fg whitespace-nowrap khmer-safe">
              {schoolName}
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {navLinks.map((n) => (
              <Link
                key={n.href}
                href={n.href}
                className={`whitespace-nowrap shrink-0 rounded-lg px-3 py-1.5 text-xs font-medium transition khmer-safe ${
                  pathname === n.href
                    ? "bg-accent text-primary font-semibold"
                    : "text-fg-muted hover:bg-card-muted hover:text-fg"
                }`}
              >
                {tr(n.label, locale)}
              </Link>
            ))}
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            <LanguageSwitcher />
            <button
              type="button"
              onClick={toggleDark}
              className="inline-flex h-8 w-8 items-center justify-center rounded-full border border-border bg-card text-fg-muted hover:bg-card-muted"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <Link
              href="/login"
              className="inline-flex h-8 items-center gap-1.5 whitespace-nowrap shrink-0 rounded-full bg-primary px-3.5 text-xs font-semibold text-primary-fg hover:opacity-95"
            >
              <UserCircle className="h-3.5 w-3.5" />
              {tr("Portal Sign In", locale)}
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6">{children}</main>

      <footer className="border-t border-border bg-card py-6 text-xs text-fg-muted">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4">
          <div className="space-y-1">
            <div className="font-semibold text-fg khmer-safe">{schoolName}</div>
            <div>{school?.address || "Phnom Penh, Cambodia"}</div>
          </div>
          <div className="flex flex-wrap items-center gap-4">
            <span>{school?.phone || "+855 23 888 168"}</span>
            <span>{school?.email || "admissions@bmc-school.edu.kh"}</span>
            <Link href="/verify" className="inline-flex items-center gap-1 text-primary hover:underline">
              <ShieldCheck className="h-3.5 w-3.5" />
              {tr("Verify Certificate", locale)}
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
