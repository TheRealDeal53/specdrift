import type { Metadata, Viewport } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "SpecDrift — will your code survive the upgrade?", template: "%s · SpecDrift" },
  description: "SpecDrift ran every documentation example of numpy, pandas and networkx against their next major release. Check your own code against the measured API changes, or explore all 3,515 results.",
  openGraph: { title: "SpecDrift", description: "Find the code a library upgrade breaks, and the fix.", type: "website" },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet" />
      </head>
      <body>
        <nav className="nav">
          <div className="wrap navrow">
            <Link href="/" className="brand">SpecDrift</Link>
            <div className="navlinks">
              <Link href="/check/">Check your code</Link>
              <Link href="/explore/">Explore results</Link>
              <Link href="/run/">Run it yourself</Link>
              <a href="https://github.com/TheRealDeal53/specdrift">GitHub</a>
            </div>
          </div>
        </nav>
        {children}
        <footer className="band foot">
          <div className="wrap footrow">
            <div><b>SpecDrift</b><p>Built by Pravanram Vijayabarath · documentation drift detection across library releases</p></div>
            <p>Every number comes from executed runs on numpy, pandas and networkx. <a href="https://github.com/TheRealDeal53/specdrift">Source on GitHub</a></p>
          </div>
        </footer>
      </body>
    </html>
  );
}
