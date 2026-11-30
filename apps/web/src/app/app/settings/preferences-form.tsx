"use client";
import { FormEvent, useState } from "react";
import { createClient } from "../../../lib/supabase/browser";

type Theme = "system" | "light" | "dark";

export default function PreferencesForm({
  email,
  displayName: initial,
}: {
  email: string;
  displayName: string;
}) {
  const [displayName, setDisplayName] = useState(initial);
  const [theme, setTheme] = useState<Theme>(() => {
    if (typeof window === "undefined") return "system";
    try {
      const raw = localStorage.getItem("rulefork.preferences");
      if (raw) {
        const p = JSON.parse(raw);
        if (["system", "light", "dark"].includes(p.theme)) return p.theme;
      }
    } catch {
      /* defaults */
    }
    return "system";
  });
  const [motion, setMotion] = useState<boolean>(() => {
    if (typeof window === "undefined") return true;
    try {
      const raw = localStorage.getItem("rulefork.preferences");
      if (raw) {
        const p = JSON.parse(raw);
        if (typeof p.reducedMotion === "boolean") return !p.reducedMotion;
      }
    } catch {
      /* defaults */
    }
    return true;
  });
  const [density, setDensity] = useState<"comfortable" | "compact">(() => {
    if (typeof window === "undefined") return "comfortable";
    try {
      const raw = localStorage.getItem("rulefork.preferences");
      if (raw) {
        const p = JSON.parse(raw);
        if (["comfortable", "compact"].includes(p.density)) return p.density;
      }
    } catch {
      /* defaults */
    }
    return "comfortable";
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function saveLocal(
    nextTheme = theme,
    nextMotion = motion,
    nextDensity = density
  ) {
    if (typeof window === "undefined") return;
    localStorage.setItem(
      "rulefork.preferences",
      JSON.stringify({
        theme: nextTheme,
        reducedMotion: !nextMotion,
        density: nextDensity,
      })
    );
    document.documentElement.dataset.theme = nextTheme;
    document.documentElement.dataset.reducedMotion = String(!nextMotion);
    document.documentElement.dataset.density = nextDensity;
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMessage("");
    setError("");
    try {
      const name = displayName.trim();
      if (name.length > 60)
        throw new Error("Display name must be 60 characters or fewer.");
      const { error: updateError } = await createClient().auth.updateUser({
        data: { display_name: name },
      });
      if (updateError) throw updateError;
      saveLocal();
      setMessage("Preferences saved.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not save preferences"
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="settings-card" onSubmit={submit}>
      <label className="auth-label">
        Display name
        <input
          value={displayName}
          onChange={(e) => setDisplayName(e.target.value)}
          maxLength={60}
          placeholder="Your name"
        />
      </label>
      <label className="auth-label">
        Account email
        <input value={email} readOnly />
      </label>
      <label className="auth-label">
        Theme
        <select
          value={theme}
          onChange={(e) => {
            const value = e.target.value as Theme;
            setTheme(value);
            saveLocal(value, motion, density);
          }}
        >
          <option value="system">System</option>
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
      </label>
      <label className="settings-check">
        <input
          type="checkbox"
          checked={motion}
          onChange={(e) => {
            setMotion(e.target.checked);
            saveLocal(theme, e.target.checked, density);
          }}
        />{" "}
        Enable motion
      </label>
      <label className="auth-label">
        Interface density
        <select
          value={density}
          onChange={(e) => {
            const value = e.target.value as "comfortable" | "compact";
            setDensity(value);
            saveLocal(theme, motion, value);
          }}
        >
          <option value="comfortable">Comfortable</option>
          <option value="compact">Compact</option>
        </select>
      </label>
      {error && (
        <p className="auth-error" role="alert">
          {error}
        </p>
      )}
      {message && (
        <p className="auth-success" role="status">
          {message}
        </p>
      )}
      <button className="auth-submit" disabled={busy}>
        {busy ? "Saving…" : "Save preferences"}
      </button>
    </form>
  );
}
