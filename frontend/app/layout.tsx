import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI QA Test Generator",
  description: "Upload a UI screenshot and generate QA test cases",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-950 text-slate-100 antialiased">{children}</body>
    </html>
  );
}
