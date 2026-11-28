import Link from "next/link";
import "./landing.css";
import "./experience.css";
import { Experience } from "./experience";

export default function Landing() {
  return <main className="landing-page">
    <nav className="landing-nav"><Link className="landing-brand" href="/"><svg width="25" height="25" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 4v16m0-8h7l7-8m-7 8 7 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg> RuleFork</Link><div className="landing-links"><a href="#how-it-works">How it works</a><a href="#trust">Trust</a><Link href="/demo">Try demo</Link></div><Experience /><a href="#account">Account access</a></nav>
    <section className="landing-hero"><div className="hero-copy"><p className="eyebrow">DECISION RELEASE LAB</p><h1>Test your policies before they make decisions.</h1><p>RuleFork discovers conflicting interpretations in business policies, measures their real-world consequences, and helps teams release verified decision contracts.</p><div className="hero-actions"><Link className="landing-cta" href="/demo">Try interactive demo <span>→</span></Link><a className="text-link" href="#how-it-works">See how it works</a></div><p className="hero-note"><span className="signal" /> Synthetic demo · no customer data · review-only</p></div><div className="fork-visual" aria-label="Illustration of one policy branching into two interpretations and converging into a verified rule"><div className="visual-label">POLICY CLAUSE</div><div className="visual-policy">Returns allowed within 14 days of delivery or activation.</div><div className="branch branch-a"><span>Interpretation A</span><b>Delivery anchor</b><i>DENY</i></div><div className="branch branch-b"><span>Interpretation B</span><b>Activation anchor</b><i>ALLOW</i></div><div className="case-node"><small>CASE R03</small><strong>17 days since delivery<br />10 days since activation</strong></div><div className="verified-node"><span>✓</span><div><small>SUGGESTED CLARIFICATION</small><strong>Which event starts the window?</strong></div></div></div></section>
    <section className="proof-strip"><span>Built for decisions that need evidence</span><b>01 / Discover</b><b>02 / Verify</b><b>03 / Clarify</b><b>04 / Release</b></section>
    <section className="landing-section" id="how-it-works"><p className="eyebrow">THE PROBLEM</p><h2>Policies sound precise until two people apply them.</h2><div className="story-grid"><div><span className="story-number">01</span><h3>Find the fork</h3><p>Model proposals surface plausible interpretations without making the decision itself.</p></div><div><span className="story-number">02</span><h3>Prove the impact</h3><p>Independent evaluation checks concrete cases and keeps uncertainty explicit.</p></div><div><span className="story-number">03</span><h3>Resolve with confidence</h3><p>Teams answer the highest-value clarification before approving a version.</p></div></div></section>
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
