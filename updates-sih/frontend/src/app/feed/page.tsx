import TopBar from "@/components/TopBar";
import TrendingCard from "@/components/TrendingCard";
import { trendService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function FeedPage() {
  const trends = await trendService.getTrendingTopics().catch(() => []);

  return (
    <div>
      <TopBar dataMode={trends[0]?.data_mode ?? "mock"} />
      <div className="px-6 md:px-10 py-8">
        <h1 className="font-display text-2xl font-bold mb-2">My Feed</h1>
        <p className="text-sm text-muted mb-6">
          Personalization (based on saved topics and categories you follow) is planned for a later phase. For now this
          shows all active topics, most recently updated first.
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...trends]
            .sort((a, b) => a.updated_minutes_ago - b.updated_minutes_ago)
            .map((t) => (
              <TrendingCard key={t.id} topic={t} />
            ))}
        </div>
      </div>
    </div>
  );
}
