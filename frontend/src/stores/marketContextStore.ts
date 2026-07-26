import { create } from "zustand";
import { aiAPI } from "@/lib/api";

interface MarketContextState {
  context: any | null;
  lastUpdated: string | null;
  isLoading: boolean;
  error: string | null;
  fetchContext: () => Promise<void>;
  startPolling: (intervalMs: number) => void;
  stopPolling: () => void;
}

let pollInterval: ReturnType<typeof setInterval> | null = null;

export const useMarketContextStore = create<MarketContextState>((set, get) => ({
  context: null,
  lastUpdated: null,
  isLoading: false,
  error: null,

  fetchContext: async () => {
    try {
      set({ isLoading: true });
      const res = await aiAPI.getMarketContext();
      set({ context: res.data, lastUpdated: new Date().toISOString(), error: null, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch market context", isLoading: false });
    }
  },

  startPolling: (intervalMs: number) => {
    if (pollInterval) clearInterval(pollInterval);
    get().fetchContext();
    pollInterval = setInterval(() => get().fetchContext(), intervalMs);
  },

  stopPolling: () => {
    if (pollInterval) {
      clearInterval(pollInterval);
      pollInterval = null;
    }
  },
}));
