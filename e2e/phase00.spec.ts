import { expect, test } from "@playwright/test";

test("policy illustration compares both return windows", async ({ page }, info) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await page.getByRole("button", { name: "Activation" }).click();
  await expect(page.getByRole("status")).toContainText("Allow · 4 days");
  await page.screenshot({ path: info.outputPath("policy-desktop.png"), animations: "disabled" });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Delivery" }).click();
  await expect(page.getByRole("status")).toContainText("Deny · 3 days");
  await page.screenshot({ path: info.outputPath("policy-mobile.png"), animations: "disabled" });
});

test("landing reflows and remembers the chosen theme", async ({ page }) => {
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  }
  await page.getByRole("radio", { name: "dark mode" }).check();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByRole("radio", { name: "light mode" }).check();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.getByRole("link", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/auth$/);
  await expect(page.getByRole("heading", { name: "Welcome back" })).toBeVisible();
  await expect(page.getByLabel("Work email")).toBeVisible();
  await page.getByRole("link", { name: /create an account/i }).click();
  await expect(page).toHaveURL(/\/sign-up$/);
  await expect(page.getByRole("heading", { name: "Create your workspace" })).toBeVisible();
});

test("private workspace exposes a real project action without pretending to be signed in", async ({ page }) => {
  await page.goto("/app");
  await expect(page).toHaveURL(/\/auth$/);
});

test("local fixture preview labels its evidence and blockers", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: /try interactive demo/i }).click();
  await expect(page).toHaveURL(/\/demo$/);
  await expect(page.getByText("Seeded preview", { exact: true })).toBeVisible();
  await expect(page.getByText(/6 weighted units disagree/)).toBeVisible();
  await expect(page.getByRole("button", { name: "r03" })).toHaveAttribute("aria-pressed", "true");
  await page.getByRole("button", { name: "r04" }).click();
  await expect(page.getByText("Independently verified · r04")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await expect(page.getByText("FULL SEARCH NOT RUN")).toBeVisible();
  await expect(page.getByRole("button", { name: /approve/i })).toHaveCount(0);
});
