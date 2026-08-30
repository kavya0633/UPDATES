import Link from "next/link";
import type { TrendingTopic } from "@/types";

export default function Hero({ topic }: { topic: TrendingTopic | null }) {
  if (!topic) {
    return (
      <div className="card p-10 text-center text-muted">
        No trending topic available yet. Seed demo data to populate the dashboard.
      </div>
    );
  }

  return (
    <div className="rounded-card overflow-hidden border border-line bg-ink text-white p-8 md:p-12 relative">
      <div className="flex items-center gap-2 text-[11px] uppercase tracking-widest text-white/70 mb-4">
        <span className="w-2 h-2 rounded-full bg-accent animate-pulse" />
        Latest &middot; {topic.category}
      </div>
      <h1 className="font-display text-3xl md:text-5xl font-bold leading-[1.05] mb-4 max-w-2xl">
        {topic.title.toUpperCase()}
      </h1>
      <p className="text-white/70 text-sm md:text-base mb-1 max-w-xl">
        Voices. Rights. Equality.
      </p>
      <p className="text-white/50 text-xs md:text-sm mb-8 max-w-xl">
        Real time updates. Verified news. {topic.conversation_count.toLocaleString("en-IN")} conversations analysed.
      </p>
      <Link
        href={`/topics/${topic.slug}`}
        className="inline-flex items-center gap-2 bg-accent hover:bg-accent-dark transition-colors text-white text-sm font-semibold px-5 py-3 rounded-full"
      >
        Explore Live Coverage →
      </Link>
    </div>
  );
}
