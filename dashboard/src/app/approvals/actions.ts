"use server";

import { refresh } from "next/cache";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function decide(_prev: string, form: FormData): Promise<string> {
  const id = Number(form.get("id"));
  const decision = form.get("decision") === "approve" ? "approve" : "reject";
  try {
    const res = await fetch(`${API_URL}/approvals/${id}/${decision}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sha: form.get("sha"), password: form.get("password") }),
    });
    if (!res.ok) return (await res.json()).detail ?? "Request failed";
  } catch {
    return "Could not reach the backend";
  }
  refresh();
  return "";
}
