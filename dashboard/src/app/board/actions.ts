"use server";

import { refresh } from "next/cache";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function fix(_prev: string, form: FormData): Promise<string> {
  try {
    const res = await fetch(`${API_URL}/tickets/${Number(form.get("id"))}/fix`, { method: "POST" });
    if (!res.ok) return (await res.json()).detail ?? "Request failed";
  } catch {
    return "Could not reach the backend";
  }
  refresh();
  return "";
}
