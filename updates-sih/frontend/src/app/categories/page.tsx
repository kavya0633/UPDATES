import TopBar from "@/components/TopBar";
import { trendService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function CategoriesPage() {
  const categories = await trendService.getCategories().catch(() => []);

  return (
    <div>
      <TopBar dataMode="mock" />
      <div className="px-6 md:px-10 py-8">
        <h1 className="font-display text-2xl font-bold mb-6">Categories</h1>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {categories.map((c) => (
            <div key={c.slug} className="card p-5">
              <h3 className="font-display font-semibold">{c.name}</h3>
              <p className="text-xs text-muted mt-1">{c.topic_count} active topics</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
