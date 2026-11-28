import Link from "next/link";
import { redirect } from "next/navigation";
import { createClient } from "../../lib/supabase/server";

export default async function AppPage() {
  const { data } = await (await createClient()).auth.getUser();
  if (!data.user) redirect("/auth");
  return <main style={{minHeight:"100vh",padding:"48px",background:"#080f1c",color:"#eef3ff"}}><p style={{color:"#7e8eaa",letterSpacing:".14em",fontSize:11}}>RULEFORK / PRIVATE WORKSPACE</p><h1>Decision workspace</h1><p style={{color:"#9eacc6"}}>Signed in as {data.user.email}. Your private projects and verified releases will appear here.</p><Link href="/demo" style={{color:"#9bb8ff"}}>Explore the synthetic demo →</Link></main>;
}
