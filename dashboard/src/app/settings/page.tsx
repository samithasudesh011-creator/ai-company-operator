import { Suspense } from "react";
import { connection } from "next/server";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Settings = {
  model: string;
  paused: boolean;
  max_runs: number;
  runs: number;
  errors: number;
  tokens: number;
};

async function getSettings(): Promise<Settings | null> {
  try {
    const res = await fetch(`${API_URL}/settings`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function Cards() {
  await connection();
  const s = await getSettings();
  if (!s) return <p role="alert">⚠ Could not load settings. Check that the backend is running.</p>;
  const rows = [
    ["Agents", s.paused ? "✕ Paused" : "✓ Running"],
    ["Model", s.model],
    ["Agent runs, last 24 h", `${s.runs} of ${s.max_runs}`],
    ["Failed runs, last 24 h", String(s.errors)],
    ["Tokens, last 24 h", s.tokens.toLocaleString("en-US")],
  ];
  return (
    <dl className="grid gap-3 sm:grid-cols-2">
      {rows.map(([label, value]) => (
        <div key={label} className="rounded-xl border border-line bg-surface p-4">
          <dt className="text-xs text-muted">{label}</dt>
          <dd className="text-lg font-medium">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

export default function Page() {
  return (
    <div className="flex flex-col gap-3">
      <h1 className="text-2xl font-semibold">Evals &amp; Settings</h1>
      <p className="text-sm text-muted">
        Limits are set in .env. Golden tests replay saved answers: <code>python -m pytest</code>.
        Live routing check: <code>python -m app.evals</code>.
      </p>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading…</p>}>
        <Cards />
      </Suspense>
    </div>
  );
}
