"use client";

import { useActionState } from "react";
import { sendComplaint } from "./actions";

export default function ComplaintForm() {
  const [note, action, pending] = useActionState(sendComplaint, "");
  return (
    <form action={action} className="card flex flex-col gap-3 rounded-xl border border-line bg-surface p-5">
      <label htmlFor="message" className="text-sm font-medium">Try it: send a customer complaint</label>
      <textarea id="message" name="message" required minLength={3} maxLength={2000} rows={2}
        defaultValue="Checkout fails with a server error when I order without a coupon."
        className="rounded-lg border border-line bg-bg p-3 text-sm" />
      <div className="flex flex-wrap items-center gap-3">
        <button disabled={pending} className="rounded-lg border border-line px-4 py-2 text-sm font-medium text-accent disabled:opacity-50">
          {pending ? "Sending…" : "Send to agents"}
        </button>
        {note && <p role="status" className="text-xs text-muted">{note}</p>}
      </div>
    </form>
  );
}
