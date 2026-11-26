import { expect, test } from "@playwright/test";

test("local fixture preview labels its evidence and blockers", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Synthetic seeded preview.")).toBeVisible();
  await expect(page.getByText(/Definite disagreement weight 6/)).toBeVisible();
  await expect(page.getByText("r03")).toBeVisible();
  await expect(page.getByText("FULL_SEARCH_NOT_RUN")).toBeVisible();
  await expect(page.getByRole("button", { name: /approve/i })).toHaveCount(0);
});
