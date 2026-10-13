import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "FinSight Pro | Professional Accounting & Finance Platform",
  description: "Enterprise single-company accounting, Chart of Accounts, General Ledger, and financial analytics platform.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-[#F6F8FC] text-[#172C4D] min-h-screen">
        <div className="flex">
          <Sidebar />
          <div className="flex-1 ml-64 min-h-screen flex flex-col">
            {children}
          </div>
        </div>
      </body>
    </html>
  );
}

