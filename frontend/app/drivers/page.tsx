"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime } from "@/lib/utils";
import { TrendingUp, TrendingDown, Minus, ExternalLink, Activity } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function DriverSection({ title, data, color }: { title: string; data: any; color: string }) {
  if (!data) return null;
  return (
    <div className="mb-6">
      <div className="flex items-center gap-2 mb-4">
        <Activity className={`w-5 h-5 ${color}`} />
        <h2 className="text-heading text-white">{title}</h2>
        <span className="text-[11px] text-txt-muted font-mono">{(data.bullish_count || 0) + (data.bearish_count || 0)} articles</span>
      </div>

      {data.high_impact?.length > 0 && (
        <div className="mb-4">
          <div className="flex items-center gap-2 mb-2">
            <div className="w-2 h-2 rounded-full bg-bearish" />
            <span className="text-[11px] font-bold text-bearish uppercase tracking-wider">High Impact ({data.high_impact.length})</span>
          </div>
          {data.high_impact.map((item: any, i: number) => (
            <div key={`hi-${i}`} className="p-3 mb-2 rounded-xl bg-bearish/5 border border-bearish/20 border-l-2 border-l-bearish">
              {item.url ? (
                <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-[13px] text-white font-medium line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                  {item.title} <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-50" />
                </a>
              ) : (
                <p className="text-[13px] text-white font-medium line-clamp-2">{item.title}</p>
              )}
              <div className="flex items-center gap-2 mt-1">
                <span className="text-[9px] text-txt-faint">{item.source}</span>
                {item.recent && <span className="text-[9px] px-1.5 py-0.5 rounded bg-bullish/10 text-bullish font-semibold">RECENT</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {data.bullish_factors?.length > 0 && (
        <div className="mb-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp className="w-3.5 h-3.5 text-bullish" />
            <span className="text-[11px] font-bold text-bullish uppercase tracking-wider">Bullish Factors ({data.bullish_count || data.bullish_factors.length})</span>
          </div>
          {data.bullish_factors.map((item: any, i: number) => (
            <div key={`b-${i}`} className="p-3 mb-1.5 rounded-xl border border-bullish/10 hover:bg-bullish/[0.02] transition-colors">
              {item.url ? (
                <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-[13px] text-txt-secondary line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                  {item.title} <ExternalLink className="w-2.5 h-2.5 flex-shrink-0 opacity-40" />
                </a>
              ) : (
                <p className="text-[13px] text-txt-secondary line-clamp-2">{item.title}</p>
              )}
              <div className="flex items-center gap-2 mt-1">
                <span className="text-[9px] text-txt-faint">{item.source}</span>
                {item.recent && <span className="text-[9px] px-1.5 py-0.5 rounded bg-bullish/10 text-bullish font-semibold">RECENT</span>}
                {item.impact_level && <span className="text-[9px] px-1.5 py-0.5 rounded bg-white/[0.05] text-txt-faint uppercase">{item.impact_level}</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {data.bearish_factors?.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-2">
            <TrendingDown className="w-3.5 h-3.5 text-bearish" />
            <span className="text-[11px] font-bold text-bearish uppercase tracking-wider">Bearish Factors ({data.bearish_count || data.bearish_factors.length})</span>
          </div>
          {data.bearish_factors.map((item: any, i: number) => (
            <div key={`be-${i}`} className="p-3 mb-1.5 rounded-xl border border-bearish/10 hover:bg-bearish/[0.02] transition-colors">
              {item.url ? (
                <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-[13px] text-txt-secondary line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                  {item.title} <ExternalLink className="w-2.5 h-2.5 flex-shrink-0 opacity-40" />
                </a>
              ) : (
                <p className="text-[13px] text-txt-secondary line-clamp-2">{item.title}</p>
              )}
              <div className="flex items-center gap-2 mt-1">
                <span className="text-[9px] text-txt-faint">{item.source}</span>
                {item.recent && <span className="text-[9px] px-1.5 py-0.5 rounded bg-bearish/10 text-bearish font-semibold">RECENT</span>}
                {item.impact_level && <span className="text-[9px] px-1.5 py-0.5 rounded bg-white/[0.05] text-txt-faint uppercase">{item.impact_level}</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {!data.high_impact?.length && !data.bullish_factors?.length && !data.bearish_factors?.length && (
        <p className="text-[13px] text-txt-muted">No data available. Loading...</p>
      )}
    </div>
  );
}

export default function DriversPage() {
  const [drivers, setDrivers] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await aiAPI.getAssetDrivers();
        setDrivers(res.data);
      } catch { toast.error("Failed to load asset drivers"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 5 * 60 * 1000);
    return () => clearInterval(iv);
  }, []);

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-2">
        <Activity className="w-6 h-6 text-accent-purpleLight" />
        <h1 className="text-display text-white">Asset <span className="text-gradient-purple">Drivers</span></h1>
      </div>
      <p className="text-[13px] text-txt-muted mb-6">What's driving Gold and US100 right now · Refreshes every 5 minutes · All times PKT</p>

      {loading ? (
        <div className="text-center py-12 text-txt-muted">Loading asset drivers...</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <DriverSection title="What's Driving Gold (XAU/USD)" data={drivers?.gold} color="text-gold-500" />
          </div>
          <div>
            <DriverSection title="What's Driving US100 (NASDAQ 100)" data={drivers?.us100} color="text-accent-purpleLight" />
          </div>
        </div>
      )}
    </MainLayout>
  );
}
