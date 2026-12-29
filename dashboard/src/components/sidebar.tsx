"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const LINKS = [
  ["/", "Command Center"],
  ["/growth", "Growth"],
  ["/board", "Operations Board"],
  ["/approvals", "Approvals"],
  ["/runs", "Agent Runs"],
  ["/knowledge", "Knowledge & Memory"],
  ["/settings", "Evals & Settings"],
];

function toggleTheme() {
  const root = document.documentElement;
  const next = root.dataset.theme === "dark" ? "light" : "dark";
  root.dataset.theme = next;
  try {
    document.cookie = `theme=${next}; path=/; max-age=31536000`;
  } catch {}
}

export default function Sidebar() {
  const path = usePathname();
  return (
    <aside className="flex shrink-0 flex-col gap-4 border-b border-line bg-surface p-4 md:min-h-screen md:w-64 md:border-r md:border-b-0">
      <p className="font-semibold">AI Company Operator</p>
      <nav className="flex gap-1 overflow-x-auto md:flex-col">
        {LINKS.map(([href, label]) => (
          <Link
            key={href}
            href={href}
            aria-current={path === href ? "page" : undefined}
            className={`rounded-lg px-3 py-2 text-sm whitespace-nowrap ${
              path === href ? "bg-accent/10 font-medium text-accent" : "text-muted hover:text-fg"
            }`}
          >
            {label}
          </Link>
        ))}
      </nav>
      <div className="flex items-center gap-2 md:mt-auto md:flex-col md:items-start">
        <span className="rounded-full border border-line px-3 py-1 text-xs text-muted">Simulated data</span>
        <button onClick={toggleTheme} className="rounded-lg border border-line px-3 py-2 text-sm">
          Toggle theme
        </button>
      </div>
    </aside>
  );
}

