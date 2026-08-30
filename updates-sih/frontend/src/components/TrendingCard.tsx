import Link from "next/link";
import type { TrendingTopic } from "@/types";

const STATUS_STYLES: Record<string, string> = {
  RISING: "bg-accent/10 text-accent",
  EMERGING: "bg-accent/10 text-accent",
  STABLE: "bg-surface text-muted",
  DECLINING: "bg-surface text-muted",
};

export default function TrendingCard({ topic }: { topic: TrendingTopic }) {
  return (
    <Link
      href={`/topics/${topic.slug}`}
      className="card p-5 flex flex-col gap-3 hover:shadow-sm hover:-translate-y-0.5 transition-all"
    >
      <div className="flex items-center justify-between">
        <span className="text-[11px] uppercase tracking-wide text-muted font-semibold">{topic.category}</span>
        <span className={`text-[11px] font-semibold px-2 py-1 rounded-full ${STATUS_STYLES[topic.trend_status] || ""}`}>
          {topic.trend_status}
        </span>
      </div>
      <h3 className="font-display text-lg font-semibold leading-snug">{topic.title}</h3>
      <div className="flex items-center justify-between text-xs text-muted mt-auto pt-2">
        <span>{topic.conversation_count.toLocaleString("en-IN")} conversations</span>
        <span>{topic.sentiment_negative_pct}% negative</span>
      </div>
      <div className="text-[11px] text-muted">Updated {topic.updated_minutes_ago} min ago</div>
    </Link>
  );
}
