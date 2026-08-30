"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export default function TopBar({ dataMode }: { dataMode: string }) {
  const [query, setQuery] = useState("");
  const router = useRouter();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (query.trim().length === 0) return;
    router.push(`/topics/${encodeURIComponent(query.trim().toLowerCase().replace(/\s+/g, "-"))}`);
  }

  return (
    <div className="flex items-center gap-4 px-6 md:px-10 py-4 border-b border-line">
      <form onSubmit={handleSubmit} className="flex-1 max-w-xl">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="search any topic, protest, event or issue..."
          className="w-full rounded-full border border-line bg-surface px-4 py-2.5 text-sm outline-none focus:border-ink transition-colors"
        />
      </form>

      <div className="flex items-center gap-2 text-xs font-semibold text-ink/80 ml-auto">
        <span className="live-dot" />
        Live Updates
      </div>

      {dataMode === "mock" && <span className="demo-badge">Demo Data</span>}
      {dataMode === "replay" && <span className="demo-badge">Replay Mode</span>}
    </div>
  );
}
