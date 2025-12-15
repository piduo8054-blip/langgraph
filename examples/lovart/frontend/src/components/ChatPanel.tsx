import { useState } from "react";
import { Loader2, Send, Sparkles } from "lucide-react";
import type { LovartMessage } from "../types";

interface Props {
  chatLog: LovartMessage[];
  onSubmit: (value: string) => Promise<void> | void;
  isLoading?: boolean;
  error?: string | null;
}

export function ChatPanel({ chatLog, onSubmit, isLoading, error }: Props) {
  const [draft, setDraft] = useState("");

  const handleSend = async () => {
    if (!draft.trim()) return;
    await onSubmit(draft.trim());
    setDraft("");
  };

  return (
    <div className="glass-panel fixed left-6 bottom-6 w-96 bg-panel-light dark:bg-panel-dark text-slate-900 dark:text-white">
      <div className="flex items-center justify-between px-4 py-3">
        <div className="flex items-center gap-2 font-semibold">
          <Sparkles size={18} />
          <span>指令 / Chat</span>
        </div>
        {isLoading ? <Loader2 className="animate-spin" size={18} /> : null}
      </div>

      <div className="px-4 pb-2 space-y-3 max-h-80 overflow-y-auto">
        {chatLog.map((item, idx) => (
          <div key={`${item.role}-${idx}`} className="text-sm">
            <div className="flex items-center gap-2 text-xs uppercase tracking-wide text-slate-500 dark:text-slate-300">
              <span className="font-semibold">{item.role}</span>
              <span className="text-slate-400">/</span>
              <span className="text-slate-500">{idx + 1}</span>
            </div>
            <p className="mt-1 whitespace-pre-line leading-relaxed text-slate-700 dark:text-slate-100">
              {item.content}
            </p>
          </div>
        ))}
        {error ? <p className="text-amber-400 text-sm">{error}</p> : null}
      </div>

      <div className="flex items-center gap-2 p-4">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder="输入设计指令，回车发送"
          className="flex-1 rounded-xl border border-slate-200/60 dark:border-slate-700 bg-white/80 dark:bg-slate-900/70 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <button
          className="rounded-xl bg-indigo-600 text-white px-3 py-2 hover:bg-indigo-700 transition disabled:opacity-50"
          onClick={handleSend}
          disabled={isLoading}
        >
          <Send size={16} />
        </button>
      </div>
    </div>
  );
}
