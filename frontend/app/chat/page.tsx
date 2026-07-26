"use client";
import React, { useState } from "react";
import MainLayout from "@/components/layout/MainLayout";
import { aiAPI } from "@/lib/api";
import { Send } from "lucide-react";
import toast from "react-hot-toast";

function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`card-static ${className}`}>{children}</div>;
}

const SUGGESTED = [
  "What's driving gold today?",
  "How are US100 tariffs affecting tech?",
  "Explain the Fed's impact on both assets",
  "What geopolitical risks exist?",
  "How does Trump policy affect gold?",
  "Compare gold and US100 outlook",
];

export default function ChatPage() {
  const [messages, setMessages] = useState<{ role: string; content: string }[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const send = async (msg?: string) => {
    const message = msg || input.trim();
    if (!message) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: message }]);
    setLoading(true);
    try {
      const res = await aiAPI.chat(message);
      setMessages((prev) => [...prev, { role: "assistant", content: res.data.response }]);
    } catch {
      toast.error("Failed to get AI response");
    }
    setLoading(false);
  };

  return (
    <MainLayout>
      <h1 className="text-display text-white mb-6">AI <span className="text-gradient-purple">Assistant</span></h1>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
        <div className="lg:col-span-3">
          <Card className="min-h-[500px] flex flex-col">
            <div className="flex-1 overflow-y-auto space-y-4 mb-4 max-h-[400px]">
              {messages.length === 0 && (
                <div className="text-center py-12">
                  <p className="text-txt-muted text-[14px]">Ask me about Gold, US100, Fed policy, geopolitics, and more</p>
                </div>
              )}
              {messages.map((m, i) => (
                <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                  <div className={`max-w-[80%] p-3 rounded-xl text-[13px] leading-relaxed ${
                    m.role === "user"
                      ? "bg-accent-purple text-white"
                      : "bg-white/[0.04] text-txt-secondary border border-accent-purple/[0.06]"
                  }`}>
                    {m.content}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-white/[0.04] p-3 rounded-xl border border-accent-purple/[0.06]">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-accent-purple rounded-full animate-bounce" />
                      <div className="w-2 h-2 bg-accent-purple rounded-full animate-bounce" style={{ animationDelay: "0.1s" }} />
                      <div className="w-2 h-2 bg-accent-purple rounded-full animate-bounce" style={{ animationDelay: "0.2s" }} />
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="flex items-center gap-2">
              <input type="text" value={input} onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && send()}
                placeholder="Ask about gold, US100, Fed, geopolitics..."
                className="input-base flex-1" />
              <button onClick={() => send()} disabled={loading}
                className="btn-primary px-4 py-2.5">
                <Send className="w-4 h-4" />
              </button>
            </div>
          </Card>
        </div>

        <div>
          <Card>
            <h3 className="text-card text-white mb-3">Suggested Questions</h3>
            <div className="space-y-2">
              {SUGGESTED.map((q, i) => (
                <button key={i} onClick={() => send(q)}
                  className="w-full text-left p-2.5 rounded-xl bg-white/[0.03] border border-accent-purple/[0.06] hover:bg-accent-purple/[0.06] transition-colors text-[12px] text-txt-secondary">
                  {q}
                </button>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </MainLayout>
  );
}
