"use client";
import React, { useEffect, useState, useCallback } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { marketAPI, aiAPI } from "@/lib/api";
import { useMarketStore } from "@/stores/marketStore";
import { formatPercent, getChangeColor, pktShortDate, pktTime } from "@/lib/utils";
import { TrendingUp, Clock } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function DashboardPage() {
  const { setGoldData, setUS100Data, goldData, us100Data } = useMarketStore();
  const [goldAnalysis, setGoldAnalysis] = useState<any>(null);
  const [us100Analysis, setUS100Analysis] = useState<any>(null);
  const [drivers, setDrivers] = useState<any>(null);
  const [calendar, setCalendar] = useState<any[]>([]);
  const [trumpTracker, setTrumpTracker] = useState<any[]>([]);
  const [geoRisk, setGeoRisk] = useState<any[]>([]);
  const [headlines, setHeadlines] = useState<any[]>([]);
  const [marketContext, setMarketContext] = useState<any>(null);
  const [pricesLoaded, setPricesLoaded] = useState(false);

  const fetchPrices = useCallback(async () => {
    const results = await Promise.allSettled([
      marketAPI.getGold(),
      marketAPI.getUS100(),
    ]);
    if (results[0].status === "fulfilled") setGoldData(results[0].value.data);
    if (results[1].status === "fulfilled") setUS100Data(results[1].value.data);
    setPricesLoaded(true);
  }, [setGoldData, setUS100Data]);

  const fetchHeavy = useCallback(async () => {
    const results = await Promise.allSettled([
      aiAPI.getGoldAnalysis(),
      aiAPI.getUS100Analysis(),
      aiAPI.getAssetDrivers(),
      aiAPI.getCalendar(),
      aiAPI.getTrumpTracker(),
      aiAPI.getGeopoliticalRisk(),
      aiAPI.getNewsImpact(),
    ]);
    const [ga, ua, dr, cal, tr, geo, hl] = results;
    if (ga.status === "fulfilled") setGoldAnalysis(ga.value.data);
    if (ua.status === "fulfilled") setUS100Analysis(ua.value.data);
    if (dr.status === "fulfilled") setDrivers(dr.value.data);
    if (cal.status === "fulfilled") setCalendar(cal.value.data);
    if (tr.status === "fulfilled") setTrumpTracker(tr.value.data);
    if (geo.status === "fulfilled") setGeoRisk(geo.value.data);
    if (hl.status === "fulfilled") setHeadlines(hl.value.data);
  }, []);

  const fetchContext = useCallback(async () => {
    try {
      const res = await aiAPI.getMarketContext();
      setMarketContext(res.data);
    } catch {}
  }, []);

  useEffect(() => {
    fetchPrices();
    const priceIv = setInterval(fetchPrices, 15000);
    const heavyIv = setInterval(fetchHeavy, 60000);
    const contextIv = setInterval(fetchContext, 300000);
    setTimeout(fetchHeavy, 2000);
    setTimeout(fetchContext, 5000);
    return () => { clearInterval(priceIv); clearInterval(heavyIv); clearInterval(contextIv); };
  }, [fetchPrices, fetchHeavy, fetchContext]);

  return (
    <MainLayout>
      <h1 className="text-display text-white mb-4">Dashboard</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <Card>
          <div className="flex items-center justify-between mb-2"><span className="text-label font-semibold text-txt-muted">GOLD</span><TrendingUp className="w-4 h-4 text-gold-500" /></div>
          <div className="text-display font-bold font-mono text-white">{goldData ? `$${goldData.current_price?.toFixed(2)}` : "---"}</div>
          <div className={`text-sm font-mono font-semibold mt-1 ${getChangeColor(goldData?.daily_change_percent ?? 0)}`}>
            {goldData ? `${formatPercent(goldData.daily_change_percent ?? 0)} (${(goldData.daily_change ?? 0) >= 0 ? "+" : ""}$${(goldData.daily_change ?? 0).toFixed(2)} / ${((goldData.daily_change ?? 0) / 0.01).toFixed(1)} pips)` : ""}
          </div>
        </Card>
        <Card>
          <div className="flex items-center justify-between mb-2"><span className="text-label font-semibold text-txt-muted">US100</span><TrendingUp className="w-4 h-4 text-accent-purpleLight" /></div>
          <div className="text-display font-bold font-mono text-white">{us100Data ? us100Data.current_price?.toFixed(0) : "---"}</div>
          <div className={`text-sm font-mono font-semibold mt-1 ${getChangeColor(us100Data?.daily_change_percent ?? 0)}`}>
            {us100Data ? `${formatPercent(us100Data.daily_change_percent ?? 0)} (${(us100Data.daily_change ?? 0) >= 0 ? "+" : ""}${(us100Data.daily_change ?? 0).toFixed(0)} pts)` : ""}
          </div>
        </Card>
        <Card>
          <div className="flex items-center justify-between mb-2"><span className="text-label font-semibold text-txt-muted">GOLD BIAS</span><TrendingUp className="w-4 h-4 text-gold-500" /></div>
          <div className={`text-[28px] font-bold font-mono ${goldAnalysis?.direction === "bullish" ? "text-bullish" : goldAnalysis?.direction === "bearish" ? "text-bearish" : "text-txt-muted"}`}>
            {marketContext?.gold_outlook?.direction?.toUpperCase() || goldAnalysis?.direction?.toUpperCase() || "---"}
          </div>
          <div className="text-xs text-txt-muted mt-1">
            {marketContext?.gold_outlook?.bullish_factors || goldAnalysis?.bullish_score?.toFixed(0) || "0"}% bullish / {marketContext?.gold_outlook?.bearish_factors || goldAnalysis?.bearish_score?.toFixed(0) || "0"}% bearish
          </div>
        </Card>
        <Card>
          <div className="flex items-center justify-between mb-2"><span className="text-label font-semibold text-txt-muted">US100 BIAS</span><TrendingUp className="w-4 h-4 text-accent-purpleLight" /></div>
          <div className={`text-[28px] font-bold font-mono ${us100Analysis?.direction === "bullish" ? "text-bullish" : us100Analysis?.direction === "bearish" ? "text-bearish" : "text-txt-muted"}`}>
            {marketContext?.us100_outlook?.direction?.toUpperCase() || us100Analysis?.direction?.toUpperCase() || "---"}
          </div>
          <div className="text-xs text-txt-muted mt-1">
            {marketContext?.us100_outlook?.bullish_factors || us100Analysis?.bullish_score?.toFixed(0) || "0"}% bullish / {marketContext?.us100_outlook?.bearish_factors || us100Analysis?.bearish_score?.toFixed(0) || "0"}% bearish
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-5">
        <Card>
          <h3 className="text-card text-white mb-3">What's Driving Gold</h3>
          {drivers?.gold?.high_impact?.length > 0 && (
            <div className="mb-3 p-2 rounded-xl bg-bearish/10 border border-bearish/20">
              <span className="text-[10px] font-bold text-bearish uppercase tracking-wider">HIGH IMPACT</span>
              {drivers.gold.high_impact.map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bearish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-2">{f.title}</span></div>
              ))}
            </div>
          )}
          {drivers?.gold?.bullish_factors?.length > 0 && (
            <div className="mb-3">
              <span className="text-[10px] font-semibold text-bullish uppercase tracking-wider">Bullish ({drivers.gold.bullish_count})</span>
              {drivers.gold.bullish_factors.slice(0, 3).map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bullish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-1">{f.title}</span></div>
              ))}
            </div>
          )}
          {drivers?.gold?.bearish_factors?.length > 0 && (
            <div>
              <span className="text-[10px] font-semibold text-bearish uppercase tracking-wider">Bearish ({drivers.gold.bearish_count})</span>
              {drivers.gold.bearish_factors.slice(0, 3).map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bearish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-1">{f.title}</span></div>
              ))}
            </div>
          )}
          {!drivers && pricesLoaded && <p className="text-xs text-txt-muted">Loading drivers...</p>}
        </Card>

        <Card>
          <h3 className="text-card text-white mb-3">What's Driving US100</h3>
          {drivers?.us100?.high_impact?.length > 0 && (
            <div className="mb-3 p-2 rounded-xl bg-bearish/10 border border-bearish/20">
              <span className="text-[10px] font-bold text-bearish uppercase">HIGH IMPACT</span>
              {drivers.us100.high_impact.map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bearish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-2">{f.title}</span></div>
              ))}
            </div>
          )}
          {drivers?.us100?.bullish_factors?.length > 0 && (
            <div className="mb-3">
              <span className="text-[10px] font-semibold text-bullish uppercase">Bullish ({drivers.us100.bullish_count})</span>
              {drivers.us100.bullish_factors.slice(0, 3).map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bullish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-1">{f.title}</span></div>
              ))}
            </div>
          )}
          {drivers?.us100?.bearish_factors?.length > 0 && (
            <div>
              <span className="text-[10px] font-semibold text-bearish uppercase">Bearish ({drivers.us100.bearish_count})</span>
              {drivers.us100.bearish_factors.slice(0, 3).map((f: any, i: number) => (
                <div key={i} className="flex items-start gap-2 mt-1.5"><div className="w-1.5 h-1.5 rounded-full bg-bearish mt-1.5 flex-shrink-0" /><span className="text-[12px] text-txt-secondary line-clamp-1">{f.title}</span></div>
              ))}
            </div>
          )}
          {!drivers && pricesLoaded && <p className="text-xs text-txt-muted">Loading drivers...</p>}
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-5">
        <Card>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-card text-white">Economic Calendar</h3>
            <a href="/calendar" className="text-[11px] text-accent-purpleLight hover:underline">View All</a>
          </div>
          <div className="space-y-2">
            {calendar.length === 0 && pricesLoaded && <p className="text-xs text-txt-muted">Loading calendar...</p>}
            {calendar.slice(0, 6).map((evt: any, i: number) => (
              <div key={i} className={`flex items-center gap-3 p-3 rounded-xl border border-accent-purple/[0.06] ${evt.importance === 3 ? "border-l-2 border-l-warn" : ""}`}>
                <div className="flex flex-col items-center w-20 flex-shrink-0">
                  <span className="text-[10px] font-semibold text-accent-purpleLight">{pktShortDate(evt.date)}</span>
                  <span className="text-[14px] font-bold font-mono text-white">{pktTime(evt.date)}</span>
                  <span className="text-[8px] text-txt-faint">PKT</span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-[13px] text-white font-medium line-clamp-1">{evt.event_name}</span>
                  </div>
                  <div className="flex items-center gap-2 mt-0.5">
                    <span className={`text-[9px] px-1.5 py-0.5 rounded ${evt.importance >= 3 ? "bg-bearish/10 text-bearish font-bold" : evt.importance === 2 ? "bg-warn/10 text-warn" : "bg-white/[0.04] text-txt-muted"}`}>
                      {evt.importance >= 3 ? "HIGH" : evt.importance === 2 ? "MOD" : "LOW"}
                    </span>
                    <span className={`text-[9px] px-1.5 py-0.5 rounded ${evt.expected_impact_on_gold === "positive" ? "bg-bullish/10 text-bullish" : evt.expected_impact_on_gold === "negative" ? "bg-bearish/10 text-bearish" : "bg-white/[0.04] text-txt-muted"}`}>
                      {evt.expected_impact_on_gold === "positive" ? "+GOLD" : evt.expected_impact_on_gold === "negative" ? "-GOLD" : "~GOLD"}
                    </span>
                  </div>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  {evt.forecast && <div className="text-right"><div className="text-[9px] text-txt-faint">Fcst</div><div className="text-[11px] font-mono text-accent-purpleLight">{evt.forecast}</div></div>}
                  {evt.previous && <div className="text-right"><div className="text-[9px] text-txt-faint">Prev</div><div className="text-[11px] font-mono text-txt-muted">{evt.previous}</div></div>}
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-card text-white">Trump</h3>
            <a href="/trump" className="text-[11px] text-accent-purpleLight hover:underline">View All</a>
          </div>
          <div className="space-y-2">
            {trumpTracker.length === 0 && pricesLoaded && <p className="text-xs text-txt-muted">Loading...</p>}
            {trumpTracker.slice(0, 5).map((a: any, i: number) => (
              <div key={i} className={`p-3 rounded-xl border ${a.impact_level === "high" ? "border-bearish/30 bg-bearish/5" : "border-accent-purple/[0.06]"}`}>
                {a.impact_level === "high" && <span className="text-[9px] font-bold text-bearish uppercase tracking-wider">HIGH IMPACT</span>}
                <p className="text-[13px] text-white font-medium line-clamp-2">{a.title}</p>
                <div className="flex items-center gap-2 mt-1.5">
                  {a.affects_gold && <span className="text-[10px] px-1.5 py-0.5 rounded badge-yellow">G</span>}
                  {a.affects_us100 && <span className="text-[10px] px-1.5 py-0.5 rounded badge-purple">U</span>}
                  <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                  <span className="text-[9px] text-txt-faint">{a.source}</span>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-5">
        <Card>
          <h3 className="text-card text-white mb-3">Geopolitical Risk</h3>
          <div className="space-y-2">
            {geoRisk.length === 0 && pricesLoaded && <p className="text-xs text-txt-muted">Loading risk data...</p>}
            {geoRisk.slice(0, 5).map((a: any, i: number) => (
              <div key={i} className="p-3 rounded-xl border border-bearish/20 bg-bearish/5 border-l-2 border-l-bearish">
                {a.impact_level === "high" && <span className="text-[9px] font-bold text-bearish uppercase">HIGH IMPACT</span>}
                <p className="text-[13px] text-white font-medium line-clamp-2">{a.title}</p>
                <div className="flex items-center gap-2 mt-1.5">
                  {a.affects_gold && <span className="text-[10px] px-1.5 py-0.5 rounded badge-yellow">G</span>}
                  {a.affects_us100 && <span className="text-[10px] px-1.5 py-0.5 rounded badge-purple">U</span>}
                  <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(a.published_at)} {pktTime(a.published_at)} PKT</span>
                  <span className="text-[9px] text-txt-faint">{a.source}</span>
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-card text-white">AI Headlines</h3>
            <a href="/news" className="text-[11px] text-accent-purpleLight hover:underline">View All</a>
          </div>
          <div className="space-y-2">
            {headlines.length === 0 && pricesLoaded && <p className="text-xs text-txt-muted">Loading headlines...</p>}
            {headlines.filter((h: any) => h.impact_level === "high").slice(0, 3).map((h: any, i: number) => (
              <div key={i} className="p-3 rounded-xl border border-bearish/30 bg-bearish/5 border-l-2 border-l-bearish">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[9px] font-bold text-bearish uppercase">HIGH IMPACT</span>
                  <span className="text-[9px] text-txt-faint font-mono">{pktShortDate(h.published_at)} {pktTime(h.published_at)} PKT</span>
                </div>
                <p className="text-[13px] text-white font-medium line-clamp-2">{h.title}</p>
                <div className="flex items-center gap-2 mt-1">
                  {h.affects_gold && <span className={`text-[10px] px-1.5 py-0.5 rounded ${h.gold_impact === "positive" ? "badge-green" : h.gold_impact === "negative" ? "badge-red" : "badge-neutral"}`}>G {h.gold_impact?.toUpperCase()}</span>}
                  {h.affects_us100 && <span className={`text-[10px] px-1.5 py-0.5 rounded ${h.us100_impact === "positive" ? "badge-green" : h.us100_impact === "negative" ? "badge-red" : "badge-neutral"}`}>U {h.us100_impact?.toUpperCase()}</span>}
                  <span className="text-[9px] text-txt-faint">{h.source}</span>
                </div>
              </div>
            ))}
            {headlines.filter((h: any) => h.impact_level === "moderate").slice(0, 2).map((h: any, i: number) => (
              <div key={i} className="p-3 rounded-xl border border-accent-purple/[0.06]">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[9px] font-bold text-warn uppercase">MODERATE</span>
                  <span className="text-[9px] text-txt-faint font-mono">{pktTime(h.published_at)} PKT</span>
                </div>
                <p className="text-[13px] text-white font-medium line-clamp-1">{h.title}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </MainLayout>
  );
}
