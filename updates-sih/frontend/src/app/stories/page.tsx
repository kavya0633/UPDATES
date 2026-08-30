import Link from "next/link";
import TopBar from "@/components/TopBar";
import { trendService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function StoriesPage() {
  const stories = await trendService.getStories().catch(() => []);

  return (
    <div>
      <TopBar dataMode="mock" />
      <div className="px-6 md:px-10 py-8 max-w-3xl">
        <h1 className="font-display text-2xl font-bold mb-6">Top Stories</h1>
        <div className="flex flex-col divide-y divide-line">
          {stories.map((s) => (
            <Link key={s.id} href={`/topics/${s.slug}`} className="py-5 hover:bg-surface -mx-2 px-2 rounded-lg transition-colors">
              <span className="text-[11px] uppercase tracking-wide text-muted font-semibold">{s.category}</span>
              <h3 className="font-display text-lg font-semibold mt-1">{s.title}</h3>
              <p className="text-sm text-muted mt-1 line-clamp-2">{s.summary}</p>
              <p className="text-xs text-muted mt-2">
                {s.conversation_count.toLocaleString("en-IN")} conversations &middot; Updated {s.updated_minutes_ago} min ago
              </p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
