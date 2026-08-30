import type { TopicDemographics } from "@/types";

function InfoCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card p-5">
      <h4 className="text-[11px] uppercase tracking-wide text-muted font-semibold mb-2">{title}</h4>
      {children}
    </div>
  );
}

function UnavailableNote({ reason }: { reason?: string | null }) {
  return (
    <div>
      <p className="text-sm font-medium text-muted">Unavailable</p>
      <p className="text-xs text-muted mt-1 leading-relaxed">{reason}</p>
    </div>
  );
}

export default function UnderstandConversation({ demographics }: { demographics: TopicDemographics }) {
  const topGeo = demographics.geography[0];
  const topLang = demographics.language[0];
  const topPlatform = demographics.platforms[0];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <InfoCard title="Geography">
        {topGeo ? (
          <p className="text-sm">
            Highest activity in <span className="font-semibold">{topGeo.category}</span>
            <span className="text-muted"> ({topGeo.value}% of geotagged conversations)</span>
          </p>
        ) : (
          <UnavailableNote reason="No location signal observed for this topic yet." />
        )}
      </InfoCard>

      <InfoCard title="Language">
        {topLang ? (
          <p className="text-sm">
            <span className="font-semibold">{topLang.category}</span> dominates the conversation
            <span className="text-muted"> ({topLang.value}%)</span>
          </p>
        ) : (
          <UnavailableNote reason="Language detection has not run for this topic yet." />
        )}
      </InfoCard>

      <InfoCard title="Age Groups">
        <UnavailableNote reason={demographics.age[0]?.reason} />
      </InfoCard>

      <InfoCard title="Gender">
        <UnavailableNote reason={demographics.gender[0]?.reason} />
      </InfoCard>

      <InfoCard title="Key Topics">
        <p className="text-sm">{demographics.key_topics.join(", ")}</p>
      </InfoCard>

      <InfoCard title="Platforms">
        {topPlatform ? (
          <p className="text-sm">
            <span className="font-semibold capitalize">{topPlatform.category}</span> leads the discussion
            <span className="text-muted"> ({topPlatform.value}%)</span>
          </p>
        ) : (
          <UnavailableNote reason="No platform data available." />
        )}
      </InfoCard>
    </div>
  );
}
