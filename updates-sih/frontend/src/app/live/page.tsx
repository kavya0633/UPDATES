import TopBar from "@/components/TopBar";
import TrendingCard from "@/components/TrendingCard";
import { trendService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function LivePage() {
  const trends = await trendService.getTrendingTopics().catch(() => []);
  const live = trends.filter((t) => t.updated_minutes_ago < 30);

  return (
    <div>
      <TopBar dataMode={trends[0]?.data_mode ?? "mock"} />
      <div className="px-6 md:px-10 py-8">
        <h1 className="font-display text-2xl font-bold mb-6">Live Right Now</h1>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {live.map((t) => (
            <TrendingCard key={t.id} topic={t} />
          ))}
        </div>
        {live.length === 0 && <p className="text-sm text-muted">Nothing actively updating right now.</p>}
      </div>
    </div>
  );
}
