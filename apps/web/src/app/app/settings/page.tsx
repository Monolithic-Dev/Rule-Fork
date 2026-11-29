import { redirect } from "next/navigation";
import { createClient } from "../../../lib/supabase/server";
import PreferencesForm from "./preferences-form";
import "../app.css";
import "./settings.css";

export default async function SettingsPage() {
  const { data } = await (await createClient()).auth.getUser();
  if (!data.user) redirect("/auth");
  return <main className="settings-shell"><a className="auth-back" href="/app">← Back to workspace</a><p className="private-kicker">ACCOUNT SETTINGS</p><h1>Profile & preferences</h1><p className="settings-lede">Control how RuleFork identifies you and how the workspace feels on this device.</p><PreferencesForm email={data.user.email ?? ""} displayName={typeof data.user.user_metadata?.display_name === "string" ? data.user.user_metadata.display_name : ""} /></main>;
}
