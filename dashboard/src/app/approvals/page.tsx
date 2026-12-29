import { Suspense } from "react";
import { connection } from "next/server";
import DecisionForm from "./decision-form";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Approval = {
  id: number;
  title: string;
  pr_url: string;
  review: { risk: string; reason: string } | null;
  tests: string | null;
  sha: string | null;
  files: { path: string; patch: string }[];
  error: string | null;
};

async function getApprovals(): Promise<Approval[] | null> {
  try {
    const res = await fetch(`${API_URL}/approvals`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function List() {
  await connection();
  const items = await getApprovals();
  if (!items) return <p role="alert">⚠ Could not load approvals. Check that the backend is running.</p>;
  if (!items.length) return <p className="text-muted">Nothing is waiting for approval.</p>;
  return items.map((a) => (
    <article key={a.id} className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-4">
      <h2 className="font-medium">#{a.id} {a.title}</h2>
      <p className="text-sm text-muted">
        Risk: {a.review?.risk ?? "unknown"} · {a.review?.reason}{" "}
        <a href={a.pr_url} target="_blank" rel="noreferrer" className="text-accent">View pull request</a>
      </p>
      {a.files.map((f) => (
        <div key={f.path}>
          <p className="text-xs text-muted">{f.path}</p>
          <pre className="max-h-80 overflow-auto rounded-lg border border-line p-3 text-xs">{f.patch}</pre>
        </div>
      ))}
      <details className="text-xs">
        <summary className="cursor-pointer text-accent">Test results</summary>
        <pre className="mt-1 overflow-auto">{a.tests}</pre>
      </details>
      {a.error && <p role="alert" className="text-sm">⚠ {a.error}</p>}
      {a.sha && <DecisionForm id={a.id} sha={a.sha} />}
    </article>
  ));
}

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">Approvals</h1>
      <Suspense fallback={<p className="animate-pulse text-muted">Loading approvals…</p>}>
        <List />
      </Suspense>
    </div>
  );
}
