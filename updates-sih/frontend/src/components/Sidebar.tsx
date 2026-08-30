import Link from "next/link";

const NAV_ITEMS = [
  { label: "Home", href: "/", icon: "⌂" },
  { label: "Live", href: "/live", icon: "◉" },
  { label: "Top Stories", href: "/stories", icon: "▤" },
  { label: "Saved", href: "/saved", icon: "☆" },
  { label: "Categories", href: "/categories", icon: "▦" },
  { label: "My Feed", href: "/feed", icon: "≡" },
  { label: "Settings", href: "/settings", icon: "⚙" },
];

export default function Sidebar() {
  return (
    <aside className="hidden md:flex md:flex-col w-60 shrink-0 border-r border-line px-5 py-6 sticky top-0 h-screen">
      <Link href="/" className="mb-8 block">
        <span className="font-display text-2xl font-bold tracking-tight">UPDATES</span>
        <span className="block text-[11px] uppercase tracking-widest text-muted mt-0.5">
          Real Time. Verified.
        </span>
      </Link>

      <nav className="flex flex-col gap-1">
        {NAV_ITEMS.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-ink/80 hover:bg-surface hover:text-ink transition-colors"
          >
            <span className="w-5 text-center text-base leading-none">{item.icon}</span>
            {item.label}
          </Link>
        ))}
      </nav>

      <div className="mt-auto pt-6 border-t border-line">
        <p className="text-[11px] text-muted leading-relaxed">
          UPDATES analyses only public, aggregate conversation data. No individual profiling.
        </p>
      </div>
    </aside>
  );
}
