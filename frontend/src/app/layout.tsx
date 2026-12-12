import type { Metadata } from "next";
import "../styles/globals.css";
import Sidebar from "@/components/Sidebar";
import TopBar from "@/components/TopBar";

export const metadata: Metadata = {
  title: "TalentX — Human Capital Exchange",
  description: "AI-powered employee skill intelligence platform for discovering hidden talent.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-bgsoft text-ink font-sans">
        <div className="flex h-screen overflow-hidden">
          <Sidebar />
          <div className="flex-1 flex flex-col overflow-hidden">
            <TopBar />
            <main className="flex-1 overflow-y-auto bg-bgsoft p-6">{children}</main>
          </div>
        </div>
      </body>
    </html>
  );
}