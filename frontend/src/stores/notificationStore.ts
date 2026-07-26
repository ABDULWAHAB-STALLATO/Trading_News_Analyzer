import { create } from "zustand";

interface Alert {
  alert_type: string;
  title: string;
  message: string;
  severity: string;
  symbol?: string;
  symbols?: string[];
  created_at: string;
}

interface NotificationState {
  alerts: Alert[];
  unreadCount: number;
  addAlert: (alert: Alert) => void;
  setAlerts: (alerts: Alert[]) => void;
  markAllRead: () => void;
}

export const useNotificationStore = create<NotificationState>((set) => ({
  alerts: [],
  unreadCount: 0,
  addAlert: (alert) =>
    set((state) => ({
      alerts: [alert, ...state.alerts].slice(0, 50),
      unreadCount: state.unreadCount + 1,
    })),
  setAlerts: (alerts) => set({ alerts, unreadCount: alerts.length }),
  markAllRead: () => set({ unreadCount: 0 }),
}));
