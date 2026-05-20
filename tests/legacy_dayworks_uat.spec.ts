import { test, expect } from "@playwright/test";
import * as fs from "fs";
import * as path from "path";

const ODOO_URL = process.env.ODOO_URL || "http://127.0.0.1:8019";
const ODOO_DB = process.env.ODOO_DB || "edafa_legacy";
const ODOO_USER = process.env.ODOO_USER || "admin";
const ODOO_PASSWORD = process.env.ODOO_PASSWORD || "admin";

const SHOT_ROOT = path.resolve(
  __dirname,
  "../legacy_mixed_system/docs/screenshots/odoo"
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

test.describe("Legacy Day Works UAT screenshots", () => {
  test.beforeAll(() => {
    fs.mkdirSync(SHOT_ROOT, { recursive: true });
  });

  test("capture dayworks form and print report", async ({ page, context }) => {
    test.setTimeout(180_000);
    await odooLogin(page);

    await page.goto(
      `${ODOO_URL}/odoo/action-legacy_mixed_system.action_legacy_daywork`,
      { waitUntil: "networkidle" }
    );

    const newBtn = page.getByRole("button", { name: /^New$/i });
    if (await newBtn.isVisible({ timeout: 15000 }).catch(() => false)) {
      await newBtn.click();
    } else {
      await page.goto(`${ODOO_URL}/odoo/legacy.daywork/new`, {
        waitUntil: "networkidle",
      });
    }

    await page.waitForSelector(".o_form_view", { timeout: 30000 });
    const workDate = page.locator('input[name="work_date"]');
    if (await workDate.isVisible().catch(() => false)) {
      await workDate.fill("2099-12-01");
    }

    const addLine = page.getByRole("button", { name: /Add a line/i });
    if (await addLine.isVisible({ timeout: 5000 }).catch(() => false)) {
      await addLine.click();
      await page.waitForTimeout(500);
    }

    await page.screenshot({
      path: path.join(SHOT_ROOT, "02_dayworks_form.png"),
      fullPage: true,
    });

    const confirm = page.getByRole("button", { name: /^Confirm$/i });
    if (await confirm.isVisible({ timeout: 5000 }).catch(() => false)) {
      await confirm.click();
      await page.waitForTimeout(1000);
    }

    const printBtn = page.getByRole("button", { name: /^Print$/i }).first();
    await expect(printBtn).toBeVisible({ timeout: 10000 });

    const [download] = await Promise.all([
      page.waitForEvent("download", { timeout: 60000 }).catch(() => null),
      printBtn.click(),
    ]);

    if (download) {
      const pdfPath = path.join(SHOT_ROOT, "04_report_preview.pdf");
      await download.saveAs(pdfPath);
      await page.goto(`file:///${pdfPath.replace(/\\/g, "/")}`).catch(() => {});
    } else {
      await page.waitForTimeout(2000);
    }

    await page.screenshot({
      path: path.join(SHOT_ROOT, "04_report_preview.png"),
      fullPage: true,
    });

    expect(fs.existsSync(path.join(SHOT_ROOT, "02_dayworks_form.png"))).toBeTruthy();
    expect(fs.existsSync(path.join(SHOT_ROOT, "04_report_preview.png"))).toBeTruthy();
  });
});
