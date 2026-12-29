"use server";

import { refresh } from "next/cache";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function sendComplaint(_prev: string, form: FormData): Promise<string> {
  try {
    const res = await fetch(`${API_URL}/complaints`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: "demo@example.com", message: form.get("message") }),
    });
    if (!res.ok) return "Could not send. Write at least 3 characters.";
  } catch {
    return "Could not reach the backend";
  }
  refresh();
  return "Sent. The agents are working on it. Open the Operations Board in a few seconds.";
}
