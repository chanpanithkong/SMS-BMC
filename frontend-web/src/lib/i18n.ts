import kmDict from "./locales/km.json";
import zhDict from "./locales/zh.json";

export type Locale = "en" | "km" | "zh";

const DICTS: Record<Locale, Record<string, string>> = {
  en: {},
  km: kmDict as Record<string, string>,
  zh: zhDict as Record<string, string>,
};

let currentLocale: Locale = "en";

export function getLocale(): Locale {
  if (typeof window !== "undefined") {
    const saved = localStorage.getItem("sms_web_locale") as Locale | null;
    if (saved && (saved === "en" || saved === "km" || saved === "zh")) {
      currentLocale = saved;
    }
  }
  return currentLocale;
}

export function setLocale(locale: Locale) {
  currentLocale = locale;
  if (typeof window !== "undefined") {
    localStorage.setItem("sms_web_locale", locale);
    document.documentElement.lang = locale;
    window.dispatchEvent(new CustomEvent("sms-web-locale-change", { detail: locale }));
  }
}

export function tr(key: string, locale?: Locale): string {
  const loc = locale || getLocale();
  if (loc === "en") return key;
  return DICTS[loc]?.[key] || key;
}
