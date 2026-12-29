"use client";

import { useActionState } from "react";
import { decide } from "./actions";

const BUTTON = "rounded-lg border border-line px-4 py-2 text-sm disabled:opacity-50";

export default function DecisionForm({ id, sha }: { id: number; sha: string }) {
  const [error, action, pending] = useActionState(decide, "");
  return (
    <form action={action} className="flex flex-wrap items-center gap-2">
      <input type="hidden" name="id" value={id} />
      <input type="hidden" name="sha" value={sha} />
      <input type="password" name="password" required aria-label="Admin password"
        placeholder="Admin password" className={BUTTON} />
      <button name="decision" value="approve" disabled={pending} className={`${BUTTON} text-accent`}>
        ✓ Approve and merge
      </button>
      <button name="decision" value="reject" disabled={pending} className={BUTTON}>
        ✕ Reject
      </button>
      {error && <p role="alert" className="w-full text-sm">⚠ {error}</p>}
    </form>
  );
}
