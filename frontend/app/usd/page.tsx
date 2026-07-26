"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { marketAPI } from "@/lib/api";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function USDPage() {
  const [usdData, setUsdData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const res = await marketAPI.getUSDStrength();
        setUsdData(res.data);
      } catch { toast.error("Failed to load USD data"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 15000);
    return () => clearInterval(iv);
  }, []);

  const pairs = usdData ? [
    { pair: "EUR/USD", rate: usdData.eurusd, pips: usdData.eurusd_pips },
    { pair: "USD/JPY", rate: usdData.usdjpy, pips: usdData.usdjpy_pips },
    { pair: "GBP/USD", rate: usdData.gbpusd, pips: usdData.gbpusd_pips },
    { pair: "USD/CHF", rate: usdData.usdchf },
    { pair: "USD/CAD", rate: usdData.usdcad },
    { pair: "AUD/USD", rate: usdData.audusd },
  ] : [];

  return (
    <MainLayout>
      <div className="mb-4">
        <h1 className="text-display text-white">USD <span className="text-gradient-purple">Strength</span></h1>
        <p className="text-[13px] text-txt-muted mt-1">Real exchange rates from open.er-api.com</p>
      </div>

      <Card>
        {loading ? (
          <div className="text-center py-12 text-txt-muted">Loading...</div>
        ) : usdData ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-accent-purple/[0.08]">
                  <th className="text-left text-[11px] font-semibold text-txt-muted uppercase tracking-wider py-3 px-4">Pair</th>
                  <th className="text-right text-[11px] font-semibold text-txt-muted uppercase tracking-wider py-3 px-4">Rate</th>
                  <th className="text-right text-[11px] font-semibold text-txt-muted uppercase tracking-wider py-3 px-4">Pips from Parity</th>
                </tr>
              </thead>
              <tbody>
                {pairs.map((p) => (
                  <tr key={p.pair} className="border-b border-accent-purple/[0.04] hover:bg-accent-purple/[0.02] transition-colors">
                    <td className="py-3 px-4">
                      <span className="text-[14px] font-semibold text-white">{p.pair}</span>
                    </td>
                    <td className="py-3 px-4 text-right">
                      <span className="text-[14px] font-mono font-semibold text-accent-purpleLight">{p.rate?.toFixed(5) || "---"}</span>
                    </td>
                    <td className="py-3 px-4 text-right">
                      <span className="text-[12px] font-mono text-txt-muted">{p.pips != null ? `${p.pips >= 0 ? "+" : ""}${p.pips.toFixed(0)}` : "---"}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <div className="text-center py-12 text-txt-muted">No data available</div>}
      </Card>
    </MainLayout>
  );
}
