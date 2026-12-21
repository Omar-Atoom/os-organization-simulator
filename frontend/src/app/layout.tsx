import type { Metadata, Viewport } from "next";
import "./globals.css";

// * PWA Viewport & Safe-Area config for Android & iOS without VPN
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  viewportFit: "cover",
  themeColor: "#0F1117",
};

export const metadata: Metadata = {
  title: "محاكي تنظيم أنظمة الحاسوب | نظم التشغيل — جامعة جرش",
  description:
    "منصة تفاعلية لتنظيم أنظمة الحاسوب (المعالج Mini ISA، نظام المقاطعات IVT، والتسلسل الهرمي للذاكرة المخبئية Cache LRU/FIFO) — مساق نظم التشغيل 10014102612.",
  manifest: "/manifest.json",
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "OS Simulator",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ar" dir="rtl" className="dark">
      <head>
        {/* * Google Fonts via <link> to avoid next/font/google offline build failures */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen bg-[#0F1117] text-zinc-100 font-sans antialiased selection:bg-sky-500/30 selection:text-white overflow-x-hidden">
        {/* * Background Layer: faint dot grid (opacity-15) + subtle top aurora */}
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-0 -z-20 obsidian-dot-grid opacity-15"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-x-0 top-0 -z-10 h-[440px] overflow-hidden"
        >
          <div className="mx-auto h-[340px] w-[82%] max-w-5xl rounded-full bg-[radial-gradient(ellipse_at_center,rgba(56,189,248,0.09)_0%,rgba(129,140,248,0.05)_40%,rgba(15,17,23,0)_72%)] blur-3xl animate-aurora" />
        </div>
        {children}
      </body>
    </html>
  );
}
