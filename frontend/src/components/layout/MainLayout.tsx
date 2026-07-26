"use client";
import React, { createContext, useContext, useState } from "react";
import Sidebar from "@/components/layout/Sidebar";
import TopBar from "@/components/layout/TopBar";

interface LayoutCtx {
  collapsed: boolean;
  setCollapsed: (v: boolean) => void;
}
export const LayoutContext = createContext<LayoutCtx>({ collapsed: false, setCollapsed: () => {} });

export default function MainLayout({ children }: { children: React.ReactNode }) {
  const [collapsed, setCollapsed] = useState(false);
  return (
    <LayoutContext.Provider value={{ collapsed, setCollapsed }}>
      <div className="flex min-h-screen bg-surface">
        <Sidebar />
        <div className="flex-1 min-w-0 transition-all duration-250" style={{ marginLeft: collapsed ? 80 : 280 }}>
          <TopBar />
          <main className="px-6 py-5 pb-8">
            {children}
          </main>
        </div>
      </div>
    </LayoutContext.Provider>
  );
}
