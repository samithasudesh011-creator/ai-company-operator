import { Suspense } from "react";
import { connection } from "next/server";
import ExpireForm from "./expire-form";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Memory = { id: number; ticket_id: number; content: string; expires_at: string; expired: boolean };

async function getMemories(): Promise<Memory[] | null> {
  try {
    const res = await fetch(`${API_URL}/memories`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function List() {
  await connection();
  const items = await getMemories();
  if (!items) return <p role="alert">⚠ Could not load memories. Check that the backend is running.</p>;
  if (!items.length) return <p className="text-muted">No memories yet.</p>;
  return items.map((m) => (
    <article key={m.id} className="flex flex-col gap-2 rounded-xl border border-line bg-surface p-4">
      <p className="text-sm">{m.content}</p>
      <p className="text-xs text-muted">
        Memory {m.id} · from ticket #{m.ticket_id} · ✓ Verified ·{" "}
        {m.expired ? "✕ Expired" : `expires ${m.expires_at.slice(0, 10)}`}
      </p>
      {!m.expired && <ExpireForm id={m.id} />}
    </article>
  ));
}

export default function Page() {
  return (
    <div className="flex flex-col gap-3">
      <h1 className="text-2xl font-semibold">Knowledge &amp; Memory</h1>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading memories…</p>}>
        <List />
      </Suspense>
    </div>
  );
}
