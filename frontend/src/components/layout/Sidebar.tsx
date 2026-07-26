"use client";
import React, { useContext } from "react";
import { useRouter, usePathname } from "next/navigation";
import { LayoutContext } from "./MainLayout";
import {
  LayoutDashboard, Target, Activity, Calendar, Newspaper, Globe,
  TrendingUp, Bell, Settings, ChevronLeft, ChevronRight, LineChart,
  FileText, Shield, Zap, BarChart3
} from "lucide-react";

interface NavItem {
  href: string;
  label: string;
  icon: React.ElementType;
}

interface NavGroup {
  label: string;
  items: NavItem[];
}

const groups: NavGroup[] = [
  { label: "OVERVIEW", items: [{ href: "/dashboard", label: "Dashboard", icon: LayoutDashboard }] },
  { label: "ANALYSIS", items: [
    { href: "/analysis", label: "Economic Analysis", icon: BarChart3 },
    { href: "/gold", label: "Trading Bias", icon: Target },
    { href: "/drivers", label: "Asset Drivers", icon: Activity },
    { href: "/sentiment", label: "Market Sentiment", icon: Shield },
    { href: "/calendar", label: "Economic Calendar", icon: Calendar },
  ]},
  { label: "NEWS", items: [
    { href: "/intel", label: "News Intelligence", icon: Zap },
    { href: "/news", label: "Headlines", icon: Newspaper },
    { href: "/trump", label: "Trump", icon: Globe },
    { href: "/geopolitical", label: "Geopolitical Risk", icon: Shield },
  ]},
  { label: "MARKETS", items: [
    { href: "/gold", label: "Gold (XAU/USD)", icon: TrendingUp },
    { href: "/us100", label: "US100 (NDX)", icon: LineChart },
    { href: "/usd", label: "USD Strength", icon: Globe },
  ]},
  { label: "WORKSPACE", items: [
    { href: "/alerts", label: "Alerts", icon: Bell },
    { href: "/chat", label: "AI Assistant", icon: FileText },
    { href: "/settings", label: "Settings", icon: Settings },
  ]},
];

export default function Sidebar() {
  const { collapsed, setCollapsed } = useContext(LayoutContext);
  const pathname = usePathname();
  const router = useRouter();

  const navigate = (href: string) => {
    router.push(href);
  };

  return (
    <aside
      style={{ width: collapsed ? 80 : 280, background: "#0C0A14" }}
      className="fixed left-0 top-0 h-full z-50 flex flex-col border-r border-accent-purple/[0.08] transition-all duration-250"
    >
      <div className="flex items-center justify-between px-5 h-16 border-b border-accent-purple/[0.08]">
        {collapsed ? (
          <button onClick={() => navigate("/dashboard")} className="w-8 h-8 rounded-[10px] flex items-center justify-center mx-auto" style={{ background: "linear-gradient(135deg, #7C3AED, #A78BFA)" }}>
            <Zap className="w-4 h-4 text-white" />
          </button>
        ) : (
          <>
            <button onClick={() => navigate("/dashboard")} className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-[10px] flex items-center justify-center" style={{ background: "linear-gradient(135deg, #7C3AED, #A78BFA)" }}>
                <Zap className="w-4 h-4 text-white" />
              </div>
              <span className="text-[15px] font-bold tracking-tight text-white">FUN<span className="text-accent-purpleLight">DA</span></span>
            </button>
            <button onClick={() => setCollapsed(true)} className="p-1.5 rounded-lg hover:bg-accent-purple/10 transition-colors">
              <ChevronLeft className="w-4 h-4 text-txt-muted" />
            </button>
          </>
        )}
      </div>

      {collapsed && (
        <button onClick={() => setCollapsed(false)} className="flex justify-center py-2 hover:bg-accent-purple/[0.05] transition-colors">
          <ChevronRight className="w-4 h-4 text-txt-muted" />
        </button>
      )}

      <nav className="flex-1 overflow-y-auto py-3 px-3 space-y-5">
        {groups.map((group) => (
          <div key={group.label}>
            {!collapsed && (
              <div className="px-3 mb-2 text-[10px] font-semibold text-txt-faint tracking-[0.12em] uppercase">{group.label}</div>
            )}
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const active = pathname === item.href || pathname?.startsWith(item.href + "/");
                const Icon = item.icon;
                return (
                  <button
                    key={item.href}
                    onClick={() => navigate(item.href)}
                    className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 text-left cursor-pointer ${
                      active
                        ? "bg-accent-purple/10 text-accent-purpleLight"
                        : "text-txt-muted hover:text-white hover:bg-accent-purple/[0.04]"
                    }`}
                  >
                    {active && <div className="w-[3px] h-5 bg-accent-purple rounded-r-full flex-shrink-0" />}
                    <Icon className={`w-[18px] h-[18px] flex-shrink-0 ${active ? "text-accent-purpleLight" : ""}`} />
                    {!collapsed && (
                      <span className="text-[13px] font-medium whitespace-nowrap overflow-hidden">{item.label}</span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </nav>
    </aside>
  );
}
