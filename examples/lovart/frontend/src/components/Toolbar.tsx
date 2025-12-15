import { CircleDot, Moon, SunMedium } from "lucide-react";

interface Props {
  activeAgent: string;
  onToggleTheme: () => void;
  theme: "light" | "dark";
}

export function Toolbar({ activeAgent, onToggleTheme, theme }: Props) {
  return (
    <div className="glass-panel fixed top-4 left-1/2 -translate-x-1/2 px-5 py-3 flex items-center gap-4 bg-panel-light dark:bg-panel-dark text-slate-900 dark:text-white">
      <div className="flex items-center gap-2 text-sm font-semibold">
        <CircleDot className="text-emerald-500" size={16} />
        <span>Agent</span>
        <span className="px-2 py-1 rounded-full bg-emerald-100 text-emerald-700 dark:bg-emerald-900/50 dark:text-emerald-200 text-xs">
          {activeAgent}
        </span>
      </div>
      <button
        className="ml-4 flex items-center gap-2 text-sm px-3 py-1.5 rounded-full bg-slate-900 text-white dark:bg-white/90 dark:text-slate-900"
        onClick={onToggleTheme}
      >
        {theme === "dark" ? <SunMedium size={16} /> : <Moon size={16} />}
        <span>{theme === "dark" ? "Light" : "Dark"} Mode</span>
      </button>
    </div>
  );
}
