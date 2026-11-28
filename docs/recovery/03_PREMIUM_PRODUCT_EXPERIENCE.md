# R4 | Premium product experience and account personalization

**Predecessors:** real runtime and workflow from R1–R3. **Branch:** `feat/product-experience-final`. **Principle:** attractive interface must communicate real capabilities. No duplicate marketing-only application, no broad reskin before wiring.

## 1. Screenshot critique and direction

The cream/forest editorial direction and custom fork logo are a reasonable visual foundation; preserve them if coherent rather than rebrand again. Problems visible: headline wraps into three oversized lines while not explaining product category; unlabeled abstract wave does not show the reasoning loop; excessive whitespace and sparse feature section; navigation leads to an unavailable account section after the footer; demo resembles a document, not a working interactive decision workspace. The issue is partly design, primarily missing workflows. The screenshot does not establish actual CSS/root cause. Audit in browser and fix concrete layout and functional errors.

Use a refined enterprise product identity, e.g. warm off-white canvas, deep forest/ink surfaces, subtle cool lavender/cyan for branching, semantic green/amber/red for outcomes. Consistent tokens across light/dark themes, no contrast sacrifice. Prefer two type families: licensed Geist/Inter UI and a restrained display face such as Manrope or existing licensed serif for marketing only; body 14–16px application, 16–19px marketing, heading 28–36px app, responsive 48–68px hero. Use readable 12–13px metadata, monospace only code. No generic AI blobs, gratuitous bento panels, oversized serif text in workspace, or tiny status text. Existing approved tokens remain authoritative until a visual-only ADR updates them. Keep Lucide icons and existing primitives. Research licensed patterns in shadcn, Radix, Motion, Linear, Attio, Stripe, Vercel, Aceternity/Magic UI only as needed; no cloned identity, stolen components or unreviewed dependency. Bundle fonts/assets; record provenance/licence. Use semantic SVG/React Flow only for useful graphs, not decoration.

## 2. Information architecture and action mapping

| Route responsibility (adapt existing paths) | Required functionality |
|---|---|
| `/` landing | concise problem/solution, meaningful fork visual, real Try demo and Sign in/Get started, feature story, trust, use cases, footer |
| `/demo` | actual guest session and stateful scenario, evidence, question choices, version/release/export; reset via API |
| `/sign-in`, `/sign-up`, callback/recovery | real configured Supabase methods, confirmation, validation and error states; safe relative redirects |
| `/app` projects | authenticated recent projects, create/delete/select, onboarding, status derived from backend |
| `/app/projects/new` or existing wizard | policy source, typed fields, cases, acknowledgement and run |
| project workspace | source, interpretations, job state, impact, evidence, clarification, versions and releases |
| comparisons | actual compatible version selector, matrix and changed rows |
| methodology/benchmark | real frozen measurements or explicit pending state |
| `/app/settings` or profile dialog | verified account display, safe preferences, logout |

No duplicate route hierarchy. Real route links, back/forward and refresh work. If auth config unavailable, honest error with recovery instructions and working demo link, not a decorative “Account access” section. Footer only working links; no invented social accounts, testimonials, customer logos or certifications. Avoid exposed private metadata. UI components use generated client; no direct database admin credentials or auth bypass.

## 3. Screen-level requirements

**Landing:** hero headline “Test business policies before they make decisions.” Subhead explains AI proposes plausible interpretations, RuleFork executes and compares them, human approves. Side-by-side product visual shows source clause, delivery/activation forks, 17 vs 10 days and DENY/ALLOW outcomes, then question/contract. Labels remain visible without animation. CTA `Try interactive demo` enters real guest route, `Get started` enters actual auth flow when available. Below hero: a real workflow narrative (import → analyze → compare → clarify → release), actual product screenshot or clearly labelled illustrative mock, use cases within scope, trust architecture and explicit limitations, CTA. Scroll reveal, branching animation, sticky story only where functional and accessible. Mobile no horizontal clipping. Avoid a full-screen empty spacer before content.

**Auth:** split composition or centered elegant panel with meaningful illustration. Real forms with visible validation, loading, provider errors and callback handling. Confirmation guidance, resend only supported; reset flow if configured, no fake success. Sign-in navigation consistent; user can return to demo without account. Profile menu in authenticated header, no account avatar for guest. Use verified session identity for display; never expose another user's email.

**Projects:** sidebar 220–260px desktop, responsive drawer mobile, top breadcrumb and clear primary action. Main content flex `min-width:0`, bounded horizontal table scroll, no phantom columns. Project cards/list show title, updated timestamp, actual version and pending state; recent activity only if actual API data. Empty state with create project and demo, meaningful error and retry. Onboarding explains why fields/cases matter before technical controls. Do not hide deletion confirmation or failures.

**Policy wizard:** step rail or tabs, source paste/TXT, schema builder with type/null/range, sample CSV download generated from actual schema, drag/drop CSV with mapping and row-level validation, redaction confirmation and model notice, review before enqueue. Use inline validation but server authoritative. Prevent duplicate submission, show pending job, retain unsaved form on errors (in memory; avoid private persistent local storage). Mobile stacked form. File formats and limits explicit.

**Decision studio:** above fold show project/version, source clause, candidate cards and prominent actual D/U with W and provenance; selected case details readable, source-linked. Side-by-side interpretation A/B with semantics and decision results, optional technical AST. Evidence matrix fields in separate readable columns, filter/search/paginate, detail drawer, verified vs unverified label. Coverage state separate from disagreement; no false health %. A real clarification panel displays question, possible answers, cost, worst remaining disagreement, evidence and next action. Answer triggers actual successor; update after job terminal, not optimistic fake metrics. Show previous version access. Release button only when eligible; server blockers displayed. Use distinct semantic ALLOW/DENY/UNKNOWN labels and accessible icons. Graph optional if it conveys branching; table alternative required.

**Release and compare:** exact current version/hash and assumptions review, finite coverage, explicit acknowledgement, approved receipt, export choices, real download feedback. History shows immutable snapshots. Comparison has actual 3×3 count/weight matrix, changed rows, intent labels, compatible population warning. Benchmark page displays measured data with dataset/version/conditions, not targets as results.

## 4. Profile and customization (small additive proposal)

Not required by organizer. Prioritize after full workflow. Preserve single-owner identity and authorization model. Baseline profile: display verified email (read-only), safe display name from existing Supabase user metadata if configured, initials generated from display name or email, sign out; no avatar uploads, no public directory. Theme (light/dark/system), density (comfortable/compact), optional reduced motion setting (must respect OS), default landing view if useful. Store only non-sensitive UI preferences in browser local storage with namespaced keys scoped to account identity where available; guest separate. No raw policy/cases, JWT or secret. Clear account-sensitive state at sign out; theme may remain device-wide if explicitly documented. Validate enum, fallback on invalid storage, avoid hydration mismatch. Profile updates through supported Supabase own-user `updateUser` API if metadata write permitted; metadata never grants roles. Validate trimmed display name 1–60 Unicode code points, reject controls, render text safely, report actual provider errors; refresh actual identity. Email/password change only if tested supported and reauth/confirmation handled, otherwise omit. If cross-device preferences essential after core acceptance, propose ADR for scoped profile table/API with RLS, `GET /me/preferences`, `PATCH /me/preferences` strict enum DTO and server-derived principal; additive migration, authorization and deletion tests required; not mandatory for hackathon. Do not create separate profile backend simply to appear complete.

## 5. Implementation and verification

Adapt existing `apps/web/{app,components,features,lib,styles}` or `src` variants. Shared design tokens, licensed font setup, auth-aware header, app shell, route guards, feature components, typed request layer, error boundaries, accessibility utilities; no duplicate state stores. Use existing Tailwind/React/Next versions and lockfile. Add libraries only if needed; shadcn/Radix for forms/dialogs/menu, Motion for selective animation, TanStack Table for complex tables if not already present. Verify current official docs before install: https://ui.shadcn.com/docs, https://motion.dev/docs/react, https://nextjs.org/docs/app/getting-started/fonts, https://www.w3.org/TR/WCAG22/. Animations transform/opacity, respect reduced motion, no scroll hijack or continuous expensive effects. Target WCAG AA (4.5:1 ordinary text, 3:1 large and nontext), keyboard navigation, focus return, live status, labels, reflow. No blanket accessibility certification.

Visual verification on real production build using Playwright: 1440×900, 1920×1080, 1280×800, 768×1024, 390×844, 320px CSS reflow; both themes, keyboard and reduced motion. Screenshot each main route in real success/error/loading/empty states; check no overflow except bounded table, clipped text, blank pages, invisible focus, dead actions or stale status. Compare before/after. Measure landing LCP/CLS with recorded lab config, target LCP ≤2.5s and CLS ≤0.1, report actual score; INP field data only if available. Run axe plus manual review. Performance not reason to skip real functionality.

| ID | Gate |
|---|---|
| R4-01 | landing CTA enters real demo/auth, links work |
| R4-02 | auth success/error/reload/logout on real configured identity |
| R4-03 | profile display/update and theme/density persist as designed |
| R4-04 | real private wizard and job status across refresh |
| R4-05 | evidence readable, real D/U/coverage, source links |
| R4-06 | clarification and release actions call actual API; no fake success |
| R4-07 | responsive screenshots and keyboard/reduced motion, no overlap |
| R4-08 | no secret/privacy regressions or generated client drift |
| R4-09 | all routes have meaningful loading/error/empty states |
| R4-10 | actual tests/build, screenshots, license and accessibility evidence |

Commits `fix(ui): align layout and readable data hierarchy`, `feat(auth-ui): deliver verified onboarding and account experience`, `feat(workspace-ui): refine decision and release studio`, `test(ui): verify real workflows and responsive design`. PR includes visual evidence, dependency/license diff and functional regression, rollback by reverting frontend-only changes. Do not declare R4 complete with screenshots of mock states alone. Hand off actual route list, screenshots, UX blockers and tests to R5.
