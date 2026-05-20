import { test, expect } from "@playwright/test";
import * as fs from "fs";
import * as path from "path";

const ODOO_URL = process.env.ODOO_URL || "http://127.0.0.1:8019";
const ODOO_DB = process.env.ODOO_DB || "edafa_legacy";
const ODOO_USER = process.env.ODOO_USER || "admin";
const ODOO_PASSWORD = process.env.ODOO_PASSWORD || "admin";

const SHOT_ROOT = path.resolve(
  __dirname,
  "../legacy_mixed_system/docs/screenshots/odoo/classic"
);

async function odooLogin(page: import("@playwright/test").Page) {
  await page.goto(`${ODOO_URL}/web/login?db=${ODOO_DB}`, { waitUntil: "networkidle" });
  const login = page.locator('input[name="login"]');
  if (await login.isVisible({ timeout: 8000 }).catch(() => false)) {
    await login.fill(ODOO_USER);
    await page.locator('input[name="password"]').fill(ODOO_PASSWORD);
    await page.locator('button[type="submit"]').click();
    await page.waitForURL(/\/odoo|\/web/, { timeout: 60000 });
  }
  await page.waitForLoadState("networkidle");
}

test.describe("Legacy Day Works Classic smoke", () => {
  test.beforeAll(() => {
    fs.mkdirSync(SHOT_ROOT, { recursive: true });
  });

  test("open classic screen and toolbar", async ({ page }) => {
    test.setTimeout(120_000);
    await odooLogin(page);

    await page.goto(
      `${ODOO_URL}/odoo/action-legacy_mixed_classic.action_dayworks_classic`,
      { waitUntil: "networkidle" }
    );

    await expect(page.locator(".o_legacy_title")).toHaveText("Gulf Enterprises Company", {
      timeout: 30000,
    });
    await expect(page.getByRole("button", { name: /Add F1/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /Save F8/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /Quit F12/i })).toBeVisible();

    await page.screenshot({
      path: path.join(SHOT_ROOT, "01_dayworks_classic.png"),
      fullPage: true,
    });
  });

  test("cards reports classic screen opens", async ({ page }) => {
    test.setTimeout(120_000);
    await odooLogin(page);

    await page.goto(
      `${ODOO_URL}/odoo/action-legacy_mixed_classic.action_cards_reports_classic`,
      { waitUntil: "networkidle" }
    );
    await expect(page.locator(".o_legacy_subtitle")).toHaveText("Cards Reports");
    await expect(page.getByRole("button", { name: /Go All F4/i })).toBeVisible();
  });

  test("groups accounts classic screen opens", async ({ page }) => {
    test.setTimeout(120_000);
    await odooLogin(page);

    await page.goto(
      `${ODOO_URL}/odoo/action-legacy_mixed_classic.action_groups_accounts_classic`,
      { waitUntil: "networkidle" }
    );
    await expect(page.locator(".o_legacy_subtitle")).toHaveText("Groups Accounts");
    await expect(page.getByRole("button", { name: /Load Lines/i })).toBeVisible();
  });
});
