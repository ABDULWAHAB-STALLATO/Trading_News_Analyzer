"use client";
import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { authAPI } from "@/lib/api";
import { useAuthStore } from "@/stores/authStore";
import { Zap, Loader2 } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuthStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await authAPI.login({ username: email, password });
      const { access_token, refresh_token, user } = res.data;
      login(user, access_token, refresh_token);
      router.push("/dashboard");
    } catch (e: any) {
      setError(e?.response?.data?.detail || "Login failed");
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4" style={{ background: "#0C0A14" }}>
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-12 h-12 rounded-2xl flex items-center justify-center mx-auto mb-4" style={{ background: "linear-gradient(135deg, #7C3AED, #A78BFA)" }}>
            <Zap className="w-6 h-6 text-white" />
          </div>
          <h1 className="text-[28px] font-bold text-white">Welcome back</h1>
          <p className="text-[14px] text-txt-muted mt-1">Sign in to FUNDA</p>
        </div>

        <div className="card-static">
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && <div className="p-3 rounded-xl bg-bearish/[0.08] border border-bearish/20 text-[13px] text-bearish">{error}</div>}
            <div>
              <label className="text-[12px] font-medium text-txt-muted mb-1.5 block">Email</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required className="input-base" placeholder="you@example.com" />
            </div>
            <div>
              <label className="text-[12px] font-medium text-txt-muted mb-1.5 block">Password</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required className="input-base" placeholder="••••••••" />
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
              {loading ? "Signing in..." : "Sign In"}
            </button>
          </form>
          <p className="text-center text-[13px] text-txt-muted mt-4">
            Don&apos;t have an account? <a href="/auth/signup" className="text-accent-purpleLight hover:text-accent-purple transition-colors">Sign up</a>
          </p>
        </div>
      </div>
    </div>
  );
}
