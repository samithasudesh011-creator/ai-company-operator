import { Suspense } from "react";
import { connection } from "next/server";
import FixButton from "./fix-button";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

const COLUMNS = [
  ["new", "New"],
  ["triaged", "Triaged"],
  ["fixing", "Fixing"],
  ["review", "Review"],
  ["awaiting_approval", "Awaiting approval"],
  ["deploying", "Deploying"],
  ["resolved", "Resolved"],
  ["rejected", "Rejected"],
  ["failed", "Failed"],
  ["rolled_back", "Rolled back"],
];

const PRIORITY: Record<string, string> = { high: "▲ High", medium: "■ Medium", low: "▼ Low" };

type Ticket = {
  id: number;
  title: string;
  priority: string;
  status: string;
  route: string | null;
  reply_draft: string | null;
  needs_human: boolean;
  pr_url: string | null;
  fix_error: string | null;
};

async function getTickets(): Promise<Ticket[] | null> {
  try {
    const res = await fetch(`${API_URL}/tickets`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function Board() {
  await connection();
  const tickets = await getTickets();
  if (!tickets) return <p role="alert">⚠ Could not load tickets. Check that the backend is running.</p>;
  if (!tickets.length) return <p className="text-muted">No tickets yet.</p>;
  return (
    <div className="flex gap-4 overflow-x-auto pb-4">
      {COLUMNS.map(([status, label]) => {
        const items = tickets.filter((t) => t.status === status);
        return (
          <section key={status} className="w-64 shrink-0">
            <h2 className="mb-2 text-sm font-medium text-muted">
              {label} ({items.length})
            </h2>
            <div className="flex flex-col gap-2">
              {items.map((t) => (
                <article key={t.id} className="rounded-xl border border-line bg-surface p-4">
                  <p className="text-xs text-muted">#{t.id}</p>
                  <p className="mt-1 text-sm">{t.title}</p>
                  <p className="mt-2 text-xs text-muted">{PRIORITY[t.priority]}
                    {t.route && ` · → ${t.route}`}
                  </p>
                  {t.needs_human && <p className="mt-1 text-xs">⚠ Needs human check</p>}
                  {t.pr_url && (
                    <a href={t.pr_url} target="_blank" rel="noreferrer" className="mt-1 block text-xs text-accent">
                      View pull request
                    </a>
                  )}
                  {t.fix_error && <p className="mt-1 text-xs">⚠ {t.fix_error}</p>}
                  {t.route === "engineer" && (t.status === "triaged" || t.status === "failed") && (
                    <FixButton id={t.id} />
                  )}
                  {t.reply_draft && (
                    <details className="mt-2 text-xs">
                      <summary className="cursor-pointer text-accent">Reply draft</summary>
                      <p className="mt-1 whitespace-pre-wrap">{t.reply_draft}</p>
                    </details>
                  )}
                </article>
              ))}
            </div>
          </section>
        );
      })}
    </div>
  );
}

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">Operations Board</h1>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading tickets…</p>}>
        <Board />
      </Suspense>
    </div>
  );
}
