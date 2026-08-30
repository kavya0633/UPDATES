import type { Voice } from "@/types";

const LABELS: Record<Voice["category"], string> = {
  supporting: "Supporting Voice",
  concerned: "Concerned Voice",
  questioning: "Neutral / Questioning Voice",
};

export default function VoicesSection({ voices }: { voices: Voice[] }) {
  if (voices.length === 0) {
    return (
      <div className="card p-6 text-sm text-muted">
        Not enough analysed conversations yet to surface representative voices for this topic.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
      {voices.map((v) => (
        <div key={v.category} className="card p-5 flex flex-col gap-3">
          <span className="text-[11px] uppercase tracking-wide text-muted font-semibold">{LABELS[v.category]}</span>
          <p className="text-sm leading-relaxed">&ldquo;{v.text}&rdquo;</p>
          <div className="text-xs text-muted mt-auto pt-2 flex items-center justify-between">
            <span>{v.display_author}</span>
            <span className="capitalize">{v.platform}</span>
          </div>
        </div>
      ))}
    </div>
  );
}
