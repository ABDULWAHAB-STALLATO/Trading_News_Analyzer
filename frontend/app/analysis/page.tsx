"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime, formatPercent, getChangeColor } from "@/lib/utils";
import { TrendingUp, TrendingDown, AlertTriangle, Calendar, Target, BarChart3 } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function EventRow({ evt, showActual }: { evt: any; showActual?: boolean }) {
  const imp = evt.importance || 1;
  const impColor = imp >= 3 ? "text-bearish" : imp === 2 ? "text-warn" : "text-txt-muted";
  const impBg = imp >= 3 ? "bg-bearish/10" : imp === 2 ? "bg-warn/10" : "bg-white/[0.04]";
  const stars = imp >= 3 ? "★★★★★" : imp === 2 ? "★★★★☆" : "★★★☆☆";

  return (
    <div className={`flex items-center gap-3 p-3 rounded-xl border ${imp >= 3 ? "border-l-2 border-l-bearish border-bearish/20 bg-bearish/[0.03]" : imp === 2 ? "border-l-2 border-l-warn border-warn/10" : "border-accent-purple/[0.06]"} hover:bg-accent-purple/[0.02] transition-colors`}>
      <div className="flex flex-col items-center w-20 flex-shrink-0">
        <span className="text-[10px] font-semibold text-accent-purpleLight">{pktShortDate(evt.date)}</span>
        <span className="text-[14px] font-bold font-mono text-white">{pktTime(evt.date)}</span>
        <span className="text-[8px] text-txt-faint">PKT</span>
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <span className="text-[13px] text-white font-medium line-clamp-1">{evt.event_name}</span>
        </div>
        <div className="flex items-center gap-2 mt-1 flex-wrap">
          <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${impBg} ${impColor}`}>{stars}</span>
          {evt.forecast && <span className="text-[10px] text-txt-faint">Fcst: <span className="text-accent-purpleLight font-mono">{evt.forecast}</span></span>}
          {evt.previous && <span className="text-[10px] text-txt-faint">Prev: <span className="text-txt-muted font-mono">{evt.previous}</span></span>}
          {showActual && evt.actual && <span className="text-[10px] text-bullish font-semibold">Actual: <span className="font-mono">{evt.actual}</span></span>}
        </div>
      </div>
    </div>
  );
}

function BiasCard({ label, bias, bullish, bearish }: { label: string; bias: string; bullish: number; bearish: number }) {
  const biasColor = bias === "bullish" ? "text-bullish" : bias === "bearish" ? "text-bearish" : "text-txt-muted";
  const biasBg = bias === "bullish" ? "bg-bullish/10" : bias === "bearish" ? "bg-bearish/10" : "bg-white/[0.04]";
  return (
    <div className="p-4 rounded-xl border border-accent-purple/[0.06]">
      <div className="text-[11px] text-txt-muted uppercase tracking-wider mb-1">{label}</div>
      <div className={`text-[20px] font-bold font-mono ${biasColor}`}>{bias.toUpperCase()}</div>
      <div className="flex items-center gap-3 mt-2 text-[10px]">
        <span className="text-bullish">{bullish} bullish factors</span>
        <span className="text-bearish">{bearish} bearish factors</span>
      </div>
      <div className="flex h-1.5 rounded-full overflow-hidden mt-2">
        <div className="bg-bullish" style={{ width: `${bullish + bearish > 0 ? (bullish / (bullish + bearish)) * 100 : 50}%` }} />
        <div className="bg-bearish" style={{ width: `${bullish + bearish > 0 ? (bearish / (bullish + bearish)) * 100 : 50}%` }} />
      </div>
    </div>
  );
}

export default function EconomicAnalysisPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await aiAPI.getEconomicAnalysis();
        setData(res.data);
      } catch { toast.error("Failed to load economic analysis"); }
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 5 * 60 * 1000);
    return () => clearInterval(iv);
  }, []);

  if (loading) return <MainLayout><div className="text-center py-20 text-txt-muted">Loading economic analysis...</div></MainLayout>;
  if (!data) return <MainLayout><div className="text-center py-20 text-txt-muted">No data available</div></MainLayout>;

  const outlook = data.weekly_outlook || {};
  const review = data.five_day_review || {};
  const upcoming = data.five_day_outlook || {};
  const highImpact = data.high_impact_events || [];
  const md = data.market_data || {};

  return (
    <MainLayout>
      <h1 className="text-display text-white mb-1">Economic <span className="text-gradient-purple">Analysis</span></h1>
      <p className="text-[13px] text-txt-muted mb-5">ForexFactory Economic Calendar · 5-Day Review & Outlook · All times PKT</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div className="card-static p-4 text-center">
          <span className="text-[11px] text-txt-muted uppercase">Gold</span>
          <div className="text-[24px] font-bold font-mono text-white">${md.gold?.price?.toFixed(2) || "---"}</div>
          <div className={`text-[13px] font-mono ${getChangeColor(md.gold?.change || 0)}`}>{formatPercent(md.gold?.change_pct || 0)}</div>
        </div>
        <div className="card-static p-4 text-center">
          <span className="text-[11px] text-txt-muted uppercase">US100</span>
          <div className="text-[24px] font-bold font-mono text-white">{md.us100?.price?.toFixed(0) || "---"}</div>
          <div className={`text-[13px] font-mono ${getChangeColor(md.us100?.change || 0)}`}>{formatPercent(md.us100?.change_pct || 0)}</div>
        </div>
        <BiasCard label="Gold Bias" bias={outlook.gold_bias} bullish={outlook.gold_bullish_factors} bearish={outlook.gold_bearish_factors} />
        <BiasCard label="US100 Bias" bias={outlook.us100_bias} bullish={outlook.us100_bullish_factors} bearish={outlook.us100_bearish_factors} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-6">
        <Card>
          <div className="flex items-center gap-2 mb-3"><Calendar className="w-4 h-4 text-accent-purpleLight" /><h3 className="text-card text-white">5-Day Review</h3></div>
          <div className="text-[13px] text-txt-secondary">{review.event_count || 0} past events reviewed</div>
          {review.past_events?.slice(0, 5).map((evt: any, i: number) => (
            <div key={i} className="mt-2"><EventRow evt={evt} showActual /></div>
          ))}
          {(!review.past_events || review.past_events.length === 0) && <p className="text-[12px] text-txt-muted mt-2">No past events recorded</p>}
        </Card>
        <Card>
          <div className="flex items-center gap-2 mb-3"><TrendingUp className="w-4 h-4 text-accent-purpleLight" /><h3 className="text-card text-white">5-Day Outlook</h3></div>
          <div className="text-[13px] text-txt-secondary">{upcoming.event_count || 0} upcoming events ({upcoming.high_impact_count || 0} high impact)</div>
          {upcoming.upcoming_events?.slice(0, 8).map((evt: any, i: number) => (
            <div key={i} className="mt-2"><EventRow evt={evt} /></div>
          ))}
        </Card>
        <Card>
          <div className="flex items-center gap-2 mb-3"><AlertTriangle className="w-4 h-4 text-bearish" /><h3 className="text-card text-white">High Impact Events</h3></div>
          <div className="text-[13px] text-txt-secondary">{highImpact.length} events requiring attention</div>
          {highImpact.map((evt: any, i: number) => (
            <div key={i} className="mt-2"><EventRow evt={evt} /></div>
          ))}
          {highImpact.length === 0 && <p className="text-[12px] text-txt-muted mt-2">No high impact events in next 5 days</p>}
        </Card>
      </div>

      <Card className="mb-6">
        <div className="flex items-center gap-2 mb-4"><BarChart3 className="w-4 h-4 text-accent-purpleLight" /><h3 className="text-card text-white">Weekly Fundamental Outlook</h3></div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div className="p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
            <div className="text-[11px] text-txt-muted uppercase mb-1">USD Outlook</div>
            <div className={`text-[18px] font-bold font-mono ${outlook.usd_bias === "bullish" ? "text-bullish" : outlook.usd_bias === "bearish" ? "text-bearish" : "text-txt-muted"}`}>{outlook.usd_bias?.toUpperCase()}</div>
          </div>
          <div className="p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
            <div className="text-[11px] text-txt-muted uppercase mb-1">Dominant Theme</div>
            <div className="text-[13px] text-white font-medium">{outlook.dominant_theme || "Mixed signals"}</div>
          </div>
          <div className="p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
            <div className="text-[11px] text-txt-muted uppercase mb-1">Confidence</div>
            <div className={`text-[18px] font-bold ${outlook.confidence === "High" ? "text-bullish" : outlook.confidence === "Medium" ? "text-warn" : "text-txt-muted"}`}>{outlook.confidence || "Low"}</div>
          </div>
        </div>
        <div className="text-[13px] text-txt-secondary leading-relaxed">
          <p className="mb-2"><strong className="text-white">Gold ({outlook.gold_bias?.toUpperCase()})</strong>: {outlook.gold_bullish_factors || 0} bullish factors vs {outlook.gold_bearish_factors || 0} bearish factors from {outlook.gold_news_count || 0} news articles analyzed.</p>
          <p className="mb-2"><strong className="text-white">US100 ({outlook.us100_bias?.toUpperCase()})</strong>: {outlook.us100_bullish_factors || 0} bullish factors vs {outlook.us100_bearish_factors || 0} bearish factors from {outlook.us100_news_count || 0} news articles analyzed.</p>
          <p>Total news analyzed: {outlook.total_news_analyzed || 0} articles across 16+ sources including FinancialJuice, First Squawk, ForexFactory, and X/Twitter.</p>
        </div>
      </Card>
    </MainLayout>
  );
}
