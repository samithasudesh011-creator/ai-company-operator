"use client";

import { useActionState } from "react";
import { expire } from "./actions";

const BOX = "rounded-lg border border-line px-3 py-1 text-xs disabled:opacity-50";

export default function ExpireForm({ id }: { id: number }) {
  const [error, action, pending] = useActionState(expire, "");
  return (
    <form action={action} className="flex flex-wrap items-center gap-2">
      <input type="hidden" name="id" value={id} />
      <input type="password" name="password" required aria-label="Admin password"
        placeholder="Admin password" className={BOX} />
      <button disabled={pending} className={BOX}>Expire</button>
      {error && <p role="alert" className="text-xs">⚠ {error}</p>}
    </form>
  );
}
