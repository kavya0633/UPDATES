import type { TopicConfidence } from "@/types";

const BADGE_STYLES: Record<string, string> = {
  HIGH: "bg-ink text-white",
  MEDIUM: "bg-surface text-ink border border-line",
  LOW: "bg-accent/10 text-accent",
};

export default function ConfidencePanel({ confidence }: { confidence: TopicConfidence }) {
  return (
    <div className="card p-6">
      <div className="flex items-center justify-between mb-5">
        <h3 className="font-display text-lg font-semibold">Data Confidence</h3>
        <span className={`text-xs font-semibold px-3 py-1 rounded-full ${BADGE_STYLES[confidence.overall]}`}>
          {confidence.overall} &middot; {Math.round(confidence.score * 100)}%
        </span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6 text-sm">
        <Stat label="Sources Analysed" value={confidence.sources_analysed} />
        <Stat label="Total Conversations" value={confidence.total_conversations.toLocaleString("en-IN")} />
        <Stat label="Unique Authors" value={confidence.unique_authors.toLocaleString("en-IN")} />
        <Stat label="Last Updated" value={`${confidence.last_updated_minutes_ago} min ago`} />
      </div>

      <div className="space-y-2.5">
        {confidence.factors.map((f) => (
          <div key={f.name} title={f.explanation}>
            <div className="flex items-center justify-between text-xs mb-1">
              <span className="capitalize text-muted">{f.name.replace(/_/g, " ")}</span>
              <span className="font-medium">{Math.round(f.score * 100)}%</span>
            </div>
            <div className="h-1.5 rounded-full bg-surface overflow-hidden">
              <div className="h-full bg-ink rounded-full" style={{ width: `${f.score * 100}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <p className="text-[11px] uppercase tracking-wide text-muted">{label}</p>
      <p className="font-display text-lg font-semibold">{value}</p>
    </div>
  );
}
