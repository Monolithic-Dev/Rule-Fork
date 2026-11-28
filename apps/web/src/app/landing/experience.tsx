"use client";

import { useEffect, useRef } from "react";

export function Experience() {
  const group = useRef<HTMLFieldSetElement>(null);

  useEffect(() => {
    const saved = localStorage.getItem("rulefork-theme");
    if (saved === "light" || saved === "dark") {
      document.documentElement.dataset.theme = saved;
      const selected = group.current?.querySelector<HTMLInputElement>(`input[value="${saved}"]`);
      if (selected) selected.checked = true;
    }
    if (!("IntersectionObserver" in window)) return;
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("section-arrived");
        observer.unobserve(entry.target);
      }
    }, { threshold: 0.15 });
    document.querySelectorAll(".landing-section, .trust-section, .landing-final").forEach((section) => observer.observe(section));
    return () => observer.disconnect();
  }, []);

  return (
    <fieldset ref={group} className="theme-switch" aria-label="Color theme">
      {Object.entries({ light: "sun", dark: "moon", system: "monitor" }).map(([mode, icon]) => (
        <label key={mode} title={mode + " mode"}>
          <input type="radio" name="theme" aria-label={mode + " mode"} value={mode} defaultChecked={mode === "system"} onChange={() => {
            document.documentElement.dataset.theme = mode;
            localStorage.setItem("rulefork-theme", mode);
          }} />
          <i aria-hidden="true" style={{ maskImage: `url(/lucide/${icon}.svg)` }} />
        </label>
      ))}
    </fieldset>
  );
}
