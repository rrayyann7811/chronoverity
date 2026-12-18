import { test, expect } from "@playwright/test";
test("six archive verdicts", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() => document.fonts.ready);
  const examples = page.locator(".examplesGrid section");
  await expect(examples).toHaveCount(6, { timeout: 30000 });
  for (const status of [
    "CURRENT",
    "OUTDATED",
    "PERIOD_SPECIFIC",
    "CONTESTED",
    "INSUFFICIENT",
    "UNSUPPORTED",
  ]) {
    const group = examples.filter({
      has: page.getByRole("heading", {
        name: status.replace("_", " "),
        exact: true,
        includeHidden: true,
      }),
    });
    if (
      !(await page.locator(".examples").evaluate((e) => e.hasAttribute("open")))
    )
      await page.locator(".examples summary").click();
    await group.getByRole("button").first().click();
    await expect(page.getByTestId("stamp")).toHaveText(status, {
      timeout: 90000,
    });
    expect(new URL(page.url()).searchParams.get("as_of")).toBeTruthy();
    if (status === "OUTDATED" || status === "CONTESTED") {
      for (const width of [1440, 390, 375]) {
        await page.setViewportSize({
          width,
          height: width === 1440 ? 1050 : 844,
        });
        for (const theme of ["Light", "Dark"]) {
          await page.getByLabel("Choose theme").click();
          await page.getByRole("button", { name: theme, exact: true }).click();
          await page.evaluate(async () => {
            window.scrollTo(0, 0);
            await document.fonts.ready;
          });
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth),
          ).toBe(width);
          if (width !== 375)
            await page.screenshot({
              path:
                "../docs/images/m7a/" +
                status.toLowerCase() +
                "-" +
                theme.toLowerCase() +
                "-" +
                width +
                ".png",
            });
        }
      }
      await page.getByRole("button", { name: "Citation 1" }).first().focus();
      await expect(page.getByRole("tooltip").first()).toBeVisible();
      await page.getByRole("tab", { name: "Decision" }).click();
      await expect(page.getByRole("meter")).toHaveCount(6);
    }
  }
});

test("API availability, theme persistence and shared links", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "API", exact: true }).click();
  await expect(page.locator("#service")).toContainText("mock");
  await page.keyboard.press("Escape");
  await page.getByLabel("Choose theme").click();
  await page.getByRole("button", { name: "Dark", exact: true }).click();
  const example = page.locator(".examplesGrid button").first();
  await example.click();
  await expect(page.getByTestId("stamp")).toHaveText("CURRENT", {
    timeout: 90000,
  });
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.getByTestId("stamp")).toHaveText("CURRENT", {
    timeout: 90000,
  });
  await page.route("**/api/meta", (route) => route.abort());
  await page.goto("/");
  await expect(
    page.getByRole("alert").filter({ hasText: "offline" }),
  ).toContainText("make dev-backend");
});
