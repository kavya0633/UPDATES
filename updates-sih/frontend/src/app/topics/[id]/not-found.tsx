import Link from "next/link";

export default function TopicNotFound() {
  return (
    <div className="px-10 py-16 max-w-xl">
      <Link href="/" className="text-sm text-muted hover:text-ink">
        ← Back to Home
      </Link>
      <h1 className="font-display text-2xl font-bold mt-6 mb-2">Topic not found</h1>
      <p className="text-muted text-sm">
        This topic hasn&apos;t been analysed yet, or the slug doesn&apos;t match any seeded topic. Try one of the
        topics on the homepage, or search for a new one.
      </p>
    </div>
  );
}
