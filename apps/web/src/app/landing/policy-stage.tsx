"use client";

import { useState } from "react";
import "./stage.css";

const paths = Array.from({ length: 48 }, (_, index) => {
  const t = index / 47;
  return [-1, 1].map(direction =>
    `M -20 ${118 + t * 65} C 100 ${115 + t * 80}, 165 ${230 - t * 190}, 245 ${150 + direction * (24 + t * 25)} S 390 ${150 + direction * (140 - t * 34)}, 530 ${150 + direction * (78 + t * 40)}`
  );
});

export function PolicyStage() {
  const [delivery, setDelivery] = useState(true);
  return (
    <figure className="policy-stage">
      <figcaption>Return window <small>Illustrative case · R03</small></figcaption>
      <svg viewBox="0 0 510 300" aria-hidden="true">
        <defs>
          <linearGradient id="spectrum"><stop stopColor="#70eed7"/><stop offset=".5" stopColor="#ae98ff"/><stop offset="1" stopColor="#ffb78d"/></linearGradient>
        </defs>
        {paths.map(([upper, lower], i) => <g key={i} fill="none" stroke="url(#spectrum)" strokeWidth="1.2">
          <path d={upper} opacity={delivery ? .95 : .17}/>
          <path d={lower} opacity={delivery ? .17 : .95}/>
        </g>)}
      </svg>
      <div className="stage-controls" role="group" aria-label="Return window starts at">
        <button aria-pressed={delivery} onClick={() => setDelivery(true)}>Delivery</button>
        <button aria-pressed={!delivery} onClick={() => setDelivery(false)}>Activation</button>
      </div>
      <output aria-live="polite">{delivery ? "Deny · 3 days outside the window" : "Allow · 4 days inside the window"}</output>
    </figure>
  );
}
