import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Verdict_AI Prototype",
  description: "Court judgment analyzer with human-verified action plans"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="min-h-screen">
          <header className="border-b border-slate-800 bg-slate-950/70 backdrop-blur">
            <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
              <div className="flex flex-col">
                <div className="text-sm text-slate-400">⚖️ Verdict_AI</div>
                <div className="text-lg font-semibold">Human-Verified Action Plans</div>
              </div>
              <nav className="flex items-center gap-3 text-sm">
                <a className="text-slate-200 hover:text-white" href="/dashboard">
                  Dashboard
                </a>
                <a className="text-slate-200 hover:text-white" href="/judgments/upload">
                  Upload
                </a>
              </nav>
            </div>
          </header>
          <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
        </div>
      </body>
    </html>
  );
}
