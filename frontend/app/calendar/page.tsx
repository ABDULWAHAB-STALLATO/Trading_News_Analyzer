"use client";
import React, { useEffect, useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { pktShortDate, pktTime } from "@/lib/utils";
import { Calendar } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function CalendarPage() {
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const res = await aiAPI.getCalendar();
        setEvents(res.data);
      } catch { toast.error("Failed to load calendar"); }
      setLoading(false);
    };
    fetch();
  }, []);

  const today = new Date().toISOString().split("T")[0];

  const grouped = events.reduce((acc: any, evt: any) => {
    const dateStr = pktShortDate(evt.date);
    if (!acc[dateStr]) acc[dateStr] = [];
    acc[dateStr].push(evt);
    return acc;
  }, {});

  const impactBadge = (imp: number) => {
    if (imp >= 3) return <span className="text-[10px] px-2 py-0.5 rounded-full bg-bearish/15 text-bearish font-bold">HIGH IMPACT</span>;
    if (imp === 2) return <span className="text-[10px] px-2 py-0.5 rounded-full bg-warn/15 text-warn font-semibold">MOD</span>;
    return <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/[0.06] text-txt-muted">LOW</span>;
  };

  const goldImpactBadge = (impact: string) => {
    if (impact === "positive") return <span className="text-[10px] px-2 py-0.5 rounded-full bg-bullish/12 text-bullish font-semibold">+ GOLD</span>;
    if (impact === "negative") return <span className="text-[10px] px-2 py-0.5 rounded-full bg-bearish/12 text-bearish font-semibold">- GOLD</span>;
    return <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/[0.05] text-txt-muted">~ GOLD</span>;
  };

  return (
    <MainLayout>
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-display text-white">Economic <span className="text-gradient-purple">Calendar</span></h1>
          <p className="text-[13px] text-txt-muted mt-1">USD events from ForexFactory · All times in PKT (UTC+5)</p>
        </div>
      </div>

      <div className="mb-4 p-3 rounded-xl bg-accent-purple/[0.04] border border-accent-purple/[0.08]">
        <span className="text-[13px] text-white font-medium">Today: </span>
        <span className="text-[13px] text-accent-purpleLight font-mono">{pktShortDate(new Date())}</span>
        <span className="text-[13px] text-txt-muted ml-2">(PKT)</span>
      </div>

      {loading ? (
        <div className="text-center py-12 text-txt-muted">Loading calendar...</div>
      ) : Object.keys(grouped).length === 0 ? (
        <div className="text-center py-12 text-txt-muted">No upcoming USD events</div>
      ) : (
        <div className="space-y-6">
          {Object.entries(grouped).map(([dateLabel, evts]: [string, any]) => {
            const isToday = dateLabel.includes(new Date().toLocaleDateString("en-US", { month: "short", day: "numeric" }));
            return (
              <div key={dateLabel}>
                <div className="flex items-center gap-2 mb-3">
                  <Calendar className="w-4 h-4 text-accent-purpleLight" />
                  <h3 className={`text-[14px] font-semibold ${isToday ? "text-bullish" : "text-accent-purpleLight"}`}>{dateLabel}</h3>
                  {isToday && <span className="text-[10px] px-2 py-0.5 rounded-full bg-bullish/10 text-bullish font-bold">TODAY</span>}
                </div>
                <div className="space-y-2">
                  {evts.map((evt: any, i: number) => (
                    <Card key={i} className={evt.importance >= 3 ? "border-l-2 border-l-bearish" : evt.importance === 2 ? "border-l-2 border-l-warn" : ""}>
                      <div className="flex items-center gap-3">
                        <div className="flex flex-col items-center w-16 flex-shrink-0">
                          <span className="text-[18px] font-bold font-mono text-white">{pktTime(evt.date)}</span>
                          <span className="text-[9px] text-txt-faint uppercase mt-0.5">PKT</span>
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="text-[10px] font-bold text-white bg-white/[0.06] px-1.5 py-0.5 rounded">{evt.country}</span>
                            <span className="text-[14px] text-white font-medium line-clamp-1">{evt.event_name}</span>
                          </div>
                          <div className="flex items-center gap-2 mt-1.5 flex-wrap">
                            {impactBadge(evt.importance)}
                            {goldImpactBadge(evt.expected_impact_on_gold)}
                            {evt.forecast && <span className="text-[10px] text-txt-faint">Fcst: <span className="text-accent-purpleLight font-mono">{evt.forecast}</span></span>}
                            {evt.previous && <span className="text-[10px] text-txt-faint">Prev: <span className="text-txt-muted font-mono">{evt.previous}</span></span>}
                            {evt.actual && <span className="text-[10px] text-bullish font-semibold">Actual: <span className="font-mono">{evt.actual}</span></span>}
                          </div>
                        </div>
                      </div>
                    </Card>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </MainLayout>
  );
}
