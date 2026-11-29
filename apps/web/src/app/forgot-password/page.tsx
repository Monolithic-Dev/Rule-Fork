"use client";
import Link from "next/link";
import { FormEvent, useState } from "react";
import { createClient } from "../../lib/supabase/browser";
import "../auth/form.css";

export default function ForgotPassword() {
  const [email,setEmail]=useState(""); const [busy,setBusy]=useState(false); const [message,setMessage]=useState(""); const [error,setError]=useState("");
  async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError("");setMessage("");try{const result=await createClient().auth.resetPasswordForEmail(email,{redirectTo:`${window.location.origin}/reset-password`});if(result.error)throw result.error;setMessage("If an account exists for that email, a recovery link has been sent.");}catch(err){setError(err instanceof Error?err.message:"Recovery request failed");}finally{setBusy(false);}}
  return <main className="auth-shell"><section className="auth-card"><Link className="auth-back" href="/auth">← Back to sign in</Link><h1>Reset your password</h1><p>We’ll send a secure recovery link if the account exists.</p><form onSubmit={submit}><label className="auth-label">Work email<input required type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)}/></label>{error&&<div className="auth-error" role="alert">{error}</div>}{message&&<div className="auth-success" role="status">{message}</div>}<button className="auth-submit" disabled={busy}>{busy?"Sending…":"Send recovery link"}</button></form></section></main>;
}
