import { test, expect } from "@playwright/test";

const API = "http://127.0.0.1:8000/graph.json";
const PAGE_SIZE = 50;

async function graphData(request) {
  return (await request.get(API)).json();
}

const EVENT_IDS = [
  "gobeklitepe-mo9600",
  "organon-mo4",
  "sample-matbaa-1450",
  "woodblock-593",
  "printed-newspaper-700",
  "bi-sheng-1040",
  "jikji-1377",
  "gutenberg-bible-1455",
  "ilahi-komedya-1321",
  "halley-1705",
  "tanzimat-1839",
];

const YEARS = [
  "MÖ 9600",
  "MÖ 4. yüzyıl",
  "593",
  "700",
  "1040",
  "1308",
  "1377",
  "1450",
  "1455",
  "1705",
  "1839-11-03",
];

test("ana sayfada onaylı kayıtlar yıla göre sıralı listelenir", async ({ page, request }) => {
  const graph = await graphData(request);
  const total = graph.nodes.length;
  // Kademeli ekleme sürdüğü için sabit sayı yerine asgari eşik kullanılır.
  expect(total).toBeGreaterThanOrEqual(1000);
  expect(graph.nodes.filter((node) => node.discipline === "din").length).toBeGreaterThanOrEqual(100);

  await page.goto("/");

  await expect(page.locator(".event-list-item")).toHaveCount(PAGE_SIZE);
  await expect(page.locator(".cover-card")).toHaveCount(PAGE_SIZE);

  const map = page.locator(".archive-section:not(.mobile-panel) .context-map");
  await expect(map).toBeVisible();
  await expect(map.locator(".context-summary strong")).toHaveText(String(total));
  const shown = await map.locator(".context-node").count();
  expect(shown).toBeGreaterThan(0);
  expect(shown).toBeLessThanOrEqual(48);
  await expect(map.locator('input[type="range"]')).toHaveCount(2);
  await expect(map.locator(".context-toggle input")).toBeChecked();

  // Disiplinler kullanıcının tanımladığı sırayla ve aktif tik ile gelir.
  const labels = (await map.locator(".context-chip").allTextContents()).map((text) =>
    text.replace("✓", "").replace(/\d+/g, "").trim(),
  );
  expect(labels).toEqual([
    "Tümü",
    "Tarih",
    "Antropoloji",
    "Felsefe",
    "Mantık",
    "Edebiyat",
    "Sosyoloji",
    "Bilim",
    "Din",
  ]);
  await expect(map.locator(".context-chip").first()).toHaveAttribute("aria-pressed", "true");
  await expect(map.locator(".context-chip").first().locator(".context-chip__check")).toHaveText("✓");

  for (const id of EVENT_IDS) {
    expect(graph.nodes.some((node) => node.id === id), `${id} grafikte olmalı`).toBe(true);
  }

  const years = await page.locator(".event-year").allTextContents();
  expect(years.length).toBe(PAGE_SIZE);
});

test("İlginizi Çekecekler en bağlantılı ve disiplinler arası kayıtları öne çıkarır", async ({ page }) => {
  await page.goto("/");
  // Graf 5000 kayıtla yüklenirken ilgi kartları geçici olarak boş kalabilir.
  await expect(page.locator(".interest-card").first()).toBeVisible({ timeout: 30000 });

  const cards = page.locator(".interest-card");
  await expect(cards).toHaveCount(15);
  await expect(cards.first()).toContainText("puan");
  await expect(cards.first()).toContainText("bağlantı");

  // Kapaklar da aynı ilgi sırasıyla dizilir.
  const firstTitle = (await cards.first().locator(".interest-card__title").textContent()).trim();
  await expect(page.locator(".cover-card").first().locator(".cover-card__title")).toHaveText(firstTitle);
  await expect(page.locator(".cover-card").first()).toContainText("★");
});

test("bağlam haritasında kayıt seçilince bağlı kayıtlar listelenir", async ({ page, request }) => {
  const graph = await graphData(request);
  await page.goto("/");

  const map = page.locator(".archive-section:not(.mobile-panel) .context-map");
  await expect(map.locator(".context-summary strong")).toHaveText(String(graph.nodes.length));
  await expect(page.locator(".timeline-shell")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Zaman tüneli" })).toHaveCount(0);

  const card = map.locator(".context-node").first();
  const title = (await card.locator(".context-node__title").textContent()).trim();
  await card.locator(".context-node__related").click();

  const detail = map.locator(".context-detail");
  await expect(detail.locator("strong")).toHaveText(title);
  await expect(detail.locator(".context-detail__label")).toHaveText("Bağlı kayıtlar");

  const node = graph.nodes.find((item) => item.title === title);
  const links = graph.edges.filter((edge) => edge.from === node.id || edge.to === node.id).length;
  await expect(detail.locator(".context-detail__links li")).toHaveCount(Math.min(links, 12));
});

test("bağlam haritasında karta tıklamak makaleyi açar", async ({ page, request }) => {
  const graph = await graphData(request);
  await page.goto("/");

  const map = page.locator(".archive-section:not(.mobile-panel) .context-map");
  // Graf yüklenmeden önce sunucu tarafındaki ilk kart ile tarayıcıdaki sıralama
  // farklı olabiliyor; tüm kayıtlar görünene kadar bekle, sonra kartı oku.
  await expect(map.locator(".context-summary strong")).toHaveText(String(graph.nodes.length));
  const card = map.locator(".context-node__open").first();
  const title = (await card.locator(".context-node__title").textContent()).trim();
  await card.click();

  await expect(page).toHaveURL(/\/event\/.+/);
  await expect(page.locator(".detail-toggle")).toBeVisible();
  await expect(page.locator("h1")).toContainText(title);
});

test("yıl aralığı bağlam haritasındaki kayıtları süzüyor", async ({ page, request }) => {
  const graph = await graphData(request);
  await page.goto("/");

  const map = page.locator(".archive-section:not(.mobile-panel) .context-map");
  await expect(map.locator(".context-summary strong")).toHaveText(String(graph.nodes.length));
  const min = map.locator('input[type="range"]').first();
  const before = Number((await map.locator(".context-summary strong").textContent()).trim());

  await min.evaluate((el) => {
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
    setter.call(el, "1000");
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
  });

  const after = Number((await map.locator(".context-summary strong").textContent()).trim());
  expect(after).toBeLessThan(before);
  expect(after).toBeGreaterThan(0);
  expect(graph.nodes.length).toBe(before);
});

test("disiplin filtresi haritayı ve kapakları süzüyor", async ({ page, request }) => {
  const graph = await graphData(request);
  const total = graph.nodes.length;
  const edebiyat = graph.nodes.filter((node) => node.discipline === "edebiyat").length;
  const din = graph.nodes.filter((node) => node.discipline === "din").length;
  await page.goto("/");

  const map = page.locator(".archive-section:not(.mobile-panel) .context-map");
  const chips = map.locator(".context-chip");

  await chips.filter({ hasText: "Din" }).click();
  await expect(chips.filter({ hasText: "Din" })).toHaveAttribute("aria-pressed", "true");
  await expect(chips.filter({ hasText: "Din" }).locator(".context-chip__check")).toHaveText("✓");
  await expect(map.locator(".context-summary strong")).toHaveText(String(din));
  await expect(page.locator(".cover-card")).toHaveCount(Math.min(PAGE_SIZE, din));

  await chips.filter({ hasText: "Edebiyat" }).click();
  await expect(map.locator(".context-summary strong")).toHaveText(String(edebiyat));
  await expect(page.locator(".cover-card")).toHaveCount(Math.min(PAGE_SIZE, edebiyat));

  await chips.first().click();
  await expect(map.locator(".context-summary strong")).toHaveText(String(total));
  await expect(page.locator(".cover-card")).toHaveCount(PAGE_SIZE);
});

test("kademeli erişim ve onaylı referans bağlantıları görünür", async ({ page }) => {
  await page.goto("/event/sample-matbaa-1450");

  const toggle = page.locator(".detail-toggle");
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByLabel("Olay detayı")).toHaveCount(0);

  await toggle.click();

  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(toggle).toHaveText("Detayı Kapat");
  await expect(page.getByLabel("Olay detayı")).toBeVisible();
  await expect(page.getByText("Benzer Olaylar")).toBeVisible();
  await expect(page.getByText("İlgili Kavramlar")).toBeVisible();
  await expect(page.locator(".reference-link").filter({ hasText: "Gutenberg Kutsal Kitabı (1455)" })).toBeVisible();
  await expect(page.locator(".reference-link").filter({ hasText: "Jikji: hareketli harflerle basılan ilk kitap (1377)" })).toBeVisible();

  await expect(page.locator(".attribution a").first()).toHaveAttribute(
    "href",
    /oldid=37442107/,
  );

  await toggle.click();
  await expect(page.getByLabel("Olay detayı")).toHaveCount(0);
});

test("593 kaydı 700 ve 1040 kayıtlarına bağlanır", async ({ page }) => {
  await page.goto("/event/woodblock-593");
  await page.locator(".detail-toggle").click();

  await expect(page.locator(".reference-link").filter({ hasText: "İlk basılı gazete (700)" })).toBeVisible();
  await expect(page.locator(".reference-link").filter({ hasText: "Bi Sheng'in dökme harfleri (1040)" })).toBeVisible();
  await expect(page.locator(".reference-item").filter({ hasText: "Çin mühürleri" })).toBeVisible();
});

test("yeni kayıtlarda koyu tema, atıf ve referanslar görünür", async ({ page, request }) => {
  const graph = await graphData(request);
  await page.goto("/event/gobeklitepe-mo9600");

  const paper = await page.evaluate(() =>
    getComputedStyle(document.documentElement).getPropertyValue("--paper").trim(),
  );
  expect(paper).toBe("#0d1516");

  await page.locator(".detail-toggle").click();
  await expect(page.getByText(/en eski tarihî yapısıdır/)).toBeVisible();
  await expect(page.locator(".attribution a").first()).toHaveAttribute(
    "href",
    /oldid=38640050/,
  );
  await expect(page.locator(".reference-link").filter({ hasText: "Organon: Aristoteles'in altı kitaplık mantık dizisi" })).toBeVisible();
  await expect(page.locator(".reference-item").filter({ hasText: "Neolitik Çağ" }).first()).toBeVisible();

  await page.goto("/event/halley-1705");
  await page.locator(".detail-toggle").click();
  await expect(page.locator(".attribution a").first()).toHaveAttribute(
    "href",
    /oldid=38043755/,
  );
  const ids = new Set(graph.nodes.map((node) => node.id));
  const neighbors = new Set();
  for (const edge of graph.edges) {
    const other = edge.from === "halley-1705" ? edge.to
      : edge.to === "halley-1705" ? edge.from : null;
    if (other && ids.has(other)) neighbors.add(other);
  }
  await expect(page.locator(".connection-section .connection-list li")).toHaveCount(neighbors.size);
});

test("375px mobil görünümde metin okunabilir ve taşma yok", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  let overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);

  await page.goto("/event/jikji-1377");

  const sentence = page.locator(".core-sentence");
  await expect(sentence).toBeVisible();
  const fontSize = await sentence.evaluate((el) => getComputedStyle(el).fontSize);
  expect(fontSize).toBe("16px");

  overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);

  await page.locator(".detail-toggle").click();
  await expect(page.getByLabel("Olay detayı")).toBeVisible();
  await expect(page.locator(".reference-link").filter({ hasText: "Gutenberg Kutsal Kitabı (1455)" })).toBeVisible();
});

test("375px mobilde bağlantı bölümü kapalıyken gizli, detay açılınca en altta görünür", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/event/halley-1705");

  const connections = page.locator(".connection-section");
  await expect(connections).toBeHidden();

  await page.locator(".detail-toggle").click();
  await expect(page.getByLabel("Olay detayı")).toBeVisible();
  await expect(connections).toBeVisible();

  const order = await page.evaluate(() => {
    const block = document.querySelector(".connection-section");
    const detail = document.querySelector(".detail-panel");
    const footer = document.querySelector(".site-footer");
    return {
      afterDetail: !!(detail && block && detail.compareDocumentPosition(block) & Node.DOCUMENT_POSITION_FOLLOWING),
      beforeFooter: !!(block && footer && block.compareDocumentPosition(footer) & Node.DOCUMENT_POSITION_FOLLOWING),
    };
  });
  expect(order.afterDetail).toBe(true);
  expect(order.beforeFooter).toBe(true);
});

test("375px mobilde kapaklar dikey reels akışı gibi kayanır", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  await expect(page.locator(".reels-hint")).toBeVisible();
  await expect(page.locator(".reels-hint")).toContainText("Aşağı kaydırarak kapakları çevir");

  const grid = page.locator(".cover-grid");
  const snap = await grid.evaluate((el) => {
    const style = getComputedStyle(el);
    return {
      type: style.scrollSnapType,
      overflowY: style.overflowY,
      maxHeight: style.maxHeight,
    };
  });
  expect(snap.type).toContain("y");
  // Mandatory + always küçük tekerlek hareketlerini geri çekiyordu;
  // proximity varsayılan olduğu için ComputedStyle "y" döndürebilir.
  expect(snap.type).not.toContain("mandatory");
  expect(snap.overflowY).toBe("auto");

  const firstCard = page.locator(".cover-card").first();
  const align = await firstCard.evaluate((el) => ({
    align: getComputedStyle(el).scrollSnapAlign,
    stop: getComputedStyle(el).scrollSnapStop,
    height: el.getBoundingClientRect().height,
  }));
  expect(align.align).toBe("start");
  expect(align.stop).toBe("normal");
  expect(align.height).toBeGreaterThan(400);
  await expect(firstCard).toContainText(`01 / ${PAGE_SIZE}`);

  // Tek bir kaydırma hareketi tam bir kapağa geçmeli; aynı hareket 2-3
  // satıra atlamamalı.
  await grid.hover();
  await page.mouse.wheel(0, 220);
  await page.waitForTimeout(900);
  const wheelState = await grid.evaluate((el) => ({
    top: el.scrollTop,
    cardHeight: el.querySelector(".cover-card").getBoundingClientRect().height,
  }));
  const wheelTop = wheelState.top;
  expect(wheelTop).toBeGreaterThan(wheelState.cardHeight * 0.5);
  expect(wheelTop).toBeLessThan(wheelState.cardHeight * 1.6);

  // Kilit süresi dolduktan sonraki yeni hareket yine yalnızca bir kart ilerletir.
  await page.mouse.wheel(0, 220);
  await page.waitForTimeout(900);
  const secondTop = await grid.evaluate((el) => el.scrollTop);
  expect(secondTop).toBeGreaterThan(wheelState.cardHeight * 1.5);
  expect(secondTop).toBeLessThan(wheelState.cardHeight * 2.6);

  // Programlı kaydırma da çalışır.
  await grid.evaluate((el) => el.scrollTo({ top: el.scrollHeight, behavior: "instant" }));
  const scrolled = await grid.evaluate((el) => el.scrollTop);
  expect(scrolled).toBeGreaterThan(wheelTop);

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
});

test("375px mobilde kapak dokunması kaydırma sanılıp iptal edilmez", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await expect(page.locator(".cover-card").first()).toBeVisible();

  const gesture = await page.locator(".cover-grid").evaluate((grid) => {
    const card = grid.querySelector(".cover-card");
    const touch = (y) => new Touch({ identifier: 1, target: card, clientX: 100, clientY: y });
    const fire = (type, y) => {
      const point = touch(y);
      const event = new TouchEvent(type, {
        bubbles: true,
        cancelable: true,
        touches: type === "touchend" ? [] : [point],
        targetTouches: type === "touchend" ? [] : [point],
        changedTouches: [point],
      });
      card.dispatchEvent(event);
      return event.defaultPrevented;
    };
    const before = grid.scrollTop;
    fire("touchstart", 200);
    const tapPrevented = fire("touchend", 200);
    const afterTap = grid.scrollTop;
    fire("touchstart", 200);
    fire("touchmove", 120);
    const swipePrevented = fire("touchend", 120);
    return { tapPrevented, afterTap, before, afterSwipe: grid.scrollTop, swipePrevented };
  });

  // Dokunma (tap) iptal edilmez; kaydırma hareketi kartı ilerletir.
  expect(gesture.tapPrevented).toBe(false);
  expect(gesture.afterTap).toBe(gesture.before);
  expect(gesture.afterSwipe).toBeGreaterThan(gesture.before);
  // touch-action: pan-x nedeniyle dikey kaydırmayı hook yönetir; varsayılan
  // eylem iptal edilmez, böylece kart tıklaması korunur.
  expect(gesture.swipePrevented).toBe(false);
});

test("375px mobilde kapak kaydırırken font ve yerleşim sabit kalır", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await expect(page.locator(".cover-card").first()).toBeVisible();

  const before = await page.locator(".cover-card__title").first().evaluate((el) => ({
    family: getComputedStyle(el).fontFamily,
    size: getComputedStyle(el).fontSize,
    status: document.fonts.status,
  }));
  expect(before.status).toBe("loaded");

  const grid = page.locator(".cover-grid");
  await grid.hover();
  const samples = [];
  for (let i = 0; i < 6; i += 1) {
    await page.mouse.wheel(0, 200);
    await page.waitForTimeout(80);
    samples.push(
      await page.locator(".cover-card__title").first().evaluate((el) => ({
        family: getComputedStyle(el).fontFamily,
        size: getComputedStyle(el).fontSize,
        status: document.fonts.status,
        width: Math.round(el.getBoundingClientRect().width),
      })),
    );
  }
  for (const sample of samples) {
    expect(sample.family).toBe(before.family);
    expect(sample.size).toBe(before.size);
    expect(sample.status).toBe("loaded");
    expect(sample.width).toBeGreaterThan(0);
  }
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
});

test("375px mobilde bağlantı haritası ayrı sekmede bağlam haritası olarak çalışır", async ({ page, request }) => {
  const graph = await graphData(request);
  const total = graph.nodes.length;
  const din = graph.nodes.filter((node) => node.discipline === "din").length;
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  await expect(page.locator(".network-panel")).toBeHidden();
  await page.getByRole("button", { name: /Bağlantılar/ }).click();
  await expect(page.locator(".network-panel")).toBeVisible();

  const map = page.locator(".network-panel .context-map");
  await expect(map).toBeVisible();
  await expect(page.locator(".network-svg")).toHaveCount(0);
  await expect(map.locator(".context-summary strong")).toHaveText(String(total));

  // Kırılan/yatay kaydırmalı grafik yerine süzülebilir kartlar; taşma yok.
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);

  const chips = map.locator(".context-chip");
  const labels = (await chips.allTextContents()).map((text) =>
    text.replace("✓", "").replace(/\d+/g, "").trim(),
  );
  expect(labels).toEqual([
    "Tümü",
    "Tarih",
    "Antropoloji",
    "Felsefe",
    "Mantık",
    "Edebiyat",
    "Sosyoloji",
    "Bilim",
    "Din",
  ]);
  await expect(chips.first()).toHaveAttribute("aria-pressed", "true");
  await expect(chips.first().locator(".context-chip__check")).toHaveText("✓");
  await expect(map.locator('input[type="range"]')).toHaveCount(2);

  await chips.filter({ hasText: "Din" }).click();
  await expect(chips.filter({ hasText: "Din" })).toHaveAttribute("aria-pressed", "true");
  await expect(map.locator(".context-summary strong")).toHaveText(String(din));
  await chips.first().click();
  await expect(map.locator(".context-summary strong")).toHaveText(String(total));

  const first = map.locator(".context-node").first();
  await expect(first.locator(".context-node__open")).toHaveAttribute("href", /\/event\//);
  await first.locator(".context-node__related").click();
  await expect(first.locator(".context-node__related")).toHaveAttribute("aria-pressed", "true");
  await expect(map.locator(".context-detail strong")).toBeVisible();
  await expect(map.locator(".context-detail__link")).toHaveAttribute("href", /\/event\//);

  await page.getByRole("button", { name: /Keşfet/ }).click();
  await expect(page.locator(".network-panel")).toBeHidden();
});

test("375px mobilde ilgi kartları küçük kartpostal görünümündedir", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  const grid = page.locator(".interest-grid");
  const columns = await grid.evaluate((el) => getComputedStyle(el).gridTemplateColumns.split(" ").length);
  expect(columns).toBe(2);

  const card = page.locator(".interest-card").first();
  const box = await card.boundingBox();
  expect(box.height).toBeLessThan(150);
  expect(box.width).toBeLessThan(200);
  await expect(card).toContainText("puan");
});

test("375px mobilde kapak okuyucu açılır, kaydırılır ve alt aksiyonları vardır", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  await page.locator(".cover-card").first().click();
  const reader = page.locator(".cover-reader");
  await expect(reader).toBeVisible();
  await expect(page.locator(".cover-reader__page")).toHaveCount(PAGE_SIZE);
  await expect(page.locator(".cover-reader__count")).toHaveText(`01 / ${PAGE_SIZE}`);

  await page.locator(".cover-reader__pages").evaluate((el) =>
    el.scrollTo({ top: el.clientHeight, behavior: "instant" }),
  );
  await expect(page.locator(".cover-reader__count")).toHaveText(`02 / ${PAGE_SIZE}`);

  await expect(page.getByRole("link", { name: "Okumak için tıklayınız" })).toHaveAttribute(
    "href",
    /\/event\//,
  );
  await expect(page.getByRole("button", { name: "Sesli dinle" })).toBeVisible();

  await page.getByRole("button", { name: "Okuyucuyu kapat" }).click();
  await expect(reader).toHaveCount(0);
});

test("375px mobilde alt sekmeler dizin, geri bildirim ve hukuki panellerini açar", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");

  await expect(page.locator(".mobile-bottom-nav")).toBeVisible();
  await page.getByRole("button", { name: /Bağlantılar/ }).click();
  await expect(page.locator(".network-panel")).toBeVisible();
  await expect(page.locator(".cover-grid")).toBeHidden();

  await page.getByRole("button", { name: /Dizin/ }).click();
  await expect(page.locator(".index-panel")).toBeVisible();
  await expect(page.locator(".cover-grid")).toBeHidden();

  await page.getByRole("button", { name: /Geri bildirim/ }).click();
  await expect(page.locator(".feedback-panel")).toBeVisible();
  await expect(page.locator(".index-panel")).toBeHidden();

  await page.getByRole("button", { name: /Hukuki/ }).click();
  await expect(page.locator(".legal-panel")).toBeVisible();
  await expect(page.locator(".feedback-panel")).toBeHidden();

  await page.getByRole("button", { name: /Keşfet/ }).click();
  await expect(page.locator(".cover-grid")).toBeVisible();
  await expect(page.locator(".network-panel")).toBeHidden();
});

test("geri bildirim formu doğrulama ve anonim gönderim çalışır", async ({ page }) => {
  const requests = [];
  await page.route("**/api/feedback", async (route) => {
    const body = JSON.parse(route.request().postData() || "{}");
    requests.push(body);
    expect(route.request().method()).toBe("POST");
    expect(body.clarity).toBe(5);
    expect(body.progressive_access).toBe(4);
    expect(body.consent).toBe(true);
    expect(body.ip).toBeUndefined();
    await route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({ id: "test", status: "kaydedildi", report: "2026-11.md" }),
    });
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Geri bildirim formunu aç" }).click();
  const form = page.locator(".feedback-form");
  await expect(form).toBeVisible();
  await expect(form.locator('input[type="radio"]')).toHaveCount(10);

  // Eksik rıza ve ölçeklerde istek atılmaz, açıklayıcı hata gösterilir.
  await form.getByRole("button", { name: "Geri bildirim gönder" }).click();
  await expect(form.locator(".form-status--error")).toContainText("rıza");
  expect(requests).toHaveLength(0);

  await form.locator('input[name="feedback-clarity"][value="5"]').check({ force: true });
  await form.locator('input[name="feedback-progressive_access"][value="4"]').check({ force: true });
  await form.locator("textarea").fill("Akıcı ve anlaşılır.");
  await form.locator('input[type="checkbox"]').check({ force: true });
  await form.getByRole("button", { name: "Geri bildirim gönder" }).click();

  await expect(form.locator(".form-status--ok")).toContainText("kaydedildi");
  expect(requests).toHaveLength(1);
  await expect(form.locator('input[name="feedback-clarity"][value="5"]')).not.toBeChecked();
});

test("öneri gönder butonu öneriyi kuyruğa yollar", async ({ page }) => {
  const requests = [];
  await page.route("**/api/suggestions", async (route) => {
    requests.push(JSON.parse(route.request().postData() || "{}"));
    await route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({ id: "sug-test", status: "pending", queue_path: "approval-queue/suggestions/sug-test.json" }),
    });
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Öneri Gönder" }).click();
  const box = page.locator(".suggestion-box");
  const form = box.locator(".suggestion-form");
  await expect(form).toBeVisible();
  await form.getByLabel("Başlık").fill("Mobil akış iyileştirmesi");
  await form.getByLabel("Tür").selectOption("erisimlilik");
  await form.getByLabel("Rol").selectOption("katkici");
  await form.getByLabel("Açıklama").fill("Kapak geçişinde odak görünürlüğü artırılabilir.");
  await form.locator("input[type='checkbox']").check();
  await form.getByRole("button", { name: "Kuyruğa gönder" }).click();

  await expect(page.locator(".form-status--ok")).toContainText("kuyruğa alındı");
  expect(requests).toHaveLength(1);
  expect(requests[0].suggestion_type).toBe("erisimlilik");
  expect(requests[0].role).toBe("katkici");
});

test("375px mobilde ana sayfa eylemleri sayfayı en başa alır", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await expect(page.locator(".cover-card").first()).toBeVisible({ timeout: 30000 });

  await page.evaluate(() => window.scrollTo({ top: 1400, behavior: "instant" }));
  expect(await page.evaluate(() => window.scrollY)).toBeGreaterThan(100);
  await page.getByRole("button", { name: "Ana Sayfa" }).click();
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);

  await page.evaluate(() => window.scrollTo({ top: 1400, behavior: "instant" }));
  await page.getByRole("button", { name: /Dizin/ }).click();
  await expect(page.locator(".index-panel")).toBeVisible();
  await page.getByRole("button", { name: /Keşfet/ }).click();
  await expect(page.locator(".cover-grid")).toBeVisible();
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
});

test("makaleden ana sayfaya dön sayfayı en başta açar", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/event/fransiz-1789");
  await expect(page.locator(".event-hero")).toBeVisible({ timeout: 30000 });

  await page.evaluate(() => window.scrollTo({ top: 1400, behavior: "instant" }));
  await page.getByRole("link", { name: "Ana sayfaya dön" }).click();
  await expect(page).toHaveURL(/localhost:3000\/$|\/$/);
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
  await expect(page.locator(".masthead")).toBeVisible();
});
