"use client";

import { useState } from "react";
import type { components } from "../../lib/dev-openapi";

export function CaseReview({ witnesses }: { witnesses: components["schemas"]["Preview"]["witnesses"] }) {
  const [selected, setSelected] = useState(0);
  const witness = witnesses[selected];
  if (!witness) return <p>No counterexamples in this replay.</p>;
  return <>
    <div className="lab-picker" role="group" aria-label="Select a case">
      {witnesses.map((w, index) => <button key={w.case_id} aria-pressed={index === selected} onClick={() => setSelected(index)}>{w.case_id}</button>)}
    </div>
    <div aria-live="polite">
      <p>{witness.verified ? "Independently verified" : "Verification pending"} · {witness.case_id}</p>
      <dl>{Object.entries(witness.facts).map(([key, value]) => <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{String(value ?? "Unknown")}</dd></div>)}</dl>
      <div className="lab-columns outcomes">
        <div>Window from delivery<strong>{witness.outcomes.h_delivery}</strong></div>
        <div>Window from activation<strong>{witness.outcomes.h_activation}</strong></div>
      </div>
    </div>
  </>;
}
