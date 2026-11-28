import { expect, test } from "@playwright/test";

test("local fixture preview labels its evidence and blockers", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: /try interactive demo/i }).click();
  await expect(page).toHaveURL(/\/demo$/);
  await expect(page.getByText("Seeded preview")).toBeVisible();
  await expect(page.getByText(/6 weighted units disagree/)).toBeVisible();
  await expect(page.getByText("r03")).toBeVisible();
  await expect(page.getByText("FULL SEARCH NOT RUN")).toBeVisible();
  await expect(page.getByRole("button", { name: /approve/i })).toHaveCount(0);
});
