import Link from "next/link";
import { redirect } from "next/navigation";
import { createClient } from "../../lib/supabase/server";
import Workspace from "./workspace";
import AccountActions from "./account-actions";
import "./app.css";

export default async function AppPage() {
  const { data } = await (await createClient()).auth.getUser();
  if (!data.user) redirect("/auth");
  return <main className="private-shell"><aside className="private-sidebar"><Link href="/" className="private-brand"><span className="private-mark">RF</span>RuleFork</Link><nav className="private-nav" aria-label="Workspace"><Link href="/app" aria-current="true">Workspace</Link><Link href="/demo">Synthetic demo</Link><Link href="/">Documentation</Link></nav><p className="private-footer">Signed in as<br/><strong>{data.user.email ?? "account"}</strong></p><AccountActions /></aside><section className="private-main"><p className="private-kicker">PRIVATE DECISION RELEASE LAB</p><div className="private-toolbar"><div><h1>Decision workspace</h1><p className="private-lede">Turn a policy into an auditable decision contract with bounded evidence, explicit uncertainty, and a reviewable release trail.</p></div><span className="private-pill">AUTHENTICATED</span></div><div className="private-panel"><Workspace email={data.user.email ?? "account"}/></div><p className="private-footer">Need a safe preview? <Link href="/demo">Explore the synthetic demo →</Link></p></section></main>;
}
