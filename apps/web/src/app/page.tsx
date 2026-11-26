import type { components } from "../lib/dev-openapi";
import { request } from "undici";

type Preview = components["schemas"]["Preview"];

export const dynamic = "force-dynamic";

async function loadPreview(): Promise<Preview> {
  const base = process.env.RULEFORK_API_BASE_URL ?? "http://127.0.0.1:8000";
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(base) && base !== "http://api:8000") throw new Error("Local API address is invalid");
  const response = await request(`${base}/api/v1/dev/fixture-preview`, {
    method: "GET",
    headersTimeout: 5000,
    bodyTimeout: 5000,
    maxRedirections: 0,
  });
  if (response.statusCode !== 200) throw new Error("Local fixture API is unavailable");
  return response.body.json() as Promise<Preview>;
}

export default async function Home() {
  let preview: Preview;
  try { preview = await loadPreview(); }
  catch { return <main><h1>RuleFork local reasoning preview</h1><p role="alert">The local fixture API is unavailable. Start the backend with RULEFORK_DEV_SLICE_ENABLED=true and reload.</p></main>; }
  return <main>
    <h1 className="text-3xl font-bold">RuleFork decision release lab</h1>
    <p className="banner mt-4"><strong>Synthetic seeded preview.</strong> This is case replay only. No real model call, full search, approval, or customer decision.</p>
    <section className="card"><h2 className="text-xl font-bold">Source clause</h2><blockquote>{preview.source_quote}</blockquote></section>
    <section className="card"><h2 className="text-xl font-bold">Measured on the synthetic fixture</h2>
      <p>{preview.impact.row_count} rows, total weight {preview.impact.total_weight}. Definite disagreement weight {preview.impact.D}; unknown weight {preview.impact.U}.</p>
      <p>Scope: {preview.coverage.scope}; {preview.coverage.tested_count} cases tested. Feasible search complete: {String(preview.coverage.feasible_search_complete)}.</p></section>
    <section className="card"><h2 className="text-xl font-bold">Independently checked witnesses</h2>
      <div className="overflow-x-auto"><table><thead><tr><th>Case</th><th>Facts</th><th>Delivery</th><th>Activation</th><th>Check</th></tr></thead><tbody>
      {preview.witnesses.map(w => <tr key={w.case_id}><td>{w.case_id}</td><td>{JSON.stringify(w.facts)}</td><td>{w.outcomes.h_delivery}</td><td>{w.outcomes.h_activation}</td><td>{w.verified ? "Verified" : "Unverified"}</td></tr>)}
      </tbody></table></div></section>
    <section className="card"><h2 className="text-xl font-bold">Clarification question</h2>{preview.questions.map(q => <p key={q.key}>{q.text} Guaranteed reduction per effort: {q.score_numerator}/{q.score_denominator}; worst remaining: {q.worst_remaining}.</p>)}</section>
    <section className="card"><h2 className="text-xl font-bold">Approval blockers</h2><ul className="list-disc pl-6">{preview.approval_blockers.map(b => <li key={b}>{b}</li>)}</ul></section>
  </main>;
}
