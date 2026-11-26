import { afterEach, expect, test, vi } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";

const requestMock = vi.fn();
vi.mock("undici", () => ({ request: requestMock }));

const { default: Home } = await import("../src/app/page");

afterEach(() => requestMock.mockReset());

test("shows an actionable error when the local fixture is unavailable", async () => {
  requestMock.mockRejectedValue(new Error("offline"));
  const markup = renderToStaticMarkup(await Home());
  expect(markup).toContain("local fixture API is unavailable");
  expect(markup).not.toContain("Approval blockers");
});

test("labels the fixture as synthetic and shows exact disagreement", async () => {
  requestMock.mockResolvedValue({ statusCode: 200, body: { json: async () => ({
    mode: "LOCAL_FIXTURE_ONLY", model_origin: "SEEDED", source_quote: "Returns are allowed within 14 days of delivery or activation.",
    coverage: { scope: "CASE_REPLAY_ONLY", feasible_search_complete: false, tested_count: 6 },
    impact: { row_count: 6, total_weight: 11, D: 6, U: 3 },
    witnesses: [{ case_id: "r03", facts: { days_since_delivery: 17, days_since_activation: 10 },
      outcomes: { h_delivery: "DENY", h_activation: "ALLOW" }, verified: true }],
    questions: [{ key: "q_anchor", text: "Which event starts the return window?", score_numerator: 6, score_denominator: 1, worst_remaining: 0 }],
    approval_blockers: ["FULL_SEARCH_NOT_RUN"]
  }) } });
  const markup = renderToStaticMarkup(await Home());
  expect(markup).toContain("Synthetic seeded preview");
  expect(markup).toContain("Definite disagreement weight 6");
  expect(markup).toContain("Which event starts the return window?");
});
