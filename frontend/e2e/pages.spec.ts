import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const pages = [
  ["/", ".examplesGrid button", "ask"],
  ["/knowledge?topic=attendance", ".docCard", "knowledge"],
  ["/knowledge/attendance-policy-v2", ".reading article", "document"],
  ["/evaluation", ".matrix", "evaluation"],
  ["/about", ".findings", "about"],
  ["/unlisted-page", ".return", "missing"],
];
function monitor(page: Page) {
  const issues: string[] = [];
  page.on("pageerror", (error) => issues.push(error.message));
  page.on("console", (m) => {
    if (m.type() === "error") issues.push(m.text());
  });
  return issues;
}
async function audit(page: Page, name: string) {
  const results = await new AxeBuilder({ page }).analyze();
  const problems = results.violations
    .filter((v) => ["critical", "serious"].includes(v.impact ?? ""))
    .map((v) => [
      v.id,
      v.nodes.map((n) => n.target),
      v.nodes[0].failureSummary,
    ]);
  expect.soft(problems, name).toEqual([]);
}
async function size(page: Page, width: number) {
  await page.setViewportSize({ width, height: width < 500 ? 844 : 1050 });
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise((resolve) =>
      requestAnimationFrame(() => requestAnimationFrame(resolve)),
    );
  });
  expect
    .soft(
      await page.evaluate(() => document.documentElement.scrollWidth),
      page.url(),
    )
    .toBe(width);
}
async function capture(page: Page, name: string) {
  if (!process.env.CAPTURE_README) return;
  await page.mouse.move(0, 0);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({
    fullPage: true,
    path: "../docs/images/readme/" + name + ".png",
  });
}
for (const theme of ["light", "dark"]) {
  test("page quality in " + theme, async ({ page }) => {
    const errors = monitor(page);
    await page.addInitScript((t) => localStorage.setItem("theme", t), theme);
    for (const [url, ready, name] of pages) {
      await size(page, 1440);
      const response = await page.goto(url);
      if (name === "missing") expect(response?.status()).toBe(404);
      await expect(page.locator(ready).first()).toBeVisible({ timeout: 30000 });
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
      await page.evaluate(() => document.fonts.ready);
      await audit(page, name + " " + theme);
      if (
        theme === "light" &&
        ["evaluation", "knowledge", "about"].includes(name)
      )
        await capture(page, name);
      await size(page, 375);
      await audit(page, name + " mobile " + theme);
      if (name === "missing") {
        // Chromium reports the intentional document 404 as a network console entry.
        expect.soft(errors.filter((e) => !e.includes("404"))).toEqual([]);
      } else expect.soft(errors).toEqual([]);
    }
  });
  test("answer quality in " + theme, async ({ page }) => {
    const errors = monitor(page);
    await page.addInitScript((t) => localStorage.setItem("theme", t), theme);
    await page.goto("/");
    await size(page, 1440);
    const status = theme === "light" ? "CONTESTED" : "OUTDATED";
    await page
      .locator(".examplesGrid section")
      .filter({ hasText: status })
      .getByRole("button")
      .first()
      .click({ timeout: 30000 });
    await expect(page.getByTestId("stamp")).toHaveText(status, {
      timeout: 90000,
    });
    await page.evaluate(() => document.fonts.ready);
    if (theme === "dark")
      await page.getByRole("tab", { name: "Timeline" }).click();
    await capture(
      page,
      theme === "light" ? "ask-contested-light" : "ask-outdated-dark",
    );
    if (theme === "light") {
      await size(page, 390);
      await capture(page, "ask-mobile-390");
      await size(page, 1440);
    }
    for (const tab of [
      "Evidence",
      "Timeline",
      "Scores",
      "Conflicts",
      "Verification",
      "Decision",
      "Trace",
    ]) {
      await page.getByRole("tab", { name: tab, exact: true }).click();
      await audit(page, theme + " " + tab);
      await size(page, 375);
      await audit(page, theme + " mobile " + tab);
      await size(page, 1440);
    }
    expect(errors).toEqual([]);
  });
}
test("browse, filter and draft a question", async ({ page }) => {
  await page.goto("/knowledge");
  await page.getByLabel("Search documents").fill("no-matching-topic");
  await expect(page.getByRole("status")).toContainText("No documents");
  await page.getByText("Clear filters").click();
  await page.getByLabel("Source type").selectOption("official_policy");
  await page.getByLabel("Search documents").fill("attendance");
  await expect(page.locator(".docCard")).toHaveCount(2);
  await page.locator(".docCard").first().click();
  await page.getByRole("link", { name: "attendance-policy-v2" }).click();
  await expect(page.locator(".reading article")).toContainText("80%");
  await page.getByRole("link", { name: "Ask about this topic" }).click();
  await expect(page.getByLabel("Question", { exact: true })).toHaveValue(
    /attendance/,
  );
  await expect(page.getByTestId("stamp")).toHaveCount(0);
});

test("archive loading, empty and retry states", async ({ page }) => {
  let resume!: () => void;
  const pending = new Promise<void>((resolve) => {
    resume = resolve;
  });
  await page.route("**/api/documents", async (route) => {
    await pending;
    await route.fulfill({ json: [] });
  });
  await page.goto("/knowledge");
  await expect(page.getByText("Reading the archive…")).toBeVisible();
  resume();
  await expect(page.getByText(/No documents have been indexed/)).toBeVisible();
  await page.route("**/api/eval/latest", (route) =>
    route.fulfill({ body: "invalid JSON" }),
  );
  await page.goto("/evaluation");
  const retry = page.getByRole("button", { name: "Try again" });
  await expect(retry).toBeVisible();
  await page.unroute("**/api/eval/latest");
  await retry.click();
  await expect(page.locator(".matrix")).toBeVisible();
  await page.getByRole("button", { name: "Show full rules" }).click();
  await expect(
    page.getByRole("button", { name: "Show full hybrid" }),
  ).toBeVisible();
});
