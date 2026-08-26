import type { Metadata } from "next";
import { CopilotSidebar } from "@/components/CopilotSidebar";
import "./globals.css";

export const metadata: Metadata = {
  title: "Helvetia Private Bank — CRM",
  description: "Limes POC: Bank CRM host mock with copilot sidebar",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 text-gray-900">
        <header className="border-b border-gray-200 bg-white px-6 py-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="h-8 w-8 rounded-full bg-limes-teal" />
              <h1 className="font-heading text-lg font-semibold">
                Helvetia Private Bank
              </h1>
            </div>
            <span className="text-sm text-gray-500">rm.helvetia</span>
          </div>
        </header>
        <main className="flex h-[calc(100vh-57px)]">
          <div className="flex-1 overflow-y-auto p-6">{children}</div>
          <CopilotSidebar />
        </main>
      </body>
    </html>
  );
}
