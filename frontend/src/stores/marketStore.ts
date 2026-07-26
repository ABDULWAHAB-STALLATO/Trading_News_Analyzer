import { create } from "zustand";

interface MarketItem {
  symbol: string;
  name: string;
  category?: string;
  current_price: number;
  open_price?: number;
  high_price?: number;
  low_price?: number;
  previous_close?: number;
  daily_change: number;
  daily_change_percent: number;
  weekly_change?: number;
  monthly_change?: number;
  volume?: number;
  atr_14?: number;
  volatility?: number;
  market_state?: string;
}

interface MarketState {
  goldData: MarketItem | null;
  us100Data: MarketItem | null;
  lastUpdated: string | null;
  isLoading: boolean;
  setGoldData: (data: MarketItem) => void;
  setUS100Data: (data: MarketItem) => void;
  updateFromWS: (data: any) => void;
}

export const useMarketStore = create<MarketState>((set) => ({
  goldData: null,
  us100Data: null,
  lastUpdated: null,
  isLoading: true,
  setGoldData: (data) => set({ goldData: data, lastUpdated: new Date().toISOString() }),
  setUS100Data: (data) => set({ us100Data: data, lastUpdated: new Date().toISOString() }),
  updateFromWS: (data) => {
    if (data.gold) set({ goldData: data.gold, lastUpdated: new Date().toISOString() });
    if (data.us100) set({ us100Data: data.us100, lastUpdated: new Date().toISOString() });
  },
}));
