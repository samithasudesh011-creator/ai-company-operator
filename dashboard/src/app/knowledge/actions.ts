"use server";

import { refresh } from "next/cache";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function expire(_prev: string, form: FormData): Promise<string> {
  try {
    const res = await fetch(`${API_URL}/memories/${Number(form.get("id"))}/expire`, {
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
