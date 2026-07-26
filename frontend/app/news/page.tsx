"use client";
import React, { useEffect, useState, useCallback, useRef } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { newsAPI } from "@/lib/api";
import { timeAgo } from "@/lib/utils";
import { AlertTriangle } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function useDebounce(value: string, delay: number) {
  const [debouncedValue, setDebouncedValue] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);
  return debouncedValue;
}

export default function NewsPage() {
  const [articles, setArticles] = useState<any[]>([]);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const debouncedSearch = useDebounce(search, 300);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const params: any = { page_size: 100 };
        if (filter === "gold") params.affects_gold = true;
        if (filter === "us100") params.affects_us100 = true;
        if (debouncedSearch) params.search = debouncedSearch;
        const res = await newsAPI.getNews(params);
        setArticles(res.data.items || []);
      } catch { toast.error("Failed to load news"); }
      setLoading(false);
    };
    fetch();
  }, [filter, debouncedSearch]);

  const highImpact = articles.filter(a => a.impact_level === "high");
  const moderateImpact = articles.filter(a => a.impact_level === "moderate");
  const lowImpact = articles.filter(a => !a.impact_level || a.impact_level === "low");

  return (
    <MainLayout>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-display text-white">Headlines</h1>
        <span className="text-[11px] text-txt-muted font-mono">{articles.length} articles</span>
      </div>

      <div className="flex items-center gap-2 mb-4 flex-wrap">
        {["all", "gold", "us100"].map((f) => (
          <button key={f} onClick={() => setFilter(f)}
            className={`px-3 py-1.5 rounded-badge text-[12px] font-medium transition-colors ${filter === f ? "bg-accent-purple text-white" : "bg-white/[0.04] text-txt-muted hover:text-white"}`}>
            {f === "all" ? "All" : f === "gold" ? "Gold Only" : "US100 Only"}
          </button>
        ))}
        <input type="text" placeholder="Search..." value={search} onChange={(e) => setSearch(e.target.value)}
          className="input-base w-48 ml-auto" />
      </div>

      {loading ? (
        <div className="text-center py-12 text-txt-muted">Loading headlines...</div>
      ) : (
        <div className="space-y-6">
          {highImpact.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-bearish/30 pb-2">
                <AlertTriangle className="w-4 h-4 text-bearish" />
                <h3 className="text-[14px] font-bold text-bearish uppercase tracking-wider">High Impact ({highImpact.length})</h3>
              </div>
              {highImpact.map((a, i) => (
                <div key={`h-${i}`} className="mb-3 p-4 rounded-xl bg-bearish/[0.06] border border-bearish/20 border-l-4 border-l-bearish">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[10px] font-bold text-bearish uppercase tracking-wider bg-bearish/10 px-2 py-0.5 rounded">HIGH IMPACT</span>
                    <span className="text-[10px] text-txt-faint font-mono">{a.source} · {timeAgo(a.published_at)}</span>
                  </div>
                  <p className="text-[14px] text-white font-semibold line-clamp-2">{a.title}</p>
                  {a.summary && <p className="text-[12px] text-txt-muted mt-1 line-clamp-2">{a.summary}</p>}
                  <div className="flex items-center gap-2 mt-3 flex-wrap">
                    {a.affects_gold && <span className={`text-[10px] px-2 py-0.5 rounded-full ${a.gold_impact === "positive" ? "bg-bullish/12 text-bullish border border-bullish/20" : a.gold_impact === "negative" ? "bg-bearish/12 text-bearish border border-bearish/20" : "bg-white/[0.05] text-txt-muted border border-white/[0.08]"}`}>GOLD {a.gold_impact?.toUpperCase()}</span>}
                    {a.affects_us100 && <span className={`text-[10px] px-2 py-0.5 rounded-full ${a.us100_impact === "positive" ? "bg-bullish/12 text-bullish border border-bullish/20" : a.us100_impact === "negative" ? "bg-bearish/12 text-bearish border border-bearish/20" : "bg-white/[0.05] text-txt-muted border border-white/[0.08]"}`}>US100 {a.us100_impact?.toUpperCase()}</span>}
                    {a.is_trump && <span className="text-[10px] px-2 py-0.5 rounded-full bg-accent-purple/10 text-accent-purpleLight border border-accent-purple/20">TRUMP</span>}
                  </div>
                </div>
              ))}
            </div>
          )}

          {moderateImpact.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-warn/20 pb-2">
                <h3 className="text-[14px] font-bold text-warn uppercase tracking-wider">Moderate Impact ({moderateImpact.length})</h3>
              </div>
              {moderateImpact.slice(0, 10).map((a, i) => (
                <div key={`m-${i}`} className="mb-2 p-3 rounded-xl border border-warn/10 border-l-2 border-l-warn hover:bg-accent-purple/[0.02] transition-colors">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-[9px] font-semibold text-warn uppercase">MODERATE</span>
                    <span className="text-[10px] text-txt-faint">{timeAgo(a.published_at)}</span>
                  </div>
                  <p className="text-[13px] text-white font-medium line-clamp-2">{a.title}</p>
                  <div className="flex items-center gap-2 mt-1">
                    {a.affects_gold && <span className="text-[9px] px-1.5 py-0.5 rounded bg-gold-500/10 text-gold-500">G</span>}
                    {a.affects_us100 && <span className="text-[9px] px-1.5 py-0.5 rounded bg-accent-purple/10 text-accent-purpleLight">U</span>}
                    <span className="text-[9px] text-txt-faint">{a.source}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {lowImpact.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3 border-b border-white/[0.05] pb-2">
                <h3 className="text-[14px] font-bold text-txt-muted uppercase tracking-wider">Low Impact ({lowImpact.length})</h3>
              </div>
              {lowImpact.slice(0, 10).map((a, i) => (
                <div key={`l-${i}`} className="mb-1 p-2 rounded-lg hover:bg-accent-purple/[0.02] transition-colors">
                  <p className="text-[12px] text-txt-secondary line-clamp-1">{a.title}</p>
                  <div className="flex items-center gap-2 mt-0.5">
                    <span className="text-[9px] text-txt-faint">{a.source} · {timeAgo(a.published_at)}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </MainLayout>
  );
}
