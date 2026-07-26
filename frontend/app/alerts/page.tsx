"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { Bell } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [enabledTypes, setEnabledTypes] = useState<Record<string, boolean>>({
    gold: true,
    us100: true,
    breaking: true,
    calendar: true,
  });

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const res = await aiAPI.getAlerts();
        setAlerts(res.data);
      } catch { toast.error("Failed to load alerts"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 10000);
    return () => clearInterval(iv);
  }, []);

  const toggle = (key: string) => setEnabledTypes({ ...enabledTypes, [key]: !enabledTypes[key] });

  const filteredAlerts = alerts.filter(a => {
    if (a.symbols?.includes("XAUUSD") && !enabledTypes.gold) return false;
    if (a.symbols?.includes("US100") && !enabledTypes.us100) return false;
    return true;
  });

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-4">
        <Bell className="w-6 h-6 text-accent-purpleLight" />
        <h1 className="text-display text-white">Alerts</h1>
      </div>

      <div className="flex items-center gap-3 mb-4 flex-wrap">
        {Object.entries(enabledTypes).map(([key, val]) => (
          <button key={key} onClick={() => toggle(key)}
            className={`px-3 py-1.5 rounded-badge text-[11px] font-medium transition-colors ${val ? "bg-accent-purple text-white" : "bg-white/[0.04] text-txt-muted"}`}>
            {key === "gold" ? "Gold" : key === "us100" ? "US100" : key === "breaking" ? "Breaking" : "Calendar"}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {loading ? (
          <div className="text-center py-12 text-txt-muted">Loading...</div>
        ) : filteredAlerts.length === 0 ? (
          <div className="text-center py-12 text-txt-muted">No active alerts</div>
        ) : (
          filteredAlerts.map((alert, i) => (
            <Card key={i} className={`border-l-2 ${alert.severity === "critical" ? "border-l-bearish" : "border-l-warn"}`}>
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${alert.severity === "critical" ? "badge-red" : "badge-yellow"}`}>
                      {alert.severity?.toUpperCase()}
                    </span>
                    {alert.symbols?.map((s: string) => (
                      <span key={s} className={`text-[10px] px-1.5 py-0.5 rounded ${s === "XAUUSD" ? "badge-yellow" : "badge-purple"}`}>{s}</span>
                    ))}
                  </div>
                  <p className="text-[14px] text-white font-medium mt-2 line-clamp-2">{alert.title}</p>
                  {alert.message && <p className="text-[12px] text-txt-muted mt-1 line-clamp-2">{alert.message}</p>}
                </div>
              </div>
            </Card>
          ))
        )}
      </div>
    </MainLayout>
  );
}
