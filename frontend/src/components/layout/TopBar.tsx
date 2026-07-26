"use client";
import React, { useState } from "react";
import { Search, Bell, Moon, Sun } from "lucide-react";
import { useMarketStore } from "@/stores/marketStore";
import { useNotificationStore } from "@/stores/notificationStore";
import { useThemeStore } from "@/stores/themeStore";
import { formatPercent, getChangeColor } from "@/lib/utils";

export default function TopBar() {
  const [showNotif, setShowNotif] = useState(false);
  const { goldData, us100Data } = useMarketStore();
  const { alerts, unreadCount, markAllRead } = useNotificationStore();
  const { theme, toggleTheme } = useThemeStore();

  return (
    <header className="sticky top-0 z-40 h-14 flex items-center justify-between px-6 border-b border-accent-purple/[0.06]" style={{ background: "rgba(12,10,20,0.85)", backdropFilter: "blur(20px)" }}>
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 bg-accent-purple/[0.04] rounded-[10px] px-3 py-1.5 border border-accent-purple/[0.06] focus-within:border-accent-purple/40 transition-colors w-64">
          <Search className="w-4 h-4 text-txt-muted" />
          <input type="text" placeholder="Search markets, news..." className="bg-transparent text-[13px] w-full outline-none text-white placeholder-txt-faint" />
        </div>
      </div>

      <div className="flex items-center gap-2">
        {goldData && (
          <div className="hidden lg:flex items-center gap-2.5 bg-accent-purple/[0.03] rounded-[10px] px-3.5 py-1.5 border border-accent-purple/[0.06]">
            <span className="text-[11px] font-bold text-gold-500 tracking-wide">XAU</span>
            <span className="text-[13px] font-mono font-semibold text-white">${goldData.current_price?.toFixed(2)}</span>
            <span className={`text-[11px] font-mono font-semibold ${getChangeColor(goldData.daily_change_percent || 0)}`}>
              {formatPercent(goldData.daily_change_percent || 0)}
            </span>
          </div>
        )}

        {us100Data && (
          <div className="hidden lg:flex items-center gap-2.5 bg-accent-purple/[0.03] rounded-[10px] px-3.5 py-1.5 border border-accent-purple/[0.06]">
            <span className="text-[11px] font-bold text-accent-purpleLight tracking-wide">US100</span>
            <span className="text-[13px] font-mono font-semibold text-white">{us100Data.current_price?.toFixed(0)}</span>
            <span className={`text-[11px] font-mono font-semibold ${getChangeColor(us100Data.daily_change_percent || 0)}`}>
              {formatPercent(us100Data.daily_change_percent || 0)}
            </span>
          </div>
        )}

        <button onClick={toggleTheme} className="relative w-9 h-9 rounded-lg flex items-center justify-center hover:bg-accent-purple/10 transition-colors">
          {theme === "dark" ? <Sun className="w-4 h-4 text-txt-muted" /> : <Moon className="w-4 h-4 text-txt-muted" />}
        </button>

        <div className="relative">
          <button onClick={() => setShowNotif(!showNotif)} className="relative p-2 rounded-lg hover:bg-accent-purple/10 transition-colors">
            <Bell className="w-4 h-4 text-txt-muted" />
            {unreadCount > 0 && (
              <span className="absolute top-1 right-1 w-4 h-4 bg-bearish rounded-full text-[9px] flex items-center justify-center font-bold text-white">{unreadCount > 9 ? "9+" : unreadCount}</span>
            )}
          </button>
          {showNotif && (
            <div className="absolute right-0 top-11 w-80 max-h-[400px] overflow-y-auto rounded-card border border-accent-purple/[0.1] shadow-glass-lg" style={{ background: "#1E1836" }}>
              <div className="flex items-center justify-between p-3.5 border-b border-accent-purple/[0.06]">
                <span className="text-[13px] font-semibold text-white">Notifications</span>
                <button onClick={markAllRead} className="text-[11px] text-accent-purpleLight hover:text-accent-purple transition-colors">Mark all read</button>
              </div>
              {alerts.length === 0 ? (
                <div className="p-8 text-center text-txt-muted text-[13px]">No new alerts</div>
              ) : (
                alerts.slice(0, 8).map((a: any, i: number) => (
                  <div key={i} className="px-3.5 py-3 border-b border-accent-purple/[0.04] hover:bg-accent-purple/[0.02] transition-colors">
                    <p className="text-[13px] text-white font-medium line-clamp-1">{a.title}</p>
                    <p className="text-[11px] text-txt-muted mt-0.5 line-clamp-1">{a.message}</p>
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
