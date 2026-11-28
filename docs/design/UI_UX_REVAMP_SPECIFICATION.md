# RuleFork UI/UX Revamp Specification

## Current UI audit

The existing implementation is a synthetic fixture workspace only. It has useful evidence data and safe review-only guardrails, but it opens directly into an internal-looking screen, exposes raw facts, has no public product narrative, and lacks a coherent route hierarchy. The redesign must retain the fixture contract while separating marketing, demo, and authenticated-workspace concerns.

## Research references

Design review references: [Linear](https://linear.app/), [Stripe](https://stripe.com/), [Vercel](https://vercel.com/), [Attio](https://attio.com/), [Fey](https://www.fey.com/), [Raycast](https://www.raycast.com/), [Mobbin](https://www.mobbin.com/), [Land-book](https://land-book.com/), and [Awwwards](https://www.awwwards.com/). Applied patterns are restrained typography, strong editorial hierarchy, generous composition, explicit product proof, clear states, and responsive navigation—not copied brand identities.

## Visual direction

RuleFork uses a precision-editorial system: near-black ink for product surfaces, warm off-white marketing surfaces, indigo as the action accent, and semantic green/amber/red states. Body text is readable at 14–16px; identifiers use a mono face. Surfaces are layered by contrast and spacing rather than glow or excessive gradients.

## Information architecture

`/` is the public product story. `/demo` is the isolated seeded return-policy demonstration. Future authenticated routes remain gated and are not implied by public content. Existing API paths and review-only behavior remain unchanged.

## Screen specifications

- **Landing:** product explanation, animated fork illustration, proof-oriented demo CTA, workflow, trust boundary, and honest limitations.
- **Demo:** current decision workspace with evidence, coverage, clarification, and release controls.
- **Workspace (future):** project switcher, breadcrumb, policy version, analysis, evidence, clarification, versions, releases, and settings.
- **Auth (future):** only after a verified auth integration exists; no simulated login.

## Component inventory

Brand mark, responsive navigation, decision-fork diagram, product preview, workflow timeline, trust callout, semantic status badge, evidence table, clarification card, release gate, empty/error/loading states, and accessible theme controls.

## Motion and responsive behavior

Marketing uses short opacity/transform reveals and an animated SVG branch. Workspace motion is functional only. `prefers-reduced-motion` disables non-essential animation. Layout breakpoints are 1200, 900, 720 and 480px; no fixed viewport widths or overflow suppression.

## Accessibility

WCAG 2.2 AA targets: visible focus rings, semantic landmarks, keyboard navigation, labelled controls, readable contrast, reduced motion, and text alternatives for the decision diagram. Raw JSON remains an optional developer view, never the primary evidence presentation.

## Implementation and acceptance criteria

1. Add the public landing route without weakening API/auth boundaries.
2. Preserve the seeded demo at `/demo` and existing evidence semantics.
3. Use shared tokens and responsive layout primitives.
4. Run lint, typecheck, unit, build, Playwright and visual checks at desktop/mobile sizes.
5. Record screenshots and actual limitations; do not claim unsupported auth, benchmarks, or approvals.
