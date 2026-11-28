"use client";

import { useEffect, useRef } from "react";

export function Experience() {
  const themeSelect = useRef<HTMLSelectElement>(null);

  useEffect(() => {
    const saved = localStorage.getItem("rulefork-theme");
    if (saved === "light" || saved === "dark") {
      document.documentElement.dataset.theme = saved;
      if (themeSelect.current) themeSelect.current.value = saved;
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
    <select ref={themeSelect} aria-label="Color theme" defaultValue="system" onChange={(event) => {
      const value = event.currentTarget.value;
      document.documentElement.dataset.theme = value;
      localStorage.setItem("rulefork-theme", value);
    }}>
      <option value="system">System</option>
      <option value="light">Light</option>
      <option value="dark">Dark</option>
    </select>
  );
}
