import type { Driver } from "@/types";

const STATUS_STYLES: Record<string, string> = {
  TOP_CONCERN: "bg-accent text-white",
  RISING: "bg-accent/10 text-accent",
  STABLE: "bg-surface text-muted",
  DECLINING: "bg-surface text-muted",
  EMERGING: "bg-accent/10 text-accent",
};

export default function DriversGrid({ drivers }: { drivers: Driver[] }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {drivers.map((d) => (
        <div key={d.name} className="card p-5 flex flex-col gap-3">
          <span className={`self-start text-[11px] font-semibold px-2.5 py-1 rounded-full ${STATUS_STYLES[d.status] || ""}`}>
            {d.status.replace("_", " ")}
          </span>
          <h4 className="font-display font-semibold leading-snug">{d.name}</h4>
          <div className="text-xs text-muted mt-auto pt-1">
            {d.volume.toLocaleString("en-IN")} conversations &middot;{" "}
            <span className={d.growth >= 0 ? "text-accent" : "text-muted"}>
              {d.growth >= 0 ? "+" : ""}
              {d.growth}%
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
