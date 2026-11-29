"use client";
import { useEffect, useState } from "react";

export function DemoSession() {
  const [state, setState] = useState<"starting" | "ready" | "blocked">("starting");
  useEffect(() => {
    let active = true;
    fetch("/api/v1/demo/sessions", { method: "POST", headers: { Origin: window.location.origin }, credentials: "include" })
      .then(async response => { if (!response.ok) throw new Error("DEMO_SESSION_UNAVAILABLE"); return response.json(); })
      .then(() => { if (active) setState("ready"); })
      .catch(() => { if (active) setState("blocked"); });
    return () => { active = false; };
  }, []);
  if (state === "starting") return <p className="demo-session" role="status">Starting an isolated synthetic session…</p>;
  if (state === "blocked") return <p className="demo-session demo-session-error" role="alert">Synthetic session could not start. Reload to retry; no private data was accessed.</p>;
  return <p className="demo-session demo-session-ready" role="status">Synthetic session ready · isolated fixture · no live model call</p>;
}
