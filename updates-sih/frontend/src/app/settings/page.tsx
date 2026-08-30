import TopBar from "@/components/TopBar";
import { statusService } from "@/services/api";

export const dynamic = "force-dynamic";

const STATUS_COLORS: Record<string, string> = {
  CONNECTED: "text-ink",
  MOCK: "text-muted",
  REPLAY: "text-muted",
  LIMITED: "text-accent",
  DISCONNECTED: "text-accent",
};

export default async function SettingsPage() {
  const sources = await statusService.getSourceStatus().catch(() => []);

  return (
    <div>
      <TopBar dataMode="mock" />
      <div className="px-6 md:px-10 py-8 max-w-2xl">
        <h1 className="font-display text-2xl font-bold mb-6">Settings</h1>

        <section className="card p-6 mb-6">
          <h2 className="font-display text-lg font-semibold mb-1">Data Source Status</h2>
          <p className="text-xs text-muted mb-4">
            Reflects DATA_MODE and, in LIVE mode, whether credentials are configured in .env. This does not guarantee
            the live API call will succeed -- see the ingestion adapter logs for that.
          </p>
          <div className="flex flex-col divide-y divide-line">
            {sources.map((s) => (
              <div key={s.platform} className="py-3 flex items-center justify-between text-sm">
                <span className="capitalize font-medium">{s.platform}</span>
                <span className={`font-semibold ${STATUS_COLORS[s.status] || ""}`}>{s.status}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="card p-6">
          <h2 className="font-display text-lg font-semibold mb-1">Switching Modes</h2>
          <p className="text-sm text-muted leading-relaxed">
            Set <code className="bg-surface px-1 py-0.5 rounded">DATA_MODE</code> to{" "}
            <code className="bg-surface px-1 py-0.5 rounded">mock</code>,{" "}
            <code className="bg-surface px-1 py-0.5 rounded">replay</code>, or{" "}
            <code className="bg-surface px-1 py-0.5 rounded">live</code> in the backend&apos;s{" "}
            <code className="bg-surface px-1 py-0.5 rounded">.env</code> file, then restart the backend container.
            The frontend never knows which mode produced the data it is displaying.
          </p>
        </section>
      </div>
    </div>
  );
}
