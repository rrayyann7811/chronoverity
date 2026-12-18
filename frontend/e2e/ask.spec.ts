import { test, expect } from "@playwright/test";
test("six archive verdicts", async ({ page }) => {
  page.setDefaultTimeout(15000);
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
      const panel = page.getByRole("tabpanel");
      if (status === "CONTESTED") {
        await expect(panel).toHaveAccessibleName("Conflicts");
        await expect(panel.getByText("Unresolved conflict")).toBeVisible();
      } else {
        await expect(panel).toHaveAccessibleName("Timeline");
        await expect(
          panel.locator('[data-state="expired"]').first(),
        ).toBeVisible();
        await expect(panel.getByTestId("as-of")).toBeVisible();
        await expect(panel.getByText("as of 15 Dec 2026")).toBeVisible();
      }
      for (const theme of ["Light", "Dark"]) {
        await page.setViewportSize({ width: 1440, height: 1050 });
        await page.getByLabel("Choose theme").click();
        await page.getByRole("button", { name: theme, exact: true }).click();
        for (const name of [
          "Evidence",
          "Timeline",
          "Scores",
          "Conflicts",
          "Verification",
          "Decision",
          "Trace",
        ]) {
          await page.getByRole("tab", { name, exact: true }).click();
          await expect(panel).toHaveAccessibleName(name);
          await expect(page).toHaveURL(new RegExp("tab=" + name.toLowerCase()));
          await page.mouse.move(1, 1);
          await page.evaluate(async () => {
            window.scrollTo(0, 0);
            await document.fonts.ready;
          });
          if (process.env.CAPTURE_M7B)
            await page.screenshot({
              fullPage: true,
              path:
                "../docs/images/m7b/" +
                [status, theme, name].join("-").toLowerCase() +
                ".png",
            });
          for (const width of [390, 375]) {
            await page.setViewportSize({ width, height: 844 });
            await page.evaluate(
              () =>
                new Promise((resolve) =>
                  requestAnimationFrame(() => requestAnimationFrame(resolve)),
                ),
            );
            expect(
              await page.evaluate(() => document.documentElement.scrollWidth),
              name,
            ).toBe(width);
          }
          await page.setViewportSize({ width: 1440, height: 1050 });
        }
      }
      await page.getByRole("button", { name: "Citation 1" }).first().focus();
      await expect(page.getByRole("tooltip").first()).toBeVisible();
      await page.keyboard.press("Escape");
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

test("2023 attendance, evidence navigation and URL restoration", async ({
  page,
}) => {
  await page.goto(
    "/?q=What+was+the+minimum+attendance+requirement+in+2023%3F&as_of=2026-12-15",
  );
  const timeline = page.getByRole("tabpanel", { name: "Timeline" });
  await expect(timeline).toBeVisible({ timeout: 60000 });
  await expect(timeline.getByTestId("range-band")).toBeVisible();
  const first = timeline.locator('[data-doc="attendance-policy-v1"]');
  await expect(first).toBeVisible();
  await expect(
    timeline.locator('[data-doc="attendance-policy-v2"]'),
  ).toBeVisible();
  await first.focus();
  await expect(timeline.getByRole("tooltip")).toContainText("Academic Council");
  await first.press("Enter");
  await expect(page.locator("[data-highlight=true]")).toContainText(
    "Minimum Attendance Policy",
  );
  await page.reload();
  await expect(page.getByRole("tabpanel", { name: "Evidence" })).toBeVisible({
    timeout: 30000,
  });
  await page.getByRole("tab", { name: "Timeline" }).click();
  await timeline.getByRole("button", { name: "View as table" }).click();
  await expect(timeline.getByRole("table")).toContainText(
    "Minimum Attendance Policy",
  );
  await page.getByRole("tab", { name: "Scores" }).click();
  await page.getByRole("checkbox").check();
  await page.getByRole("tab", { name: "Trace" }).click();
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download JSON" }).click();
  expect((await downloaded).suggestedFilename()).toBe(
    "chronoverity-answer.json",
  );
});
