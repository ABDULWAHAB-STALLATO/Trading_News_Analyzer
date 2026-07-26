"use client";
import React, { useEffect } from "react";
import { useThemeStore } from "@/stores/themeStore";
import { useMarketContextStore } from "@/stores/marketContextStore";
import "@/styles/globals.css";
import { Toaster } from "react-hot-toast";
import { useWebSocket } from "@/hooks/useWebSocket";

function Providers({ children }: { children: React.ReactNode }) {
  const { setTheme } = useThemeStore();
  const { startPolling, stopPolling } = useMarketContextStore();

  useEffect(() => {
    const saved = localStorage.getItem("theme") as "dark" | "light" | null;
    setTheme(saved || "dark");
    startPolling(300000);
    return () => stopPolling();
  }, [setTheme, startPolling, stopPolling]);

  useWebSocket();

  return (
    <>
      <Toaster position="top-right" toastOptions={{ duration: 4000, style: { background: "#1E1836", color: "#C3CAD8", border: "1px solid rgba(139,92,246,0.1)", borderRadius: "12px", fontSize: "13px" } }} />
      {children}
    </>
  );
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <head>
        <title>FUNDA - Fundamental Analysis</title>
        <meta name="description" content="AI-Powered Fundamental Analysis for Gold and US100" />
      </head>
      <body className="min-h-screen bg-surface text-white" suppressHydrationWarning>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
