"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime } from "@/lib/utils";
import { Shield, ExternalLink } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function GeopoliticalPage() {
  const [articles, setArticles] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await aiAPI.getGeopoliticalRisk();
        setArticles(res.data);
      } catch { toast.error("Failed to load geopolitical data"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 10 * 60 * 1000);
    return () => clearInterval(iv);
  }, []);

  const highImpact = articles.filter(a => a.impact_level === "high");
  const moderate = articles.filter(a => a.impact_level === "moderate");
  const low = articles.filter(a => !a.impact_level || a.impact_level === "low");

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-2">
        <Shield className="w-6 h-6 text-bearish" />
        <h1 className="text-display text-white">Geopolitical <span className="text-gradient-purple">Risk</span></h1>
      </div>
      <p className="text-[13px] text-txt-muted mb-2">War, conflict, sanctions, geopolitical events · All times PKT · Sources: FinancialJuice, First Squawk, Google News</p>

      {loading ? (
        <div className="text-center py-12 text-txt-muted">Loading...</div>
      ) : (
        <div className="space-y-6">
          {highImpact.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-bearish/30 pb-2">
                <Shield className="w-4 h-4 text-bearish" />
                <h3 className="text-[14px] font-bold text-bearish uppercase tracking-wider">HIGH IMPACT ({highImpact.length})</h3>
              </div>
              {highImpact.map((a, i) => (
                <Card key={`h-${i}`} className="mb-3 border-l-2 border-l-bearish bg-bearish/5">
                  {a.url ? (
                    <a href={a.url} target="_blank" rel="noopener noreferrer" className="text-[14px] text-white font-semibold line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                      {a.title} <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-50" />
                    </a>
                  ) : (
                    <p className="text-[14px] text-white font-semibold line-clamp-2">{a.title}</p>
                  )}
                  {a.summary && <p className="text-[12px] text-txt-muted mt-1 line-clamp-2">{a.summary}</p>}
                  <div className="flex items-center gap-2 mt-2">
                    {a.affects_gold && <span className={`text-[10px] px-2 py-0.5 rounded-full border ${a.gold_impact === "positive" ? "bg-bullish/12 text-bullish border-bullish/20" : a.gold_impact === "negative" ? "bg-bearish/12 text-bearish border-bearish/20" : "bg-white/[0.05] text-txt-muted border-white/[0.08]"}`}>GOLD {a.gold_impact?.toUpperCase()}</span>}
                    {a.affects_us100 && <span className={`text-[10px] px-2 py-0.5 rounded-full border ${a.us100_impact === "positive" ? "bg-bullish/12 text-bullish border-bullish/20" : a.us100_impact === "negative" ? "bg-bearish/12 text-bearish border-bearish/20" : "bg-white/[0.05] text-txt-muted border-white/[0.08]"}`}>US100 {a.us100_impact?.toUpperCase()}</span>}
                    <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                    <span className="text-[9px] text-txt-faint">{a.source}</span>
                  </div>
                </Card>
              ))}
            </div>
          )}

          {moderate.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-warn/20 pb-2">
                <h3 className="text-[14px] font-bold text-warn uppercase tracking-wider">MODERATE ({moderate.length})</h3>
              </div>
              {moderate.map((a, i) => (
                <Card key={`m-${i}`} className="mb-2 border-l-2 border-l-warn">
                  {a.url ? (
                    <a href={a.url} target="_blank" rel="noopener noreferrer" className="text-[13px] text-white font-medium line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                      {a.title} <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-50" />
                    </a>
                  ) : (
                    <p className="text-[13px] text-white font-medium line-clamp-2">{a.title}</p>
                  )}
                  <div className="flex items-center gap-2 mt-1">
                    {a.affects_gold && <span className="text-[10px] px-1.5 py-0.5 rounded badge-yellow">G</span>}
                    {a.affects_us100 && <span className="text-[10px] px-1.5 py-0.5 rounded badge-purple">U</span>}
                    <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                    <span className="text-[9px] text-txt-faint">{a.source}</span>
                  </div>
                </Card>
              ))}
            </div>
          )}

          {low.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-white/[0.04] pb-2">
                <h3 className="text-[14px] font-bold text-txt-faint uppercase tracking-wider">LOW ({low.length})</h3>
              </div>
              {low.slice(0, 10).map((a, i) => (
                <div key={`l-${i}`} className="mb-1 p-2 rounded-lg">
                  {a.url ? (
                    <a href={a.url} target="_blank" rel="noopener noreferrer" className="text-[12px] text-txt-secondary line-clamp-1 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                      {a.title} <ExternalLink className="w-2.5 h-2.5 flex-shrink-0 opacity-40" />
                    </a>
                  ) : (
                    <p className="text-[12px] text-txt-secondary line-clamp-1">{a.title}</p>
                  )}
                  <span className="text-[9px] text-txt-faint">{a.source} · {pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </MainLayout>
  );
}
