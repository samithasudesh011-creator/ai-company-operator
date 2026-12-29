"use client";

import { useActionState } from "react";
import { submit } from "./actions";

const BOX = "rounded-lg border border-line px-4 py-2 text-sm disabled:opacity-50";

/** Without an id it asks for a new experiment; with one it approves or rejects it. */
export default function GrowthForm({ id }: { id?: number }) {
  const [error, action, pending] = useActionState(submit, "");
  return (
    <form action={action} className="flex flex-wrap items-center gap-2">
      <input type="password" name="password" required aria-label="Admin password"
        placeholder="Admin password" className={BOX} />
      {id === undefined ? (
        <button disabled={pending} className={`${BOX} text-accent`}>
          {pending ? "Thinking…" : "Propose experiment"}
        </button>
      ) : (
        <>
          <input type="hidden" name="id" value={id} />
          <button name="decision" value="approve" disabled={pending} className={`${BOX} text-accent`}>
            ✓ Approve
          </button>
          <button name="decision" value="reject" disabled={pending} className={BOX}>✕ Reject</button>
        </>
      )}
      {error && <p role="alert" className="w-full text-sm">⚠ {error}</p>}
    </form>
  );
}
