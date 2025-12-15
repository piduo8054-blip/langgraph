import { useState } from "react";

import { ChatPanel } from "./components/ChatPanel";
import { FlowCanvas } from "./components/FlowCanvas";
import { Toolbar } from "./components/Toolbar";
import { useLovartFlow } from "./hooks/useLovartFlow";

export default function App() {
  const [theme, setTheme] = useState<"light" | "dark">("dark");
  const { nodes, edges, chatLog, submit, isLoading, activeAgent, error } = useLovartFlow();

  return (
    <div className={theme === "dark" ? "dark" : ""}>
      <div className="relative h-screen w-screen overflow-hidden bg-canvas-light dark:bg-canvas-dark text-slate-900 dark:text-white">
        <Toolbar
          activeAgent={activeAgent}
          onToggleTheme={() => setTheme(theme === "dark" ? "light" : "dark")}
          theme={theme}
        />

        <FlowCanvas nodes={nodes} edges={edges} />

        <ChatPanel chatLog={chatLog} onSubmit={submit} isLoading={isLoading} error={error} />

        <div className="glass-panel fixed right-6 top-20 w-72 bg-panel-light dark:bg-panel-dark p-4 space-y-3">
          <div className="text-sm font-semibold text-slate-700 dark:text-slate-100">
            数据流 / HUD
          </div>
          <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-200">
            <li>实时节点: {nodes.length}</li>
            <li>动态连线: {edges.length}</li>
            <li>已记录消息: {chatLog.length}</li>
          </ul>
          <p className="text-xs text-slate-500 dark:text-slate-300">
            画布支持鼠标滚轮缩放、拖拽平移，所有节点与连线都来自后端状态映射。
          </p>
        </div>
      </div>
    </div>
  );
}
