import Link from "next/link";
import { Suspense } from "react";
import { connection } from "next/server";
import ComplaintForm from "./complaint-form";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";
const GRID = "grid gap-4 sm:grid-cols-2 xl:grid-cols-4";
const CARD = "card rounded-xl border border-line bg-surface p-5";

type Summary = {
  orders: number;
  orders_prev: number;
  revenue_cents: number;
  revenue_cents_prev: number;
  customers: number;
  customers_prev: number;
};
type Day = { day: string; revenue_cents: number; orders: number };
type Ticket = { id: number; status: string };
type Run = { id: number; ticket_id: number | null; agent: string; status: string; latency_ms: number | null };

const STAGES = [
  ["new", "New"],
  ["triaged", "Triaged"],
  ["fixing", "Fixing"],
  ["review", "Review"],
  ["awaiting_approval", "Awaiting approval"],
  ["deploying", "Deploying"],
  ["resolved", "Resolved"],
];

const money = (cents: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);

async function get<T>(path: string): Promise<T | null> {
  try {
    const res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

function Change({ now, prev }: { now: number; prev: number }) {
  if (!prev) return <p className="mt-2 text-xs text-muted">No earlier data</p>;
  const pct = ((now - prev) / prev) * 100;
  const tone = pct > 0 ? "text-good" : pct < 0 ? "text-bad" : "text-muted";
  return (
    <p className="mt-2 text-xs text-muted">
      <span className={`font-medium ${tone}`}>
        {pct > 0 ? "▲" : pct < 0 ? "▼" : "■"} {Math.abs(pct).toFixed(1)}%
      </span>{" "}
      vs previous 30 days
    </p>
  );
}

function Chart({ days }: { days: Day[] }) {
  const max = Math.max(1, ...days.map((d) => d.revenue_cents));
  const x = (i: number) => (i / Math.max(1, days.length - 1)) * 600;
  const y = (v: number) => 170 - (v / max) * 160;
  const line = days.map((d, i) => `${i ? "L" : "M"}${x(i)} ${y(d.revenue_cents)}`).join(" ");
  return (
    <figure className="m-0">
      <p className="text-xs text-muted">Highest day: {money(max)}</p>
      <svg viewBox="0 0 600 170" preserveAspectRatio="none" role="img" aria-label="Daily revenue for the last 30 days"
        className="mt-2 h-48 w-full text-accent">
        {[10, 90, 170].map((v) => (
          <line key={v} x1="0" x2="600" y1={v} y2={v} stroke="var(--line)" vectorEffect="non-scaling-stroke" />
        ))}
        <path d={`${line} L600 170 L0 170 Z`} fill="currentColor" opacity="0.12" />
        <path d={line} fill="none" stroke="currentColor" strokeWidth="2" vectorEffect="non-scaling-stroke" />
        {days.map((d, i) => (
          <rect key={d.day} x={x(i) - 10} y="0" width="20" height="170" fill="transparent">
            <title>{`${d.day}: ${money(d.revenue_cents)}, ${d.orders} orders`}</title>
          </rect>
        ))}
      </svg>
      <figcaption className="mt-1 flex justify-between text-xs text-muted">
        <span>{days[0]?.day}</span>
        <span>{days.at(-1)?.day}</span>
      </figcaption>
    </figure>
  );
}

async function Overview() {
  await connection();
  const [s, days, tickets, runs] = await Promise.all([
    get<Summary>("/metrics/summary"),
    get<Day[]>("/metrics/daily"),
    get<Ticket[]>("/tickets"),
    get<Run[]>("/runs"),
  ]);
  if (!s || !days || !tickets || !runs) {
    return <p role="alert" className={CARD}>⚠ Could not load data. Check that the backend is running.</p>;
  }
  const aov = s.orders ? s.revenue_cents / s.orders : 0;
  const aovPrev = s.orders_prev ? s.revenue_cents_prev / s.orders_prev : 0;
  const cards: [string, string, number, number][] = [
    ["Revenue", money(s.revenue_cents), s.revenue_cents, s.revenue_cents_prev],
    ["Orders", String(s.orders), s.orders, s.orders_prev],
    ["Average order value", money(aov), aov, aovPrev],
    ["New customers", String(s.customers), s.customers, s.customers_prev],
  ];
  const count = (status: string) => tickets.filter((t) => t.status === status).length;
  const busiest = Math.max(1, ...STAGES.map(([status]) => count(status)));
  const waiting = count("awaiting_approval");

  return (
    <div className="flex flex-col gap-4">
      {waiting > 0 && (
        <Link href="/approvals" className="rounded-xl border border-accent/40 bg-accent/10 p-4 text-sm font-medium text-accent">
          {waiting} {waiting === 1 ? "fix is" : "fixes are"} waiting for your approval →
        </Link>
      )}
      <div className={GRID}>
        {cards.map(([label, value, now, prev]) => (
          <div key={label} className={CARD}>
            <p className="text-sm text-muted">{label}</p>
            <p className="mt-2 text-3xl font-semibold tracking-tight tabular-nums">{value}</p>
            <Change now={now} prev={prev} />
          </div>
        ))}
      </div>
      <div className="grid gap-4 xl:grid-cols-3">
        <section className={`${CARD} xl:col-span-2`}>
          <h2 className="text-sm font-medium">Daily revenue</h2>
          <Chart days={days} />
        </section>
        <section className={CARD}>
          <h2 className="text-sm font-medium">Ticket pipeline</h2>
          <ul className="mt-3 flex flex-col gap-3">
            {STAGES.map(([status, label]) => (
              <li key={status} className="text-xs">
                <div className="flex justify-between">
                  <span className="text-muted">{label}</span>
                  <span className="tabular-nums">{count(status)}</span>
                </div>
                <div className="mt-1 h-1.5 rounded-full bg-line">
                  <div className="h-full rounded-full bg-accent" style={{ width: `${(count(status) / busiest) * 100}%` }} />
                </div>
              </li>
            ))}
          </ul>
        </section>
      </div>
      <section className={CARD}>
        <div className="flex justify-between">
          <h2 className="text-sm font-medium">Recent agent activity</h2>
          <Link href="/runs" className="text-xs text-accent">View all</Link>
        </div>
        {runs.length === 0 && <p className="mt-3 text-sm text-muted">No agent runs yet. Send a complaint below.</p>}
        <ul className="mt-2 divide-y divide-line">
          {runs.slice(0, 6).map((r) => (
            <li key={r.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5 text-sm">
              <span>
                <span className="font-medium capitalize">{r.agent}</span>
                <span className="text-muted">{r.ticket_id !== null && ` · ticket #${r.ticket_id}`}</span>
              </span>
              <span className={`text-xs ${r.status === "ok" ? "text-good" : r.status === "error" ? "text-bad" : "text-muted"}`}>
                {r.status === "ok" ? "✓ OK" : r.status === "error" ? "✕ Error" : "… Running"}
                {r.latency_ms !== null && ` · ${(r.latency_ms / 1000).toFixed(1)} s`}
              </span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

function Skeleton() {
  return (
    <div className={GRID} aria-label="Loading metrics">
      {[0, 1, 2, 3].map((i) => (
        <div key={i} className={`${CARD} h-32 animate-pulse`} />
      ))}
    </div>
  );
}

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-3xl font-semibold">Command Center</h1>
        <p className="text-sm text-muted">AI agents handle the work. You approve what matters. Last 30 days.</p>
      </div>
      <Suspense fallback={<Skeleton />}>
        <Overview />
      </Suspense>
      <ComplaintForm />
    </div>
  );
}
