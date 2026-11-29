"use client";
import { useState } from "react";
import { createClient } from "../../lib/supabase/browser";
export default function AccountActions(){const [busy,setBusy]=useState(false);async function signOut(){setBusy(true);await createClient().auth.signOut();window.location.assign("/");}return <button onClick={signOut} disabled={busy} style={{marginTop:18,width:"100%",padding:10,border:"1px solid #ffffff1f",borderRadius:8,background:"transparent",color:"#aebad0",cursor:busy?"wait":"pointer"}}>{busy?"Signing out…":"Sign out"}</button>}
