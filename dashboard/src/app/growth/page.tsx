import { Suspense } from "react";
import { connection } from "next/server";
import GrowthForm from "./forms";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

type Experiment = {
  id: number;
  title: string;
  hypothesis: string;
  action: string;
  metric: string;
  success_criteria: string;
  evidence: string;
  status: "proposed" | "approved" | "rejected";
  metrics: {
    orders: number;
    orders_prev: number;
    revenue_cents: number;
    revenue_cents_prev: number;
    customers: number;
    customers_prev: number;
  };
};

const STATUS = { proposed: "… Waiting for decision", approved: "✓ Approved", rejected: "✕ Rejected" };

async function getExperiments(): Promise<Experiment[] | null> {
  try {
    const res = await fetch(`${API_URL}/experiments`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function List() {
  await connection();
  const items = await getExperiments();
  if (!items) return <p role="alert">⚠ Could not load experiments. Check that the backend is running.</p>;
  if (!items.length) return <p className="text-muted">No experiments yet.</p>;
  return items.map((e) => (
    <article key={e.id} className="flex flex-col gap-2 rounded-xl border border-line bg-surface p-4 text-sm">
      <h2 className="text-base font-medium">{e.title}</h2>
      <p className="text-xs text-muted">{STATUS[e.status]} · target metric: {e.metric}</p>
      <p><b>Hypothesis:</b> {e.hypothesis}</p>
      <p><b>Action:</b> {e.action}</p>
      <p><b>Success:</b> {e.success_criteria}</p>
      <p><b>Evidence:</b> {e.evidence}</p>
      <p className="text-xs text-muted">
        Measured (last 30 days / 30 before): orders {e.metrics.orders} / {e.metrics.orders_prev} · revenue{" "}
        {(e.metrics.revenue_cents / 100).toFixed(2)} / {(e.metrics.revenue_cents_prev / 100).toFixed(2)} ·
        customers {e.metrics.customers} / {e.metrics.customers_prev}
      </p>
      {e.status === "proposed" && <GrowthForm id={e.id} />}
    </article>
  ));
}

export default function Page() {
  return (
    <div className="flex flex-col gap-3">
      <div>
        <h1 className="text-2xl font-semibold">Growth</h1>
        <p className="text-sm text-muted">The agent only proposes. You decide what to try.</p>
      </div>
      <GrowthForm />
      <Suspense fallback={<p className="animate-pulse text-muted">Loading experiments…</p>}>
        <List />
      </Suspense>
    </div>
  );
}
