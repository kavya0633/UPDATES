import CategoryNav from "@/components/CategoryNav";
import Hero from "@/components/Hero";
import TopBar from "@/components/TopBar";
import TrendingCard from "@/components/TrendingCard";
import { trendService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  let trends: Awaited<ReturnType<typeof trendService.getTrendingTopics>> = [];
  let categories: Awaited<ReturnType<typeof trendService.getCategories>> = [];
  let fetchError: string | null = null;

  try {
    [trends, categories] = await Promise.all([
      trendService.getTrendingTopics(),
      trendService.getCategories(),
    ]);
  } catch (err) {
    fetchError = "Could not reach the analytics backend. Is the API running on port 8000?";
  }

  const heroTopic = trends[0] ?? null;
  const recommended = trends.slice(1, 4);
  const latest = trends.slice(4);
  const dataMode = heroTopic?.data_mode ?? "mock";

  return (
    <div>
      <TopBar dataMode={dataMode} />
      <CategoryNav categories={categories.map((c) => c.name)} />

      <div className="px-6 md:px-10 pb-16">
        {fetchError && (
          <div className="card p-4 mb-6 text-sm text-accent border-accent/30 bg-accent/5">{fetchError}</div>
        )}

        <section className="mb-10">
          <Hero topic={heroTopic} />
        </section>

        {recommended.length > 0 && (
          <section className="mb-10">
            <h2 className="font-display text-xl font-semibold mb-4">Recommended For You</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {recommended.map((t) => (
                <TrendingCard key={t.id} topic={t} />
              ))}
            </div>
          </section>
        )}

        <section>
          <h2 className="font-display text-xl font-semibold mb-4">Trending &amp; Latest Stories</h2>
          {latest.length === 0 && trends.length === 0 && !fetchError && (
            <div className="card p-6 text-sm text-muted">
              No conversations analysed yet. Run the seed script to populate demo data:
              <code className="block mt-2 bg-surface rounded px-3 py-2 text-xs">
                docker compose exec backend python -m scripts.seed_demo --posts 24000
              </code>
            </div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {latest.map((t) => (
              <TrendingCard key={t.id} topic={t} />
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
