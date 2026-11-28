import Link from "next/link";
import "./landing.css";
import "./experience.css";
import { Experience } from "./experience";
import { PolicyStage } from "./policy-stage";

export default function Landing() {
  return <main className="landing-page">
    <nav className="landing-nav"><Link className="landing-brand" href="/"><svg width="25" height="25" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 4v16m0-8h7l7-8m-7 8 7 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg> RuleFork</Link><div className="landing-links"><a href="#how-it-works">How it works</a><a href="#trust">Trust</a><Link href="/demo">Try demo</Link></div><Experience /><a href="#account">Account access</a></nav>
    <section className="launch">
      <div className="launch-intro">
        <p>RuleFork / Decision Release Lab</p>
        <h1>One policy.<br/><em>Two outcomes.</em></h1>
        <p>A return is requested 17 days after delivery and 10 days after activation. Which date starts the 14-day window?</p>
        <Link className="launch-link" href="/demo">Try interactive demo <span aria-hidden="true">↗</span></Link>
      </div>
      <PolicyStage />
    </section>
    <section className="landing-section" id="how-it-works">
      <h2>Follow a decision back to its source.</h2>
      <div className="story-grid">
        {[
          ["M5 4v16m0-8h6l7-7m-7 7 7 7", "Interpret the clause", "Compare the delivery and activation readings of the same return window."],
          ["M4 12l5 5L20 6M4 21h16", "Check the evidence", "Inspect the dates and independently checked outcomes for each disputed case."],
          ["M4 4h16v12H9l-5 4zM8 8h8M8 12h5", "Ask the reviewer", "See which clarification has the greatest guaranteed reduction in weighted disagreement."],
        ].map(([path, title, detail]) => (
          <div key={title}>
            <svg aria-hidden="true" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d={path}/></svg>
            <h3>{title}</h3><p>{detail}</p>
          </div>
        ))}
      </div>
    </section>
    <section className="trust-section" id="trust"><div><p className="eyebrow">WHY RULEFORK</p><h2>AI proposes. Evidence verifies. People approve.</h2></div><p>RuleFork keeps interpretation, deterministic evaluation, human clarification, and release control distinct. Missing information stays UNKNOWN. Synthetic previews are labelled. Approval remains an authorized human action.</p></section>
    <section className="landing-final"><p className="eyebrow">SEE THE DIFFERENCE</p><h2>Make policy ambiguity visible before it becomes customer impact.</h2><Link className="landing-cta" href="/demo">Explore the seeded demonstration <span>→</span></Link></section>
    <footer className="landing-footer"><span>RuleFork · Decision Release Lab</span><Link href="/demo">Try the synthetic demo</Link></footer>
    <section className="landing-section account-section" id="account">
      <h2>Account access</h2>
      <p>Sign-in and registration are unavailable in this build. Explore the synthetic policy workspace without an account.</p>
      <Link className="landing-cta" href="/demo">Open the demo</Link>
    </section>
  </main>;
}
