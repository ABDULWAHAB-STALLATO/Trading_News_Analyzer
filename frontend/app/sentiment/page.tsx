"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function SentimentGauge({ label, data, color }: { label: string; data: any; color: string }) {
  if (!data) return null;
  const bull = data.bullish_pct || 0;
  const bear = data.bearish_pct || 0;
  const neutral = data.neutral_pct || 0;
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-[14px] font-semibold text-white">{label}</span>
        <span className={`text-[13px] font-mono font-bold ${data.bias === "bullish" ? "text-bullish" : data.bias === "bearish" ? "text-bearish" : "text-txt-muted"}`}>
          {data.bias?.toUpperCase()} ({(data.weighted_sentiment * 100) >= 0 ? "+" : ""}{(data.weighted_sentiment * 100).toFixed(1)})
        </span>
      </div>
      <div className="flex h-2 rounded-full overflow-hidden">
        <div className="bg-bullish transition-all" style={{ width: `${bull}%` }} />
        <div className="bg-[#8B94A7] transition-all" style={{ width: `${neutral}%` }} />
        <div className="bg-bearish transition-all" style={{ width: `${bear}%` }} />
      </div>
      <div className="flex justify-between text-[11px] font-mono">
        <span className="text-bullish">{bull.toFixed(0)}% bullish ({data.bullish})</span>
        <span className="text-txt-muted">{neutral.toFixed(0)}% neutral</span>
        <span className="text-bearish">{bear.toFixed(0)}% bearish ({data.bearish})</span>
      </div>
      <div className="grid grid-cols-2 gap-2 text-[11px]">
        <div className="p-2 rounded-lg bg-bullish/5 border border-bullish/10">
          <span className="text-txt-muted">High-Impact Bullish</span>
          <div className="text-bullish font-bold font-mono">{data.high_impact_bullish || 0}</div>
        </div>
        <div className="p-2 rounded-lg bg-bearish/5 border border-bearish/10">
          <span className="text-txt-muted">High-Impact Bearish</span>
          <div className="text-bearish font-bold font-mono">{data.high_impact_bearish || 0}</div>
        </div>
      </div>
      <div className="text-[11px] text-txt-secondary leading-relaxed p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.06]">
        Weighted score: <span className={data.weighted_sentiment > 0 ? "text-bullish" : "text-bearish"}>{(data.weighted_sentiment * 100).toFixed(1)}</span> |
        Net: {(data.net_sentiment * 100).toFixed(1)} |
        Total: {data.total_articles} articles
      </div>
    </div>
  );
}

function NarrativeCard({ title, narrative, bias }: { title: string; narrative: string; bias: string }) {
  return (
    <Card className={`border-l-2 ${bias === "bullish" ? "border-l-bullish" : bias === "bearish" ? "border-l-bearish" : "border-l-[#8B94A7]"}`}>
      <div className="flex items-center gap-2 mb-2">
        <span className={`text-[11px] font-bold uppercase ${bias === "bullish" ? "text-bullish" : bias === "bearish" ? "text-bearish" : "text-txt-muted"}`}>{bias}</span>
      </div>
      <p className="text-[13px] text-txt-secondary leading-relaxed">{narrative}</p>
    </Card>
  );
}

export default function SentimentPage() {
  const [data, setData] = useState<any>(null);
  const [headlines, setHeadlines] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      const r = await Promise.allSettled([aiAPI.getSentiment(), aiAPI.getNewsImpact()]);
      if (r[0].status === "fulfilled") setData(r[0].value.data);
      else toast.error("Failed to load sentiment");
      if (r[1].status === "fulfilled") setHeadlines(r[1].value.data.sort((a: any, b: any) => Math.abs(b.gold_impact_score || 0) - Math.abs(a.gold_impact_score || 0)));
      setLoading(false);
    };
    fetch();
  }, []);

  if (loading) return <MainLayout><div className="text-center py-20 text-txt-muted">Loading sentiment data...</div></MainLayout>;

  return (
    <MainLayout>
      <h1 className="text-display text-white mb-6">Market <span className="text-gradient-purple">Sentiment</span></h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-5">
        <Card>
          <h3 className="text-card text-white mb-4">Gold Sentiment</h3>
          <SentimentGauge label="Gold (XAU/USD)" data={data?.gold} color="#F59E0B" />
        </Card>
        <Card>
          <h3 className="text-card text-white mb-4">US100 Sentiment</h3>
          <SentimentGauge label="US100 (NASDAQ 100)" data={data?.us100} color="#8B5CF6" />
        </Card>
        <Card>
          <h3 className="text-card text-white mb-4">Overall Sentiment</h3>
          <SentimentGauge label="All Assets" data={data?.overall} color="#3B82F6" />
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-5">
        <NarrativeCard title="Gold" narrative={data?.gold_narrative || ""} bias={data?.gold?.bias} />
        <NarrativeCard title="US100" narrative={data?.us100_narrative || ""} bias={data?.us100?.bias} />
        <NarrativeCard title="Market Overall" narrative={data?.overall_narrative || ""} bias={data?.overall?.bias} />
      </div>

      <Card>
        <h3 className="text-card text-white mb-4">News Impact Ranking</h3>
        {headlines.length > 0 ? (
          <div className="space-y-2 max-h-[500px] overflow-y-auto">
            {headlines.filter((h: any) => h.impact_level === "high").map((h: any, i: number) => (
              <div key={i} className="p-3 rounded-xl border border-bearish/30 bg-bearish/5 border-l-2 border-l-bearish">
                <span className="text-[9px] font-bold text-bearish uppercase">HIGH IMPACT</span>
                <p className="text-[13px] text-white font-medium line-clamp-2 mt-1">{h.title}</p>
                <div className="flex items-center gap-2 mt-1">
                  {h.affects_gold && <span className={`text-[10px] px-1.5 py-0.5 rounded ${h.gold_impact === "positive" ? "badge-green" : h.gold_impact === "negative" ? "badge-red" : "badge-neutral"}`}>GOLD {h.gold_impact?.toUpperCase()}</span>}
                  {h.affects_us100 && <span className={`text-[10px] px-1.5 py-0.5 rounded ${h.us100_impact === "positive" ? "badge-green" : h.us100_impact === "negative" ? "badge-red" : "badge-neutral"}`}>US100 {h.us100_impact?.toUpperCase()}</span>}
                  <span className="text-[10px] text-txt-faint">{h.source}</span>
                </div>
              </div>
            ))}
            {headlines.filter((h: any) => h.impact_level === "moderate").slice(0, 5).map((h: any, i: number) => (
              <div key={i} className="p-3 rounded-xl border border-accent-purple/[0.06]">
                <span className="text-[9px] font-bold text-warn uppercase">MODERATE</span>
                <p className="text-[13px] text-white font-medium line-clamp-1">{h.title}</p>
              </div>
            ))}
          </div>
        ) : <p className="text-txt-muted text-center py-4">No data</p>}
      </Card>
    </MainLayout>
  );
}
