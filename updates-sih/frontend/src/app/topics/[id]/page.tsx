import Link from "next/link";
import { notFound } from "next/navigation";
import ConfidencePanel from "@/components/ConfidencePanel";
import DriversGrid from "@/components/DriversGrid";
import SentimentDonut from "@/components/SentimentDonut";
import UnderstandConversation from "@/components/UnderstandConversation";
import VoicesSection from "@/components/VoicesSection";
import { ApiError, topicService } from "@/services/api";

export const dynamic = "force-dynamic";

export default async function TopicPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  try {
    const [overview, sentiment, insight, demographics, drivers, voices, confidence] = await Promise.all([
      topicService.getOverview(id),
      topicService.getSentiment(id),
      topicService.getInsight(id),
      topicService.getDemographics(id),
      topicService.getDrivers(id),
      topicService.getVoices(id),
      topicService.getConfidence(id),
    ]);

    return (
      <div>
        <div className="px-6 md:px-10 py-4 border-b border-line flex items-center justify-between">
          <Link href="/" className="text-sm text-muted hover:text-ink">
            ← Back to Home
          </Link>
          {overview.data_mode === "mock" && <span className="demo-badge">Demo Data</span>}
        </div>

        <div className="px-6 md:px-10 py-8 max-w-6xl">
          <div className="flex items-center gap-2 text-xs font-semibold text-accent mb-3">
            {overview.is_live && (
              <>
                <span className="live-dot" /> LIVE
              </>
            )}
            <span className="text-muted font-normal">
              {overview.total_conversations.toLocaleString("en-IN")} public conversations analyzed &middot; Updated{" "}
              {overview.updated_minutes_ago} min ago
            </span>
          </div>
          <h1 className="font-display text-3xl md:text-4xl font-bold mb-1">{overview.title}</h1>
          <p className="text-muted mb-10">{overview.subtitle}</p>

          <section className="card p-6 mb-8">
            <h2 className="font-display text-lg font-semibold mb-4">Overall Public Sentiment</h2>
            <SentimentDonut sentiment={sentiment} />
          </section>

          <section className="card p-6 mb-8 border-l-4 border-l-accent">
            <h2 className="font-display text-lg font-semibold mb-2">AI Insight</h2>
            <p className="text-sm leading-relaxed mb-4">{insight.summary}</p>
            {insight.notable_changes.length > 0 && (
              <ul className="text-xs text-muted list-disc list-inside space-y-1 mb-3">
                {insight.notable_changes.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            )}
            <details className="text-xs text-muted">
              <summary className="cursor-pointer select-none">Limitations &amp; caveats</summary>
              <ul className="list-disc list-inside mt-2 space-y-1">
                {insight.caveats.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </details>
          </section>

          <section className="mb-8">
            <h2 className="font-display text-lg font-semibold mb-4">Understand the Conversation</h2>
            <UnderstandConversation demographics={demographics} />
          </section>

          <section className="mb-8">
            <h2 className="font-display text-lg font-semibold mb-4">What&apos;s Driving the Conversation?</h2>
            <DriversGrid drivers={drivers.topics} />
          </section>

          <section className="mb-8">
            <h2 className="font-display text-lg font-semibold mb-4">Voices from the Public</h2>
            <VoicesSection voices={voices.voices} />
          </section>

          <section className="mb-16">
            <ConfidencePanel confidence={confidence} />
          </section>
        </div>
      </div>
    );
  } catch (err) {
    const status = err instanceof ApiError ? err.status : 500;
    if (status === 404) {
      notFound();
    }
    return (
      <div className="px-10 py-16 max-w-xl">
        <Link href="/" className="text-sm text-muted hover:text-ink">
          ← Back to Home
        </Link>
        <h1 className="font-display text-2xl font-bold mt-6 mb-2">Something went wrong</h1>
        <p className="text-muted text-sm">
          Could not reach the analytics backend. Confirm the API is running on port 8000.
        </p>
      </div>
    );
  }
}
