"use client";
import { useEffect, useRef } from "react";
import { WS_BASE } from "@/lib/api";
import { useMarketStore } from "@/stores/marketStore";
import { useNotificationStore } from "@/stores/notificationStore";

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const mounted = useRef(true);
  const { updateFromWS } = useMarketStore();
  const { addAlert } = useNotificationStore();

  useEffect(() => {
    mounted.current = true;
    if (typeof window === "undefined") return;

    const connect = () => {
      if (!mounted.current) return;
      try {
        const ws = new WebSocket(`${WS_BASE}/ws`);
        wsRef.current = ws;

        ws.onopen = () => console.log("WS connected");
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === "market_update") updateFromWS(data.data);
            else if (data.type === "breaking_news") {
              data.data?.forEach((a: any) => addAlert({
                alert_type: "breaking_news", title: a.title,
                message: a.summary || "", severity: a.importance >= 3 ? "critical" : "warning",
                created_at: a.fetched_at || new Date().toISOString(),
              }));
            }
          } catch {}
        };
        ws.onclose = () => { if (mounted.current) setTimeout(connect, 10000); };
        ws.onerror = () => ws.close();
      } catch {}
    };
    connect();
    return () => { mounted.current = false; wsRef.current?.close(); };
  }, []);
}
