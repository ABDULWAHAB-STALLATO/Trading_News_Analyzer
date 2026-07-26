"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI, marketAPI } from "@/lib/api";
import { formatPercent, getChangeColor, pktShortDate, pktTime } from "@/lib/utils";
import { Target, TrendingUp, TrendingDown, Minus, ExternalLink, Shield, Clock } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

function BiasPanel({ title, icon, data, color }: { title: string; icon: any; data: any; color: string }) {
  if (!data) return null;
  const dir = data.direction || "neutral";
  return (
    <Card>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {icon}
          <h3 className="text-card text-white">{title}</h3>
        </div>
        <div className={`flex items-center gap-1 px-3 py-1 rounded-btn text-sm font-semibold ${dir === "bullish" ? "bg-bullish/10 text-bullish" : dir === "bearish" ? "bg-bearish/10 text-bearish" : "bg-white/[0.05] text-txt-muted"}`}>
          {dir === "bullish" ? <TrendingUp className="w-4 h-4" /> : dir === "bearish" ? <TrendingDown className="w-4 h-4" /> : <Minus className="w-4 h-4" />}
          {dir.toUpperCase()}
        </div>
      </div>
      <div className="grid grid-cols-3 gap-3 mb-3">
        <div className="text-center p-2 rounded-lg bg-bullish/5">
          <div className="text-[20px] font-bold font-mono text-bullish">{data.bullish_factors || 0}</div>
          <div className="text-[10px] text-txt-muted uppercase">Bullish</div>
        </div>
        <div className="text-center p-2 rounded-lg bg-bearish/5">
          <div className="text-[20px] font-bold font-mono text-bearish">{data.bearish_factors || 0}</div>
          <div className="text-[10px] text-txt-muted uppercase">Bearish</div>
        </div>
        <div className="text-center p-2 rounded-lg bg-accent-purple/5">
          <div className="text-[20px] font-bold font-mono text-accent-purpleLight">{data.confidence?.toFixed(0) || "0"}%</div>
          <div className="text-[10px] text-txt-muted uppercase">Confidence</div>
        </div>
      </div>
      {data.narrative && (
        <div className="p-3 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08] mb-3">
          <p className="text-[13px] text-txt-secondary leading-relaxed">{data.narrative}</p>
        </div>
      )}
      {data.supporting?.length > 0 && (
        <div className="mb-2">
          <span className="text-[10px] font-bold text-bullish uppercase tracking-wider">Supporting Factors</span>
          {data.supporting.map((s: string, i: number) => (
            <div key={i} className="flex items-start gap-2 mt-1">
              <div className="w-1.5 h-1.5 rounded-full bg-bullish mt-1.5 flex-shrink-0" />
              <span className="text-[12px] text-txt-secondary line-clamp-1">{s}</span>
            </div>
          ))}
        </div>
      )}
      {data.opposing?.length > 0 && (
        <div className="mb-2">
          <span className="text-[10px] font-bold text-bearish uppercase tracking-wider">Opposing Factors</span>
          {data.opposing.map((s: string, i: number) => (
            <div key={i} className="flex items-start gap-2 mt-1">
              <div className="w-1.5 h-1.5 rounded-full bg-bearish mt-1.5 flex-shrink-0" />
              <span className="text-[12px] text-txt-secondary line-clamp-1">{s}</span>
            </div>
          ))}
        </div>
      )}
      {data.risk_factors?.length > 0 && (
        <div>
          <span className="text-[10px] font-bold text-warn uppercase tracking-wider">Risk Factors</span>
          {data.risk_factors.map((s: string, i: number) => (
            <div key={i} className="flex items-start gap-2 mt-1">
              <div className="w-1.5 h-1.5 rounded-full bg-warn mt-1.5 flex-shrink-0" />
              <span className="text-[12px] text-txt-secondary line-clamp-1">{s}</span>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}

export default function GoldPage() {
  const [context, setContext] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [chartInterval, setChartInterval] = useState("1d");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      const r = await Promise.allSettled([
        aiAPI.getMarketContext(),
        marketAPI.getHistory("XAUUSD", chartInterval),
      ]);
      if (r[0].status === "fulfilled") setContext(r[0].value.data);
      if (r[1].status === "fulfilled") setHistory(r[1].value.data);
      setLoading(false);
    };
    fetch();
    const iv = setInterval(fetch, 30000);
    return () => clearInterval(iv);
  }, [chartInterval]);

  const gold = context?.gold_outlook;
  const price = gold?.price || 0;
  const change = gold?.daily_change || 0;

  return (
    <MainLayout>
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-display text-white">Gold <span className="text-gradient-gold">XAU/USD</span> <span className="text-[20px] text-txt-muted font-normal">Trading Bias</span></h1>
          {gold && (
            <div className="flex items-center gap-3 mt-1">
              <span className="text-[32px] font-bold font-mono text-white">${price.toFixed(2)}</span>
              <span className={`text-lg font-mono font-semibold ${getChangeColor(change)}`}>
                {change >= 0 ? "+" : ""}{change.toFixed(2)} ({formatPercent(change / price * 100)})
              </span>
            </div>
          )}
        </div>
        {context?.confidence?.gold && (
          <div className="text-right">
            <div className="text-[11px] text-txt-muted">Confidence</div>
            <div className="text-[20px] font-bold font-mono text-accent-purpleLight">{context.confidence.gold.toFixed(0)}%</div>
          </div>
        )}
      </div>

      {context?.gold_outlook && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-5">
          <BiasPanel title="Gold Bias" icon={<Target className="w-5 h-5 text-gold-500" />} data={context.gold_outlook} color="gold" />
          <div className="lg:col-span-2">
            <Card>
              <h3 className="text-card text-white mb-3">Key Drivers</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {gold?.top_drivers?.map((theme: any, i: number) => (
                  <div key={i} className="p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                    <span className="text-[11px] font-semibold text-accent-purpleLight uppercase">{theme.theme?.replace("_", " ")}</span>
                    <div className="text-[12px] text-txt-secondary mt-1">{theme.articles?.length || 0} articles</div>
                    <div className="flex items-center gap-2 mt-2 text-[10px]">
                      <span className="text-bullish">{theme.gold_impacts?.positive || 0} bull</span>
                      <span className="text-bearish">{theme.gold_impacts?.negative || 0} bear</span>
                      {theme.source_tier1_count > 0 && <span className="text-accent-purpleLight">{theme.source_tier1_count} T1</span>}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-5">
        <Card className="lg:col-span-2">
          <div className="flex items-center gap-2 mb-3">
            {["1h", "1d", "1w"].map((inv) => (
              <button key={inv} onClick={() => setChartInterval(inv)}
                className={`px-3 py-1.5 rounded-badge text-[12px] font-medium transition-colors ${chartInterval === inv ? "bg-accent-purple text-white" : "bg-white/[0.04] text-txt-muted hover:text-white"}`}>{inv.toUpperCase()}</button>
            ))}
          </div>
          <div className="h-[300px] overflow-auto">
            {history.length > 0 ? (
              <table className="w-full text-[11px] font-mono">
                <thead><tr className="text-txt-faint border-b border-accent-purple/[0.06]">
                  <th className="text-left py-2">Date</th><th className="text-right py-2">Open</th><th className="text-right py-2">High</th>
                  <th className="text-right py-2">Low</th><th className="text-right py-2">Close</th><th className="text-right py-2">Chg</th>
                </tr></thead>
                <tbody>
                  {history.slice(-20).map((c: any, i: number) => (
                    <tr key={i} className="border-b border-accent-purple/[0.03]">
                      <td className="py-1.5 text-txt-muted">{c.time}</td>
                      <td className="py-1.5 text-right text-txt-secondary">{c.open?.toFixed(2)}</td>
                      <td className="py-1.5 text-right text-bullish">{c.high?.toFixed(2)}</td>
                      <td className="py-1.5 text-right text-bearish">{c.low?.toFixed(2)}</td>
                      <td className="py-1.5 text-right text-white">{c.close?.toFixed(2)}</td>
                      <td className={`py-1.5 text-right ${getChangeColor(c.change || 0)}`}>{c.change >= 0 ? "+" : ""}{c.change?.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : <div className="text-center pt-20 text-txt-muted">Loading...</div>}
          </div>
        </Card>
        <Card>
          <h3 className="text-card text-white mb-3">Market Context</h3>
          {context && (
            <div className="space-y-3">
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">Risk Regime</span>
                <div className={`text-[14px] font-bold ${context.risk_regime === "risk-on" ? "text-bullish" : context.risk_regime === "risk-off" ? "text-bearish" : "text-warn"}`}>{context.risk_regime?.toUpperCase()}</div>
              </div>
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">Fed Outlook</span>
                <div className="text-[12px] text-txt-secondary">{context.fed_outlook}</div>
              </div>
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">Treasury Yield</span>
                <div className="text-[12px] text-txt-secondary">{context.treasuries_narrative}</div>
              </div>
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">DXY</span>
                <div className="text-[12px] text-txt-secondary">{context.dxy_narrative}</div>
              </div>
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">Geopolitical</span>
                <div className="text-[12px] text-txt-secondary">{context.geopolitical_narrative}</div>
              </div>
              <div className="p-2 rounded-lg bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
                <span className="text-[10px] text-txt-muted uppercase">Trump</span>
                <div className="text-[12px] text-txt-secondary">{context.trump_narrative}</div>
              </div>
            </div>
          )}
        </Card>
      </div>
    </MainLayout>
  );
}
