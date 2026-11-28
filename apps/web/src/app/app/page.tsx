import Link from "next/link";
import { redirect } from "next/navigation";
import { createClient } from "../../lib/supabase/server";
import Workspace from "./workspace";

export default async function AppPage() {
  const { data } = await (await createClient()).auth.getUser();
  if (!data.user) redirect("/auth");
  return <main style={{minHeight:"100vh",padding:"48px",background:"#080f1c",color:"#eef3ff"}}><p style={{color:"#7e8eaa",letterSpacing:".14em",fontSize:11}}>RULEFORK / PRIVATE WORKSPACE</p><h1>Decision workspace</h1><Workspace email={data.user.email ?? "account"}/><Link href="/demo" style={{display:"inline-block",marginTop:32,color:"#9bb8ff"}}>Explore the synthetic demo →</Link></main>;
}
