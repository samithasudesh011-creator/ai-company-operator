import { Suspense } from "react";
import { connection } from "next/server";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";
const GRID = "grid gap-4 sm:grid-cols-2 xl:grid-cols-4";
const CARD = "rounded-xl border border-line bg-surface p-4";

type Summary = {
  orders: number;
  orders_prev: number;
  revenue_cents: number;
  revenue_cents_prev: number;
  customers: number;
  customers_prev: number;
};

const money = (cents: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);

function change(now: number, prev: number) {
  if (!prev) return "No earlier data";
  const pct = ((now - prev) / prev) * 100;
  const arrow = pct > 0 ? "▲" : pct < 0 ? "▼" : "■";
  return `${arrow} ${Math.abs(pct).toFixed(1)}% vs previous 30 days`;
}

async function getSummary(): Promise<Summary | null> {
  try {
    const res = await fetch(`${API_URL}/metrics/summary`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function Kpis() {
  await connection();
  const s = await getSummary();
  if (!s) {
    return (
      <p role="alert" className={CARD}>
        ⚠ Could not load metrics. Check that the backend is running.
      </p>
    );
  }
  const aov = s.orders ? s.revenue_cents / s.orders : 0;
  const aovPrev = s.orders_prev ? s.revenue_cents_prev / s.orders_prev : 0;
  const cards = [
    ["Revenue", money(s.revenue_cents), change(s.revenue_cents, s.revenue_cents_prev)],
    ["Orders", String(s.orders), change(s.orders, s.orders_prev)],
    ["Average order value", money(aov), change(aov, aovPrev)],
    ["New customers", String(s.customers), change(s.customers, s.customers_prev)],
  ];
  return (
    <div className={GRID}>
      {cards.map(([label, value, note]) => (
        <div key={label} className={CARD}>
          <p className="text-sm text-muted">{label}</p>
          <p className="mt-2 text-2xl font-semibold">{value}</p>
          <p className="mt-1 text-xs text-muted">{note}</p>
        </div>
      ))}
    </div>
  );
}

function Skeleton() {
  return (
    <div className={GRID} aria-label="Loading metrics">
      {[0, 1, 2, 3].map((i) => (
        <div key={i} className={`${CARD} h-28 animate-pulse`} />
      ))}
    </div>
  );
}

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl font-semibold">Command Center</h1>
        <p className="text-sm text-muted">Last 30 days</p>
      </div>
      <Suspense fallback={<Skeleton />}>
        <Kpis />
      </Suspense>
    </div>
  );
}
