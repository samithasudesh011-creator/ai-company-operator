"use client";

import { useActionState } from "react";
import { fix } from "./actions";

export default function FixButton({ id }: { id: number }) {
  const [error, action, pending] = useActionState(fix, "");
  return (
    <form action={action} className="mt-2">
      <input type="hidden" name="id" value={id} />
      <button disabled={pending} className="rounded-lg border border-line px-3 py-1 text-xs font-medium text-accent disabled:opacity-50">
        {pending ? "Starting…" : "Fix with Engineer"}
      </button>
      {error && <p role="alert" className="mt-1 text-xs">⚠ {error}</p>}
    </form>
  );
}
