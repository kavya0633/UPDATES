const FALLBACK_CATEGORIES = [
  "Geopolitics",
  "Protest",
  "Foreign Affairs",
  "Laws",
  "Economy",
  "Environment",
  "Science & Tech",
  "Education",
  "More",
];

export default function CategoryNav({ categories }: { categories: string[] }) {
  const list = categories.length > 0 ? categories : FALLBACK_CATEGORIES;
  return (
    <div className="flex flex-wrap gap-2 px-6 md:px-10 py-4">
      {list.map((cat) => (
        <button
          key={cat}
          className="text-sm font-medium px-4 py-2 rounded-full border border-line hover:border-ink hover:bg-surface transition-colors"
        >
          {cat}
        </button>
      ))}
    </div>
  );
}
