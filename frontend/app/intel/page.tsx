"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime } from "@/lib/utils";
import { Zap, ExternalLink, Filter, TrendingUp, TrendingDown, Minus, Globe, Shield, Cpu, Newspaper } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function ImpactBadge({ impact, label }: { impact: string; label: string }) {
  if (impact === "positive") return <span className="text-[10px] px-2 py-0.5 rounded-full bg-bullish/12 text-bullish font-semibold border border-bullish/20">{label} +</span>;
  if (impact === "negative") return <span className="text-[10px] px-2 py-0.5 rounded-full bg-bearish/12 text-bearish font-semibold border border-bearish/20">{label} -</span>;
  return <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/[0.05] text-txt-muted border border-white/[0.08]">{label} ~</span>;
}

function CategoryBadge({ cat }: { cat: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    gold: { label: "GOLD", cls: "badge-yellow" },
    us100: { label: "US100", cls: "badge-purple" },
    usd: { label: "USD", cls: "badge-blue" },
    trump: { label: "TRUMP", cls: "badge-yellow" },
    geopolitics: { label: "GEO", cls: "badge-red" },
    ai_tech: { label: "AI/TECH", cls: "badge-purple" },
  };
  const m = map[cat] || { label: cat, cls: "badge-neutral" };
  return <span className={`text-[9px] px-1.5 py-0.5 rounded ${m.cls}`}>{m.label}</span>;
}

function NewsCard({ article }: { article: any }) {
  const isTier1 = article.is_tier1;
  return (
    <div className={`p-4 rounded-xl border transition-colors ${isTier1 ? "border-accent-purple/20 bg-accent-purple/[0.03]" : "border-accent-purple/[0.06]"} ${article.importance >= 3 ? "border-l-2 border-l-bearish" : ""}`}>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          {isTier1 && <Zap className="w-3 h-3 text-accent-purpleLight" />}
          <span className={`text-[10px] font-semibold ${isTier1 ? "text-accent-purpleLight" : "text-txt-faint"}`}>{article.source}</span>
          <span className={`text-[9px] px-1.5 py-0.5 rounded ${isTier1 ? "bg-accent-purple/10 text-accent-purpleLight" : "bg-white/[0.04] text-txt-faint"}`}>{article.source_tier}</span>
          {article.volatility === "High" && <span className="text-[9px] px-1.5 py-0.5 rounded bg-bearish/10 text-bearish font-bold">HIGH VOL</span>}
        </div>
        <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(article.published_at)} {pktTime(article.published_at)} PKT</span>
      </div>
      {article.url ? (
        <a href={article.url} target="_blank" rel="noopener noreferrer" className="text-[14px] text-white font-semibold line-clamp-2 hover:text-accent-purpleLight transition-colors flex items-center gap-1">
          {article.title} <ExternalLink className="w-3 h-3 flex-shrink-0 opacity-50" />
        </a>
      ) : (
        <p className="text-[14px] text-white font-semibold line-clamp-2">{article.title}</p>
      )}
      {article.summary && <p className="text-[12px] text-txt-muted mt-1 line-clamp-2">{article.summary}</p>}
      <div className="flex items-center gap-2 mt-2 flex-wrap">
        {article.categories?.map((cat: string) => <CategoryBadge key={cat} cat={cat} />)}
        <ImpactBadge impact={article.gold_impact} label="GOLD" />
        <ImpactBadge impact={article.us100_impact} label="US100" />
        <span className="text-[9px] text-txt-faint">USD {article.usd_impact}</span>
        <span className="text-[9px] text-txt-faint ml-auto">Confidence: {article.confidence}%</span>
      </div>
    </div>
  );
}

export default function IntelPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await aiAPI.getNewsIntelligence();
        setData(res.data);
      } catch { toast.error("Failed to load news intelligence"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 2 * 60 * 1000);
    return () => clearInterval(iv);
  }, []);

  const filterArticles = (articles: any[]) => {
    if (filter === "all") return articles;
    if (filter === "gold") return articles.filter(a => a.categories?.includes("gold"));
    if (filter === "us100") return articles.filter(a => a.categories?.includes("us100"));
    if (filter === "trump") return articles.filter(a => a.categories?.includes("trump"));
    if (filter === "geopolitics") return articles.filter(a => a.categories?.includes("geopolitics"));
    if (filter === "ai") return articles.filter(a => a.categories?.includes("ai_tech"));
    if (filter === "breaking") return articles.filter(a => a.volatility === "High");
    return articles;
  };

  if (loading) return <MainLayout><div className="text-center py-20 text-txt-muted">Loading news intelligence...</div></MainLayout>;
  if (!data) return <MainLayout><div className="text-center py-20 text-txt-muted">No data</div></MainLayout>;

  const tier1 = filterArticles(data.tier1 || []);
  const tier2 = filterArticles(data.tier2 || []);

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-2">
        <Zap className="w-6 h-6 text-accent-purpleLight" />
        <h1 className="text-display text-white">News <span className="text-gradient-purple">Intelligence</span></h1>
      </div>
      <p className="text-[13px] text-txt-muted mb-2">FinancialJuice + First Squawk (Tier 1) · Reuters + Bloomberg (Tier 2) · All times PKT</p>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mb-4">
        {Object.entries(data.categories || {}).map(([cat, count]) => (
          <div key={cat} className="p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08] text-center">
            <div className="text-[18px] font-bold font-mono text-white">{count as number}</div>
            <div className="text-[10px] text-txt-muted uppercase">{cat.replace("_", " ")}</div>
          </div>
        ))}
      </div>

      <div className="flex items-center gap-2 mb-4 flex-wrap">
        {["all", "gold", "us100", "trump", "geopolitics", "ai", "breaking"].map((f) => (
          <button key={f} onClick={() => setFilter(f)}
            className={`px-3 py-1.5 rounded-badge text-[12px] font-medium transition-colors ${filter === f ? "bg-accent-purple text-white" : "bg-white/[0.04] text-txt-muted hover:text-white"}`}>
            {f === "all" ? `All (${data.total})` : f === "ai" ? "AI/Tech" : f === "breaking" ? "Breaking" : f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Zap className="w-4 h-4 text-accent-purpleLight" />
            <h3 className="text-card text-white">Tier 1 - Primary Sources</h3>
            <span className="text-[10px] text-accent-purpleLight bg-accent-purple/10 px-1.5 py-0.5 rounded">{tier1.length}</span>
          </div>
          <div className="space-y-3">
            {tier1.map((article, i) => <NewsCard key={`t1-${i}`} article={article} />)}
            {tier1.length === 0 && <p className="text-[12px] text-txt-muted">No Tier 1 articles match filter</p>}
          </div>
        </div>
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Newspaper className="w-4 h-4 text-txt-muted" />
            <h3 className="text-card text-white">Tier 2 - Verification</h3>
            <span className="text-[10px] text-txt-muted bg-white/[0.04] px-1.5 py-0.5 rounded">{tier2.length}</span>
          </div>
          <div className="space-y-3">
            {tier2.map((article, i) => <NewsCard key={`t2-${i}`} article={article} />)}
            {tier2.length === 0 && <p className="text-[12px] text-txt-muted">No Tier 2 articles match filter</p>}
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
