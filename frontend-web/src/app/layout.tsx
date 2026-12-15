import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "BMC International School — Public & Parent Portal",
  description: "Online Admissions, Parent & Student Portal, and Certificate Verification",
};

const PREPAINT_SCRIPT = `
(function() {
  try {
    var t = localStorage.getItem('sms_web_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var l = localStorage.getItem('sms_web_locale') || 'en';
    document.documentElement.lang = l;
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: PREPAINT_SCRIPT }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
