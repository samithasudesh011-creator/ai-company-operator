"use server";

import { refresh } from "next/cache";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function submit(_prev: string, form: FormData): Promise<string> {
  const id = Number(form.get("id"));
  const decision = form.get("decision");
  const path = decision === "approve" || decision === "reject" ? `/${id}/${decision}` : "";
  try {
    const res = await fetch(`${API_URL}/experiments${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password: form.get("password") }),
    });
    if (!res.ok) return (await res.json()).detail ?? "Request failed";
  } catch {
    return "Could not reach the backend";
  }
  refresh();
  return "";
}
