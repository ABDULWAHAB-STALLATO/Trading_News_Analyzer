const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";
const WS_BASE = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

import axios from "axios";

const api = axios.create({
  baseURL: `${API_BASE}/api/v1`,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      if (typeof window !== "undefined") {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        window.location.href = "/auth/login";
      }
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    api.post("/auth/register", data),
  login: (data: { username: string; password: string }) => {
    const form = new URLSearchParams();
    form.append("username", data.username);
    form.append("password", data.password);
    return api.post("/auth/login", form, { headers: { "Content-Type": "application/x-www-form-urlencoded" } });
  },
};

export const marketAPI = {
  getGold: () => api.get("/market/gold"),
  getUS100: () => api.get("/market/us100"),
  getUSDStrength: () => api.get("/market/usd-strength"),
  getHistory: (symbol: string, interval: string = "1d") =>
    api.get(`/market/history/${symbol}?interval=${interval}`),
};

export const newsAPI = {
  getNews: (params: { page?: number; page_size?: number; category?: string; source?: string; search?: string; gold_impact?: string; affects_gold?: boolean; affects_us100?: boolean }) =>
    api.get("/news/", { params }),
};

export const aiAPI = {
  getGoldAnalysis: () => api.get("/ai/gold-analysis"),
  getUS100Analysis: () => api.get("/ai/us100-analysis"),
  getAssetDrivers: () => api.get("/ai/asset-drivers"),
  getSentiment: () => api.get("/ai/sentiment"),
  getNewsImpact: () => api.get("/ai/news-impact"),
  getCalendar: () => api.get("/ai/calendar"),
  getTrumpTracker: () => api.get("/ai/trump-tracker"),
  getGeopoliticalRisk: () => api.get("/ai/geopolitical-risk"),
  getEconomicAnalysis: () => api.get("/ai/economic-analysis"),
  getNewsIntelligence: () => api.get("/ai/news-intelligence"),
  getDashboardData: () => api.get("/ai/dashboard-data"),
  getMarketContext: () => api.get("/ai/market-context"),
  getAlerts: () => api.get("/ai/alerts/latest"),
  chat: (message: string) => api.post("/ai/chat", { message }),
};

export default api;
export { API_BASE, WS_BASE };
