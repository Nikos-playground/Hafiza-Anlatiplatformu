import { test, expect } from "@playwright/test";

const API = "http://127.0.0.1:8000/graph.json";

async function graphData(request) {
  return (await request.get(API)).json();
}

test("cihaz içi arama Türkçe kökleri cihazda eşleştirir ve sorguyu göndermez", async ({ page }) => {
  const requests = [];
  page.on("request", (request) => requests.push(request));
  await page.goto("/");

  const input = page.locator("#archive-search");
  await expect(input).toBeVisible();
  await expect(page.locator("#search-privacy")).toContainText("LLM’e gönderilmez");
  await input.fill("muharebe");

  await expect(page.locator(".search-result")).not.toHaveCount(0);
  await expect(page.locator(".search-result").first()).toContainText("puan");
  await expect(page.locator(".search-summary")).toContainText("eşleşen kayıt");

  const leaked = requests.filter((request) => {
    const url = request.url();
    const body = request.postData() || "";
    return url.includes("muharebe") || body.includes("muharebe");
  });
  expect(leaked).toHaveLength(0);
});

test("arama kapakları süzüyor ve temizleme tüm arşivi geri getiriyor", async ({ page, request }) => {
  const graph = await graphData(request);
  await page.goto("/");
  await expect(page.locator(".cover-card")).toHaveCount(50);

  await page.locator("#archive-search").fill("paradoks");
  await expect(page.locator(".search-result")).not.toHaveCount(0);
  const filtered = await page.locator(".cover-card").count();
  expect(filtered).toBeGreaterThan(0);
  expect(filtered).toBeLessThan(50);
  await expect(page.locator(".search-summary")).toContainText(String(filtered));

  await page.locator(".search-controls .search-clear").click();
  await expect(page.locator("#archive-search")).toHaveValue("");
  await expect(page.locator(".cover-card")).toHaveCount(50);
  await expect(page.locator(".context-summary strong").first()).toHaveText(String(graph.nodes.length));
});

test("arama sonuçları ve öneri gerekçesi mobilde taşma yapmıyor", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await page.locator("#archive-search").fill("paradoks");
  await expect(page.locator(".search-result").first()).toBeVisible();

  const overflow = await page.evaluate(() => {
    const el = document.documentElement;
    return { width: el.scrollWidth, viewport: el.clientWidth };
  });
  expect(overflow.width).toBeLessThanOrEqual(overflow.viewport + 1);

  await expect(page.locator(".interest-card__reason").first()).toContainText("Neden:");
  await expect(page.locator(".interest-card__reason").first()).toContainText("bağlantı");
});

test("anonim sayaç açık rıza olmadan sessiz kalır, rıza sonrası yalnızca izinli alanları gönderir", async ({ page }) => {
  const sent = [];
  const popularityRequests = [];
  page.on("request", (request) => {
    if (request.url().includes("/api/popularity")) popularityRequests.push(request.method());
  });
  await page.route("**/api/popularity", async (route) => {
    const isPost = route.request().method() === "POST";
    if (isPost) sent.push(JSON.parse(route.request().postData() || "{}"));
    await route.fulfill({
      status: isPost ? 201 : 200,
      contentType: "application/json",
      body: JSON.stringify(
        isPost ? { status: "kaydedildi", recorded: true } : { counts: {} },
      ),
    });
  });

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await page.getByRole("button", { name: /Hukuki/ }).click();
  const toggle = page.locator("#popularity-opt-in");
  await expect(toggle).not.toBeChecked();

  // Açık rıza yokken ne sayaç okuması (GET) ne de olay (POST) yapılır.
  await page.goto("/event/fransiz-1789");
  await expect(page.locator("h1")).toContainText("Fransız");
  expect(sent).toEqual([]);
  expect(popularityRequests).toEqual([]);

  // Kullanıcı Hukuki panelinden rıza verdiğinde sayaç okuması başlar.
  await page.goto("/");
  await page.getByRole("button", { name: /Hukuki/ }).click();
  await toggle.check();
  await expect(toggle).toBeChecked();
  await expect.poll(() => popularityRequests.filter((method) => method === "GET").length).toBeGreaterThan(0);

  popularityRequests.length = 0;
  await page.goto("/event/organon-mo4");
  await expect(page.locator("h1")).toContainText("Organon");
  await expect.poll(() => sent.length).toBe(1);
  expect(Object.keys(sent[0]).sort()).toEqual([
    "event",
    "installation_id",
    "record_id",
    "time_bucket",
  ]);
  expect(sent[0]).toMatchObject({ event: "view", record_id: "organon-mo4" });
  expect(sent[0].installation_id).toMatch(/^[0-9a-f-]{36}$/i);
  expect(sent[0].time_bucket).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}$/);
  expect(popularityRequests).toEqual(["POST"]);

  // Rıza geri çekildiğinde GET ve POST yeniden durur.
  await page.goto("/");
  await page.getByRole("button", { name: /Hukuki/ }).click();
  await toggle.uncheck();
  await expect(toggle).not.toBeChecked();
  popularityRequests.length = 0;
  await page.goto("/event/fransiz-1789");
  await expect(page.locator("h1")).toContainText("Fransız");
  expect(sent).toHaveLength(1);
  expect(popularityRequests).toEqual([]);
});

test("arama alanı web ve 375px mobil görünümde aynı erişilebilir davranışı sunar", async ({ page }) => {
  await page.goto("/");
  const search = page.getByRole("search");
  await expect(search).toBeVisible();
  const input = page.locator("#archive-search");
  await expect(input).toHaveAttribute("aria-controls", "archive-search-results");
  await expect(input).toHaveAttribute("autocomplete", "off");

  await page.setViewportSize({ width: 375, height: 812 });
  await expect(input).toBeVisible();
  const metrics = await input.evaluate((el) => {
    const rect = el.getBoundingClientRect();
    return { width: rect.width, height: rect.height, viewport: document.documentElement.clientWidth };
  });
  expect(metrics.width).toBeLessThanOrEqual(metrics.viewport - 16);
  expect(metrics.height).toBeGreaterThanOrEqual(44);
  await input.fill("muharebe");
  await expect(page.locator("#archive-search-results .search-result").first()).toBeVisible();
});

test("yalnızca stopword yazıldığında arşiv boşalmaz ve açıklama gösterilir", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".cover-card")).toHaveCount(50);
  await page.locator("#archive-search").fill("ve");
  await expect(page.locator(".cover-card")).toHaveCount(50);
  await expect(page.locator("#archive-search-results")).toContainText("Aramaya değer bir sözcük bulunamadı");
});

test("ağ istekleri whitelist dışı bir origin'e gitmiyor", async ({ page }) => {
  const hosts = new Set();
  page.on("request", (request) => {
    try {
      const host = new URL(request.url()).hostname;
      if (host) hosts.add(host);
    } catch (error) {
      // data: / blob: gibi istekler host taşımaz.
    }
  });
  await page.goto("/");
  await expect(page.locator(".cover-card").first()).toBeVisible({ timeout: 30000 });

  const allowed = (host) =>
    host === "localhost" ||
    host === "127.0.0.1" ||
    host === "pci-suspected-poker-collar.trycloudflare.com" ||
    /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host);
  const unexpected = [...hosts].filter((host) => !allowed(host));
  expect(unexpected).toEqual([]);
});

test("hızlı kaydırmada koyu zemin, snap ve tek kart adımı korunur", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await expect(page.locator(".cover-card").first()).toBeVisible();

  const paint = await page.evaluate(() => {
    const html = getComputedStyle(document.documentElement);
    const grid = document.querySelector(".cover-grid");
    const gridStyle = getComputedStyle(grid);
    const cardStyle = getComputedStyle(grid.querySelector(".cover-card"));
    return {
      htmlBackground: html.backgroundColor,
      colorScheme: html.colorScheme,
      overscroll: html.overscrollBehaviorY,
      gridBackground: gridStyle.backgroundColor,
      touchAction: gridStyle.touchAction,
      contain: cardStyle.contain,
    };
  });
  expect(paint.htmlBackground).not.toBe("rgba(0, 0, 0, 0)");
  expect(paint.colorScheme).toBe("dark");
  expect(paint.overscroll).toBe("none");
  expect(paint.gridBackground).not.toBe("rgba(0, 0, 0, 0)");
  expect(paint.touchAction).toBe("pan-x");
  expect(paint.contain).not.toContain("paint");

  const grid = page.locator(".cover-grid");
  await grid.hover();
  const before = await grid.evaluate((el) => el.scrollTop);
  for (let i = 0; i < 4; i += 1) {
    await page.mouse.wheel(0, 800);
    await page.waitForTimeout(60);
  }
  for (let i = 0; i < 2; i += 1) {
    await page.mouse.wheel(0, -800);
    await page.waitForTimeout(60);
  }
  await page.waitForTimeout(220);
  const state = await grid.evaluate((el) => ({
    top: el.scrollTop,
    cardHeight: el.querySelector(".cover-card").getBoundingClientRect().height,
    snap: el.style.scrollSnapType,
  }));
  expect(state.top).toBeGreaterThan(before);
  // İki ileri adım: kart yüksekliği + 0.6rem aralık. Kilit nedeniyle 6 hızlı
  // hareket en fazla iki kart ilerletebilir; 2.2 katsayı boşluğu tolere eder.
  expect(state.top).toBeLessThan(state.cardHeight * 2.2);
  expect(state.snap).toBe("");
});
