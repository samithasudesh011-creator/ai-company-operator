import { Suspense } from "react";
import { connection } from "next/server";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Run = {
  id: number;
  ticket_id: number;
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
  if (!runs) return <p role="alert">⚠ Could not load runs. Check that the backend is running.</p>;
  if (!runs.length) return <p className="text-muted">No agent runs yet.</p>;
  return (
    <div className="flex flex-col gap-2">
      {runs.map((r) => (
        <details key={r.id} className="rounded-xl border border-line bg-surface p-4 text-sm">
          <summary className="cursor-pointer">
            {STATUS[r.status]} · {r.agent} · ticket #{r.ticket_id}
            <span className="text-muted">
              {" "}· {r.tokens_in} in / {r.tokens_out} out tokens · {r.latency_ms ?? "–"} ms · {r.model}
            </span>
          </summary>
          {r.steps.map((s, i) => (
            <div key={i} className="mt-3">
              <p className="text-xs text-muted">{s.kind}</p>
              <pre className="overflow-x-auto text-xs whitespace-pre-wrap">
                {JSON.stringify(s.detail, null, 2)}
              </pre>
            </div>
          ))}
        </details>
      ))}
    </div>
  );
}

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">Agent Runs</h1>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading runs…</p>}>
        <Runs />
      </Suspense>
    </div>
  );
}
