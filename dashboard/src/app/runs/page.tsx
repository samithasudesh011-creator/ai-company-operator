import { Suspense } from "react";
import { connection } from "next/server";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Run = {
  id: number;
  ticket_id: number | null;
  agent: string;
  status: string;
  model: string;
  tokens_in: number;
  tokens_out: number;
  latency_ms: number | null;
  error: string | null;
  steps: { kind: string; detail: unknown }[];
};

const STATUS: Record<string, string> = { ok: "✓ OK", error: "✕ Error", running: "… Running" };

async function getRuns(): Promise<Run[] | null> {
  try {
    const res = await fetch(`${API_URL}/runs`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function Runs() {
  await connection();
  const runs = await getRuns();
  if (!runs) return <p role="alert">⚠ Could not load agent runs. Check that the backend is running.</p>;
  if (!runs.length) return <p className="text-muted">No agent runs yet.</p>;
  return runs.map((r) => (
    <details key={r.id} className="rounded-xl border border-line bg-surface p-4">
      <summary className="cursor-pointer text-sm">
        <span className="font-medium capitalize">{r.agent}</span> {r.ticket_id !== null && ` · ticket #${r.ticket_id}`} · {STATUS[r.status]}
        <span className="text-muted">
          {" "}· {r.latency_ms === null ? "–" : `${(r.latency_ms / 1000).toFixed(1)} s`} · {r.tokens_in} in /{" "}
          {r.tokens_out} out · {r.model}
        </span>
      </summary>
      {r.error && <p role="alert" className="mt-2 text-sm">⚠ {r.error}</p>}
      {r.steps.map((s, i) => (
        <div key={i} className="mt-3">
          <p className="text-xs text-muted">{s.kind}</p>
          <pre className="max-h-64 overflow-auto whitespace-pre-wrap rounded-lg border border-line p-3 text-xs">
            {JSON.stringify(s.detail, null, 2)}
          </pre>
        </div>
      ))}
    </details>
  ));
}

export default function Page() {
  return (
    <div className="flex flex-col gap-3">
      <div>
        <h1 className="text-2xl font-semibold">Agent Runs</h1>
        <p className="text-sm text-muted">Latest 50 runs. Select a run to see its steps.</p>
      </div>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading runs…</p>}>
        <Runs />
      </Suspense>
    </div>
  );
}
