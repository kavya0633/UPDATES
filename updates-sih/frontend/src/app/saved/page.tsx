"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import TopBar from "@/components/TopBar";

interface SavedItem {
  slug: string;
  title: string;
  savedAt: string;
}

const STORAGE_KEY = "updates:saved-topics";

export default function SavedPage() {
  const [items, setItems] = useState<SavedItem[]>([]);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      setItems(raw ? JSON.parse(raw) : []);
    } catch {
      setItems([]);
    }
  }, []);

  function remove(slug: string) {
    const next = items.filter((i) => i.slug !== slug);
    setItems(next);
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  }

  return (
    <div>
      <TopBar dataMode="mock" />
      <div className="px-6 md:px-10 py-8 max-w-2xl">
        <h1 className="font-display text-2xl font-bold mb-2">Saved Stories</h1>
        <p className="text-sm text-muted mb-6">
          Saved locally in this browser for the SIH prototype. A server-backed saved-stories API can replace this in a
          later phase without changing this page&apos;s layout.
        </p>

        {items.length === 0 && (
          <div className="card p-6 text-sm text-muted">
            Nothing saved yet. Open any topic page and use &ldquo;Save&rdquo; there once it&apos;s wired up, or add
            one now:
          </div>
        )}

        <div className="flex flex-col divide-y divide-line">
          {items.map((item) => (
            <div key={item.slug} className="py-4 flex items-center justify-between">
              <Link href={`/topics/${item.slug}`} className="font-medium hover:text-accent">
                {item.title}
              </Link>
              <button onClick={() => remove(item.slug)} className="text-xs text-muted hover:text-accent">
                Remove
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function saveTopic(slug: string, title: string) {
  if (typeof window === "undefined") return;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  const items: SavedItem[] = raw ? JSON.parse(raw) : [];
  if (items.some((i) => i.slug === slug)) return;
  items.unshift({ slug, title, savedAt: new Date().toISOString() });
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
}
