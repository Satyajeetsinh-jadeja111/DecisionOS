import type { Metadata } from "next";
import type { ReactNode } from "react";

import { Providers } from "../components/layout/providers";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "DecisionOS — Decision Intelligence Platform",
    template: "%s · DecisionOS",
  },
  description:
    "DecisionOS researches complex questions, connects evidence, and turns fragmented information into transparent, evidence-backed recommendations.",
  openGraph: {
    title: "DecisionOS — Decision Intelligence Platform",
    description:
      "Make decisions with evidence, not assumptions. Transparent, evidence-backed property intelligence.",
    type: "website",
  },
  twitter: { card: "summary_large_image" },
};

/**
 * Fonts load from Google Fonts via <link> with strong local fallbacks, so the
 * app renders cleanly even if the font CDN is unreachable (no build-time network
 * dependency). Theme defaults to dark and is set before paint to avoid a flash.
 */
export default function RootLayout({ children }: { children: ReactNode }): JSX.Element {
  return (
    <html lang="en" data-theme="light" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        {/* eslint-disable-next-line @next/next/no-page-custom-font */}
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap"
          rel="stylesheet"
        />
        <script
          dangerouslySetInnerHTML={{
            __html: `try{var t=localStorage.getItem('decisionos-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t);}catch(e){}`,
          }}
        />
      </head>
      <body className="min-h-screen">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
