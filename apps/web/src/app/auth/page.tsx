import { redirect } from "next/navigation";
import { createClient } from "../../lib/supabase/server";
import AuthForm from "./form";

export default async function AuthPage() {
  try { const { data } = await (await createClient()).auth.getUser(); if (data.user) redirect("/app"); } catch { /* configuration errors are rendered by the form */ }
  return <AuthForm mode="sign-in" />;
}
