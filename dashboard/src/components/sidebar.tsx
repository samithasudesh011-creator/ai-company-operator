"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

// [href, label, icon path]
const LINKS = [
  ["/", "Command Center", "M3 3h8v8H3zM13 3h8v5h-8zM13 10h8v11h-8zM3 13h8v8H3z"],
  ["/growth", "Growth", "M3 17l6-6 4 4 8-8M15 7h6v6"],
  ["/board", "Operations Board", "M4 4h4v16H4zM10 4h4v10h-4zM16 4h4v13h-4z"],
  ["/approvals", "Approvals", "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.500 12l2.5 2.500 4.500-5"],
  ["/runs", "Agent Runs", "M3 12h4l3-8 4 16 3-8h4"],
  ["/knowledge", "Knowledge & Memory", "M4 5a3 3 0 013-3h13v17H7a3 3 0 00-3 3zM4 19V5"],
  ["/settings", "Evals & Settings", "M4 6h10M18 6h2M4 18h4M12 18h8M16 4v4M10 16v4"],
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
    <aside className="flex shrink-0 flex-col gap-6 border-b border-line bg-surface p-4 md:sticky md:top-0 md:h-screen md:w-64 md:border-r md:border-b-0">
      <div className="flex items-center gap-3 px-1">
        <span aria-hidden className="grid size-9 place-items-center rounded-xl bg-accent text-sm font-bold text-white">
          AI
        </span>
        <div>
          <p className="text-sm font-semibold">Company Operator</p>
          <p className="text-xs text-muted">Agent control center</p>
        </div>
      </div>
      <nav className="flex gap-1 overflow-x-auto md:flex-col">
        {LINKS.map(([href, label, icon]) => (
          <Link
            key={href}
            href={href}
            aria-current={path === href ? "page" : undefined}
            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm whitespace-nowrap ${
              path === href ? "bg-accent/10 font-medium text-accent" : "text-muted hover:bg-accent/5 hover:text-fg"
            }`}
          >
            <svg aria-hidden viewBox="0 0 24 24" className="size-4 shrink-0" fill="none" stroke="currentColor"
              strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <path d={icon} />
            </svg>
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
