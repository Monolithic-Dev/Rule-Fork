# RuleFork — Premium Product Experience and Design System

## 1. Design objective

Make RuleFork feel like a focused decision-intelligence product, not a generic AI dashboard and not a school-project CRUD interface.

The supplied screenshots show a promising visual direction:
- forest-green and warm-cream palette;
- editorial display typography;
- distinctive branching-wave visualization;
- concise product statement: “One policy. Two outcomes.”

Keep that identity. The problem is not that the concept is wrong; the implementation is inconsistent and the product screens are incomplete.

Do not revert to a generic navy/purple AI template.

## 2. Product principles

1. **Clarity before decoration:** the user must understand the policy, competing interpretations and impact.
2. **Evidence before confidence:** show outcomes, witnesses, coverage and unknowns rather than invented AI scores.
3. **Human control:** approval is a deliberate, hash-bound action.
4. **Honest states:** demo, blocked, incomplete, running and verified must be visually distinct.
5. **Progressive disclosure:** plain-language evidence first; raw JSON/AST only in advanced details.
6. **Consistent system:** every route uses the same typography, spacing, surfaces, form primitives and status language.

## 3. Brand direction

### Palette proposal

Treat these as initial tokens; inspect existing assets and refine them through browser screenshots.

| Token | Suggested value | Use |
|---|---|---|
| `--rf-forest-950` | `#0B1E18` | Deep dark background |
| `--rf-forest-900` | `#10271F` | Dark app surface |
| `--rf-forest-800` | `#173A2E` | Elevated dark surface |
| `--rf-forest-700` | `#1D5943` | Primary action |
| `--rf-forest-600` | `#287454` | Hover/active |
| `--rf-cream-50` | `#FAF9F3` | Main light background |
| `--rf-cream-100` | `#F2F0E6` | Alternate surface |
| `--rf-ink` | `#172A22` | Light theme text |
| `--rf-muted` | `#586B61` | Secondary text |
| `--rf-border` | `#CCD4CB` | Light borders |
| `--rf-teal` | `#74D7C8` | Branch accent |
| `--rf-lilac` | `#B7A1F3` | Secondary branch |
| `--rf-coral` | `#F0A58E` | Final branch/attention |
| `--rf-success` | `#247B55` | Verified/allow |
| `--rf-warning` | `#9A6418` | Unknown/review |
| `--rf-danger` | `#B44343` | Deny/error |

Do not use these raw values ad hoc inside components. Create semantic theme tokens and map them to the palette.

### Typography

Use two families:
- Display: a restrained editorial serif such as Instrument Serif or Newsreader.
- UI/body: Geist or Inter.

Use the exact fonts available and licensed in the repository. Prefer `next/font` or locally bundled assets to avoid runtime font loading failures. Keep one UI family and one display family; do not mix several decorative fonts.

Suggested hierarchy:
- Hero: clamp(3.5rem, 6vw, 6.5rem), line-height 0.92–1.0.
- Section heading: clamp(2.2rem, 4vw, 3.5rem).
- Workspace page title: 28–36px.
- Panel title: 18–22px.
- Body: 15–17px.
- Supporting text: 13–14px.
- Dense table metadata: not below 12px except non-essential labels.

### Logo and wordmark

- Separate the mark tile from the wordmark.
- Ensure light-theme wordmark has sufficient contrast.
- Do not put dark text inside a dark button.
- Use the same SVG asset in header, auth and app shell.
- Define clear minimum mark size and clear space.
- Provide accessible text alternative.

## 4. Design system implementation

Inspect existing components before adding libraries.

Recommended foundation:
- Existing Tailwind setup.
- Existing Radix/shadcn primitives if already installed.
- Lucide icons for consistent line icons.
- Existing Motion/Framer Motion dependency if present.
- React Flow only for a real, interactive, data-backed decision graph.
- Recharts only for meaningful measured metrics.

Do not install multiple overlapping UI kits. Do not copy unlicensed paid components. Keep a third-party asset/license register.

Create reusable:
- Button variants (primary, secondary, outline, ghost, destructive).
- Text/input/select/textarea.
- Form field with label/help/error.
- Dialog, drawer, dropdown and popover.
- Toast/inline feedback.
- Tabs and segmented control.
- Status badge.
- Data table.
- Empty state.
- Loading skeleton.
- Error boundary.
- Breadcrumb.
- Sidebar/navigation.
- Theme switcher.
- Command palette only if it improves actual navigation.

Every interactive component needs focus, hover, active, disabled, loading and error states as applicable.

## 5. Public site information architecture

Recommended routes, adapted to the current App Router rather than blindly renamed:

```text
/
  marketing landing
/demo
  isolated synthetic demonstration
/sign-in
/sign-up
/auth/callback
/forgot-password
/reset-password
/app
  authenticated project dashboard
/app/projects/new
/app/projects/[projectId]
/app/projects/[projectId]/sources
/app/projects/[projectId]/analysis
/app/projects/[projectId]/evidence
/app/projects/[projectId]/clarifications
/app/projects/[projectId]/versions
/app/projects/[projectId]/releases
/app/settings/profile
/app/settings/preferences
```

Do not expose a route that has no implementation. Reuse existing route conventions where possible.

## 6. Landing page

### Header

- RuleFork mark and wordmark.
- Product/How it works.
- Use cases.
- Trust.
- Try demo.
- Theme switcher.
- Sign in.
- Primary Get started CTA.

Use one consistent max-width container. On mobile, collapse navigation into a keyboard-accessible menu.

### Hero

Keep:
**One policy. Two outcomes.**

Supporting message:
“RuleFork reveals when reasonable interpretations of a business policy produce different decisions—before those differences affect customers.”

The branching visualization should:
- be responsive;
- use actual demo data or clearly labelled illustrative data;
- animate branch formation subtly;
- expose a keyboard-operable toggle or equivalent;
- update the visible outcome when the interpretation changes;
- have a reduced-motion fallback;
- never imply a live AI call when showing a fixed illustration.

Primary CTA: “Try the interactive demo”.  
Secondary CTA: “Create a workspace”.

### Below the fold

Build a coherent narrative:
1. Problem: policy ambiguity creates inconsistent outcomes.
2. Interactive comparison: same case, different interpretation.
3. How RuleFork works: interpret → replay → verify → clarify → approve.
4. Evidence: witness, D/U/W, coverage and completeness.
5. Trust model: AI proposes, deterministic evaluator verifies, human approves.
6. Use cases: returns/refunds, subscription entitlements, approvals, support policy and agent guardrails.
7. Final CTA.
8. Proper footer.

Do not invent customer logos, testimonials, adoption numbers, certifications, benchmark results or integrations.

### Spacing and layout

- Consistent max-width container around 1160–1280px, tuned to current design.
- Consistent 8px spacing scale.
- Section padding responsive to viewport.
- No giant blank bands caused by fixed heights.
- Use grid/flex with `min-width: 0`.
- Footer content wraps instead of clipping.
- Keep decorative backgrounds behind content, not over it.

## 7. Authentication experience

Dedicated pages, not a form embedded in the landing page.

### Sign up

Fields:
- Name/display name if supported.
- Work email.
- Password.
- Confirm password only if the existing flow needs it.
- Terms/privacy consent only if real policy pages exist.

States:
- Idle.
- Validating.
- Submitting.
- Confirmation required.
- Success.
- Error.
- Configuration unavailable.

### Sign in

- Email.
- Password.
- Show/hide password.
- Forgot password.
- Submit.
- Link to sign up.
- Session-expired state.

### Screenshot-specific fix

When Supabase browser configuration is absent:
- Disable the submit action.
- Show a development-only setup message naming missing variables, not their values.
- Do not pretend a request was sent.
- Do not show a fake success.
- Once configured, remove the configuration banner and show real Supabase errors in accessible form feedback.

### Callback and recovery

- Handle PKCE callback and code exchange.
- Validate callback errors.
- Do not accept open redirect URLs.
- Reset password only with a valid recovery session.
- Test email confirmation on the actual configured project.

## 8. Authenticated app shell

Use a stable application shell:
- Left sidebar, approximately 232–256px on desktop.
- Workspace/project switcher.
- Main navigation.
- User profile/avatar menu.
- Theme control.
- Main content area with breadcrumbs and page actions.
- Mobile drawer/navigation.

The shell must not introduce horizontal overflow. At narrower widths, collapse navigation intentionally.

### Navigation

- Overview
- Projects
- Recent analyses
- Evidence
- Clarifications
- Releases/versions
- Benchmarks (only if real benchmark data exists)
- Settings

Do not show disabled placeholder destinations as if they are functional.

## 9. Dashboard and onboarding

Dashboard should show:
- Recent projects.
- Recent analyses and actual status.
- Pending clarifications.
- Releases/versions.
- Clear “Create project” action.
- “Explore synthetic demo” action.

First-run onboarding:
1. Create project.
2. Add policy source.
3. Import or define typed cases.
4. Review redaction/provider notice.
5. Run analysis.
6. Review evidence.

Do not make users configure internal model schemas before they understand the product.

## 10. Policy and case ingestion

Policy editor:
- readable source text;
- source version label;
- save state;
- redaction acknowledgement;
- clear source hash/provenance in advanced details.

CSV workflow:
- drag/drop and browse;
- file type/size limits from backend;
- preview rows;
- map columns to typed fields;
- choose/confirm field types;
- show missing/invalid values;
- row-level error report;
- explicit import confirmation;
- import summary.

Never silently coerce malformed values.

## 11. Decision workspace

This is the core product, not a generic KPI dashboard.

### Top area
- Project and policy title.
- Current immutable version.
- Analysis state.
- Coverage/completeness indicator.
- Primary next action.

### Policy and candidate interpretations
- Original policy clause.
- Candidate A/B in plain language.
- Source-linked evidence.
- Structured rule representation in expandable technical view.

### Impact summary
- Definite weighted disagreement `D`.
- Unknown impact `U`.
- Total weight `W`.
- Cases evaluated.
- Verified witnesses.
- Search completeness and coverage.

Each metric has a tooltip/definition and denominator. Do not show a made-up “health score”.

### Evidence matrix
Render typed fields as readable columns. Provide:
- filter/search/sort;
- status labels;
- witness verification state;
- source references;
- detail drawer;
- optional raw JSON panel.

### Clarification
Show ranked questions, guaranteed minimax reduction, effort and affected interpretations. Make the selected answer explicit and confirm before creating an immutable successor.

### Release
Show exact candidate/version/evidence hashes, blockers, acknowledgements and human approver. The button is enabled only when server-provided eligibility allows it; API still enforces eligibility.

## 12. Profile and preferences

Implement only what is useful and supported:
- Display name.
- Email from Auth identity.
- Avatar or initials.
- Theme: system/light/dark.
- Reduced motion.
- Comfortable/compact density.
- Sign out.

Persist preferences using existing principal/profile structures. If no preferences table exists, add one migration with FK to the authenticated principal and owner-scoped API. Never store passwords or authorization privileges in user-editable profile metadata.

## 13. Motion and micro-interactions

Use one existing motion system. If none exists, select one small compatible library after checking package versions.

Marketing:
- gentle hero entrance;
- branching wave movement;
- section reveal;
- workflow progression;
- subtle hover transitions.

App:
- short drawer/tab transitions;
- skeletons;
- evidence detail expansion;
- status changes;
- toast and dialog transitions.

Rules:
- no scroll hijacking;
- no continuous CPU-heavy animation;
- no animation required to understand the workflow;
- honor `prefers-reduced-motion`;
- keep interaction latency low.

## 14. Responsive and accessibility requirements

Test at:
- 1920×1080;
- 1440×900;
- 1280×800;
- 1024×768;
- 768×1024;
- 390×844.

Target WCAG 2.2 AA:
- text contrast;
- focus visibility;
- keyboard navigation;
- labels and error associations;
- dialog focus management;
- screen-reader announcements;
- reduced motion;
- zoom/reflow;
- semantic headings;
- accessible chart/table alternatives.

No horizontal page overflow at supported widths.

## 15. Visual QA gate

Use Playwright/browser screenshots and iterate.

Capture:
- landing light/dark;
- sign-up;
- sign-in;
- dashboard;
- policy editor;
- CSV mapping;
- job running;
- evidence;
- clarification;
- release blocker;
- successful export;
- profile/settings;
- mobile landing and workspace.

Review actual alignment, text wrapping, button placement, icon consistency, contrast, empty states, loading states and error states.

Do not mark visual work done from code review alone.

## 16. UI definition of done

- [ ] Current forest-green/cream identity is coherent across all routes.
- [ ] Logo/wordmark contrast is correct in both themes.
- [ ] CTA contrast is correct.
- [ ] Header and footer align to the same container.
- [ ] Landing page has a complete product story.
- [ ] Demo is visibly synthetic and interactive.
- [ ] Auth pages work and match the brand.
- [ ] Missing configuration cannot masquerade as a working form.
- [ ] Private workspace is readable and task-focused.
- [ ] Every visible button has a real action.
- [ ] Evidence is understandable without raw JSON.
- [ ] Clarification and release controls are connected to APIs.
- [ ] Profile/preferences persist.
- [ ] Mobile navigation and forms work.
- [ ] Reduced motion and keyboard navigation work.
- [ ] Screenshots have been reviewed at all required sizes.
