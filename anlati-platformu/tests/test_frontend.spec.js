// Kademeli erişim etkileşim testi (Playwright).
// Bu dosya yalnızca kaynak olarak sunulur; Playwright/Node kurulu olmadığı için
// çalıştırılmaz. Kurulum onayı alınırsa: npx playwright test tests/test_frontend.spec.js

import { test, expect } from "@playwright/test";

test("kademeli erişim: çekirdek cümle → detay → kapat", async ({ page }) => {
  await page.goto("/event/ornek-olay");

  const toggle = page.getByRole("button", { name: "Devamını Oku" });
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByLabel("Olay detayı")).toHaveCount(0);

  await toggle.click();

  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(toggle).toHaveText("Detayı Kapat");
  await expect(page.getByLabel("Olay detayı")).toBeVisible();
  await expect(page.getByText("Benzer Olaylar")).toBeVisible();
  await expect(page.getByText("İlgili Kavramlar")).toBeVisible();

  await toggle.click();

  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByLabel("Olay detayı")).toHaveCount(0);
});

test("anonim kayıt rozeti gösterilir", async ({ page }) => {
  await page.goto("/event/anonim-olay");
  await page.getByRole("button", { name: "Devamını Oku" }).click();
  await expect(page.getByLabel("Anonim Kayıt")).toBeVisible();
});

test("mobil görünümde çekirdek cümle okunabilir", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/event/ornek-olay");
  const sentence = page.locator(".core-sentence");
  await expect(sentence).toBeVisible();
  const fontSize = await sentence.evaluate((el) => getComputedStyle(el).fontSize);
  expect(fontSize).toBe("16px");
});
