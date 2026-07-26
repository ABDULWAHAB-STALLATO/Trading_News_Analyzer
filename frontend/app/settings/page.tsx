"use client";
import React, { useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { useThemeStore } from "@/stores/themeStore";
import { Settings, Moon, Sun, Globe } from "lucide-react";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

export default function SettingsPage() {
  const { theme, toggleTheme } = useThemeStore();
  const [saved, setSaved] = useState(false);
  const [utcOffset, setUtcOffset] = useState(0);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <MainLayout>
      <div className="flex items-center gap-3 mb-6">
        <Settings className="w-5 h-5 text-accent-purpleLight" />
        <h1 className="text-display text-white">Settings</h1>
      </div>

      <div className="max-w-2xl space-y-5">
        <Card>
          <h3 className="text-card text-white mb-4">Appearance</h3>
          <div className="flex items-center justify-between py-2">
            <div className="flex items-center gap-3">
              {theme === "dark" ? <Moon className="w-4 h-4 text-accent-purpleLight" /> : <Sun className="w-4 h-4 text-accent-purpleLight" />}
              <div>
                <p className="text-[14px] text-white font-medium">Theme</p>
                <p className="text-[12px] text-txt-muted">{theme === "dark" ? "Dark mode" : "Light mode"}</p>
              </div>
            </div>
            <button
              onClick={toggleTheme}
              className={`relative w-11 h-6 rounded-full transition-all duration-200 ${theme === "dark" ? "bg-accent-purple shadow-glow-purple" : "bg-white/20"}`}
            >
              <div className={`absolute top-1 w-4 h-4 rounded-full bg-white shadow-md transition-all duration-200 ${theme === "dark" ? "left-6" : "left-1"}`} />
            </button>
          </div>
        </Card>

        <Card>
          <h3 className="text-card text-white mb-4">Timezone</h3>
          <div className="flex items-center gap-3">
            <Globe className="w-4 h-4 text-txt-muted" />
            <select
              value={utcOffset}
              onChange={(e) => setUtcOffset(Number(e.target.value))}
              className="bg-surface-100 text-[13px] text-white border border-accent-purple/[0.1] rounded-[10px] px-3 py-1.5 outline-none focus:border-accent-purple/50 flex-1"
            >
              {Array.from({ length: 25 }, (_, i) => i - 12).map((offset) => (
                <option key={offset} value={offset}>
                  UTC{offset >= 0 ? "+" : ""}{offset}
                </option>
              ))}
            </select>
            <span className="text-[12px] text-txt-muted">Current: UTC{utcOffset >= 0 ? "+" : ""}{utcOffset}</span>
          </div>
        </Card>

        <Card>
          <h3 className="text-card text-white mb-4">Alert Preferences</h3>
          <div className="space-y-3">
            {[
              { label: "Gold price alerts", desc: "Notify on significant gold moves" },
              { label: "US100 price alerts", desc: "Notify on significant US100 moves" },
              { label: "High impact news", desc: "Breaking news alerts" },
              { label: "Calendar events", desc: "Upcoming economic events" },
              { label: "Trump policy updates", desc: "Trump tariffs/trade news" },
              { label: "Geopolitical risk", desc: "War/conflict alerts" },
            ].map((item) => (
              <label key={item.label} className="flex items-center justify-between py-2 cursor-pointer">
                <div>
                  <p className="text-[14px] text-white font-medium">{item.label}</p>
                  <p className="text-[12px] text-txt-muted">{item.desc}</p>
                </div>
                <input type="checkbox" defaultChecked className="w-4 h-4 rounded accent-accent-purple" />
              </label>
            ))}
          </div>
        </Card>

        <button onClick={handleSave} className="btn-primary">
          {saved ? "Saved!" : "Save Settings"}
        </button>
      </div>
    </MainLayout>
  );
}
