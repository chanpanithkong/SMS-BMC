import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";

export const metadata: Metadata = {
  title: "SMS-BMC — School Admin Console",
  description: "Enterprise School Management System Administration Console",
};

const PREPAINT_SCRIPT = `
(function() {
  try {
    var t = localStorage.getItem('sms_admin_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var a = localStorage.getItem('sms_admin_accent');
    if (a) document.documentElement.setAttribute('data-accent', a);
    var f = localStorage.getItem('sms_admin_font_size') || 'md';
    document.documentElement.setAttribute('data-font-size', f);
    var l = localStorage.getItem('sms_admin_locale') || 'en';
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
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
