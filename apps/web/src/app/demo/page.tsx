import { Brand } from "../brand";
import Link from "next/link";
import { Experience } from "../landing/experience";
import { CaseReview } from "./case-review";
import { DemoSession } from "./demo-session";
import "../landing/experience.css";
import "./lab.css";
import type { components } from "../../lib/dev-openapi";
import { request } from "undici";

type Preview = components["schemas"]["Preview"];
export const dynamic = "force-dynamic";

async function loadPreview(): Promise<Preview> {
  const base = process.env.RULEFORK_API_BASE_URL ?? "http://127.0.0.1:8000";
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(base) && base !== "http://api:8000") throw new Error("Local API address is invalid");
  const response = await request(`${base}/api/v1/dev/fixture-preview`, { method: "GET", headersTimeout: 5000, bodyTimeout: 5000, maxRedirections: 0 });
  if (response.statusCode !== 200) throw new Error("Local fixture API is unavailable");
  return response.body.json() as Promise<Preview>;
}

export default async function Demo() {
  let preview: Preview;
  try {
    preview = await loadPreview();
  } catch {
    return <main className="lab"><article><Link href="/">RuleFork</Link><h1>Demo unavailable</h1><p>The local fixture API is unavailable. Enable synthetic preview and reload.</p></article></main>;
  }

  const { impact, coverage } = preview;
  return (
    <main className="lab" id="overview">
      <article>
        <header><Brand /><span>Decision Release Lab</span><Experience /></header>
        <p className="lab-label">Seeded preview</p><DemoSession />
        <h1>Returns policy review</h1>
        <blockquote>{preview.source_quote}</blockquote>
        <section id="witnesses">
          <h2>Compare a case</h2>
          <CaseReview witnesses={preview.witnesses} />
        </section>
        <div className="lab-columns">
          <section>
            <h2>Replay scope</h2>
            <p>{impact.D} weighted units disagree out of {impact.total_weight} total. Unknown weight is {impact.U}.</p>
            <p>{coverage.tested_count} synthetic cases tested. Feasible search {coverage.feasible_search_complete ? "complete" : "incomplete"}.</p>
          </section>
          <section id="questions">
            <h2>Clarification</h2>
            {preview.questions.map(q => <div key={q.key}><strong>{q.text}</strong><p>Guaranteed reduction per effort: {q.score_numerator}/{q.score_denominator}. Worst remaining disagreement: {q.worst_remaining}.</p></div>)}
          </section>
        </div>
        <details id="approval" open><summary>Release blockers</summary><p>Read-only synthetic fixture</p><ul>{preview.approval_blockers.map(b => <li key={b}>{b.replaceAll("_", " ")}</li>)}</ul></details>
      </article>
    </main>
  );
}
