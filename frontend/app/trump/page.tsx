"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime } from "@/lib/utils";
import { Globe, AlertTriangle, ExternalLink } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function TrumpPage() {
  const [articles, setArticles] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await aiAPI.getTrumpTracker();
        setArticles(res.data);
      } catch { toast.error("Failed to load Trump data"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 5 * 60 * 1000);
    return () => clearInterval(iv);
  }, []);

  const financeKeywords = ["tariff", "trade", "economy", "market", "stock", "dollar", "inflation", "fed", "rate", "tax", "budget", "debt", "gdp", "employment", "bank", "finance", "crypto", "oil", "energy"];
  const isFinance = (a: any) => {
    const text = `${a.title} ${a.summary || ""}`.toLowerCase();
    return financeKeywords.some(k => text.includes(k));
  };

  const critical = articles.filter(a => a.impact_level === "high" || a.is_trump);
  const financeNews = articles.filter(a => a.impact_level === "high" && isFinance(a) && !critical.includes(a));
  const moderate = articles.filter(a => a.impact_level === "moderate");
  const low = articles.filter(a => (!a.impact_level || a.impact_level === "low") && !critical.includes(a) && !financeNews.includes(a) && !moderate.includes(a));

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-2">
        <Globe className="w-6 h-6 text-accent-purpleLight" />
        <h1 className="text-display text-white">Trump</h1>
      </div>
      <p className="text-[13px] text-txt-muted mb-2">Policy, tariffs, tweets, executive orders, market impact · All times PKT · Sources: X/Twitter, FinancialJuice, First Squawk, Google News</p>

      {loading ? (
        <div className="text-center py-12 text-txt-muted">Loading Trump data...</div>
      ) : (
        <div className="space-y-6">
          {critical.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-bearish/30 pb-2">
                <AlertTriangle className="w-4 h-4 text-bearish" />
                <h3 className="text-[14px] font-bold text-bearish uppercase tracking-wider">Critical - Trump Direct ({critical.length})</h3>
              </div>
              {critical.map((a, i) => (
                <Card key={`c-${i}`} className="mb-3 border-l-2 border-l-bearish bg-bearish/5">
                  <div className="flex items-center gap-2 mb-1">
                    {a.is_trump && <span className="text-[9px] font-bold bg-accent-purple/20 text-accent-purpleLight px-2 py-0.5 rounded">TRUMP TWEET / STATEMENT</span>}
                    <span className="text-[9px] font-bold text-bearish uppercase">HIGH IMPACT</span>
                  </div>
                  {a.url ? (
                    <a href={a.url} target="_blank" rel="noopener noreferrer" className="text-[14px] text-white font-semibold line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
                      {a.title} <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-50" />
                    </a>
                  ) : (
                    <p className="text-[14px] text-white font-semibold line-clamp-2">{a.title}</p>
                  )}
                  {a.summary && <p className="text-[12px] text-txt-muted mt-1 line-clamp-2">{a.summary}</p>}
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    {a.affects_gold && <span className={`text-[10px] px-2 py-0.5 rounded-full border ${a.gold_impact === "positive" ? "bg-bullish/12 text-bullish border-bullish/20" : a.gold_impact === "negative" ? "bg-bearish/12 text-bearish border-bearish/20" : "bg-white/[0.05] text-txt-muted border-white/[0.08]"}`}>GOLD {a.gold_impact?.toUpperCase()}</span>}
                    {a.affects_us100 && <span className={`text-[10px] px-2 py-0.5 rounded-full border ${a.us100_impact === "positive" ? "bg-bullish/12 text-bullish border-bullish/20" : a.us100_impact === "negative" ? "bg-bearish/12 text-bearish border-bearish/20" : "bg-white/[0.05] text-txt-muted border-white/[0.08]"}`}>US100 {a.us100_impact?.toUpperCase()}</span>}
                    <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                    <span className="text-[9px] text-txt-faint">{a.source}</span>
                  </div>
                </Card>
              ))}
            </div>
          )}

          {financeNews.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-warn/20 pb-2">
                <h3 className="text-[14px] font-bold text-warn uppercase tracking-wider">Finance Impact ({financeNews.length})</h3>
              </div>
              {financeNews.map((a, i) => (
                <Card key={`f-${i}`} className="mb-2 border-l-2 border-l-warn">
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

          {moderate.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-white/[0.06] pb-2">
                <h3 className="text-[14px] font-bold text-txt-muted uppercase tracking-wider">Moderate ({moderate.length})</h3>
              </div>
              {moderate.slice(0, 10).map((a, i) => (
                <div key={`m-${i}`} className="mb-1 p-2 rounded-lg hover:bg-accent-purple/[0.02] transition-colors">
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

          {low.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-white/[0.04] pb-2">
                <h3 className="text-[14px] font-bold text-txt-faint uppercase tracking-wider">Low ({low.length})</h3>
              </div>
              {low.slice(0, 10).map((a, i) => (
                <div key={`l-${i}`} className="mb-1 p-2 rounded-lg">
                  {a.url ? (
                    <a href={a.url} target="_blank" rel="noopener noreferrer" className="text-[11px] text-txt-faint line-clamp-1 hover:text-accent-purpleLight transition-colors">
                      {a.title}
                    </a>
                  ) : (
                    <p className="text-[11px] text-txt-faint line-clamp-1">{a.title}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </MainLayout>
  );
}
