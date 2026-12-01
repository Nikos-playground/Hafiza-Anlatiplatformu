import { test, expect } from "@playwright/test";

const STATUS_MISSING = {
  available: false,
  model: "ChatterboxMultilingualTTS",
  device: "cpu",
  language: "tr",
  model_loaded: false,
  cached: false,
  package_ready: false,
  download_required: true,
  preparing: false,
  package_error: null,
  voice_cloning: false,
};

const STATUS_READY = {
  ...STATUS_MISSING,
  available: true,
  cached: true,
  package_ready: true,
  download_required: false,
};

async function mockStatus(page, body) {
  await page.route("**/api/tts/status", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(body),
    });
  });
}

async function mockBrowserSpeech(page) {
  // Chatterbox isteği başarısız olsun; Web Speech API deterministik olarak
  // taklit edilsin. Böylece duraklat/devam/hız durumları ölçülebilir.
  await page.route("**/api/tts", async (route) => {
    await route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ detail: { mesaj: "paket yok" } }),
    });
  });
  await page.addInitScript(() => {
    const fake = {
      speaking: false,
      pending: false,
      paused: false,
      lastUtterance: null,
      utterances: [],
      pauseCalls: 0,
      resumeCalls: 0,
      cancelCalls: 0,
      speakCalls: 0,
      cancel() {
        this.cancelCalls += 1;
        this.speaking = false;
        this.pending = false;
        this.paused = false;
      },
      pause() {
        this.pauseCalls += 1;
        this.paused = true;
      },
      resume() {
        this.resumeCalls += 1;
        this.paused = false;
      },
      speak(utterance) {
        this.speakCalls += 1;
        this.speaking = true;
        this.pending = true;
        this.lastUtterance = utterance;
        this.utterances.push(utterance);
      },
    };
    Object.defineProperty(window, "speechSynthesis", {
      value: fake,
      configurable: true,
    });
    window.SpeechSynthesisUtterance = class {
      constructor(text) {
        this.text = text;
        this.lang = "";
        this.rate = 1;
      }
    };
    window.__ttsFake = fake;
  });
}

// Tarayıcı kuyruğundaki parçalar test taklidinde kendiliğinden başlamıyor;
// onstart/onend olaylarını sırayla tetikleyerek gerçek akışı taklit ederiz.
async function startChunk(page, index = 0) {
  return page.evaluate((i) => {
    const utterance = window.__ttsFake.utterances[i];
    if (!utterance || typeof utterance.onstart !== "function") return false;
    utterance.onstart();
    return true;
  }, index);
}

async function finishSpeechChunks(page) {
  await page.evaluate(() => {
    window.__ttsFake.utterances.forEach((utterance) => {
      if (typeof utterance.onend === "function") utterance.onend();
    });
  });
}

async function openFirstCover(page) {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/");
  await page.locator(".cover-card").first().click();
  await expect(page.locator(".cover-reader")).toBeVisible();
}

test("375px mobilde paket indirme bildirimi tek seferde tamamlanır", async ({ page }) => {
  await mockStatus(page, STATUS_MISSING);
  let prepareCalls = 0;
  await page.route("**/api/tts/prepare", async (route) => {
    prepareCalls += 1;
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(STATUS_READY),
    });
  });

  await openFirstCover(page);

  const notice = page.locator(".tts-package-notice");
  await expect(notice).toBeVisible();
  await expect(notice).toContainText("tek seferde tamamlanır");
  await expect(notice.getByRole("button", { name: "Paketi indir" })).toBeVisible();

  await notice.getByRole("button", { name: "Paketi indir" }).click();
  await expect(notice).toHaveCount(0);
  await expect(page.locator(".tts-message")).toContainText("yeniden indirme gerekmez");
  expect(prepareCalls).toBe(1);
});

test("375px mobilde sesli dinleme duraklatılır, devam eder, hızı ayarlanır ve durdurulur", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  await openFirstCover(page);

  await page.getByRole("button", { name: "Sesli dinle" }).click();
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();

  const speakCalls = await page.evaluate(() => window.__ttsFake.speakCalls);
  expect(speakCalls).toBeGreaterThan(1);

  await page.getByRole("button", { name: "Duraklat" }).click();
  await expect(page.getByRole("button", { name: "Devam et" })).toBeVisible();
  await expect(page.locator(".tts-message")).toContainText("Duraklatıldı");

  await page.getByRole("button", { name: "Devam et" }).click();
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();

  await page.getByRole("button", { name: "Ses hızı 0,75×" }).click();
  await expect(page.getByRole("button", { name: "Ses hızı 0,75×" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(page.getByRole("button", { name: "Ses hızı 1,25×" })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Ses hızı 1,5×" })).toHaveCount(0);
  const rate = await page.evaluate(() => window.__ttsFake.lastUtterance.rate);
  expect(rate).toBeLessThan(0.75);

  await page.getByRole("button", { name: "Sesli dinlemeyi durdur" }).click();
  await expect(page.getByRole("button", { name: "Sesli dinle" })).toBeVisible();
  const cancelCalls = await page.evaluate(() => window.__ttsFake.cancelCalls);
  expect(cancelCalls).toBeGreaterThan(0);
});

test("uzun makalede sesli okuma Chatterbox yerine tarayıcı sesini kullanır", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  let apiCalls = 0;
  await page.route("**/api/tts", async (route) => {
    apiCalls += 1;
    await route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ detail: { mesaj: "paket yok" } }),
    });
  });

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/event/fransiz-1789");
  await page.locator(".detail-toggle").click();
  await expect(page.getByLabel("Olay detayı")).toBeVisible();
  await page.getByRole("button", { name: "Sesli dinle" }).click();

  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();
  await expect(page.locator(".tts-message")).toContainText("Uzun metinler tarayıcı sesiyle okunur");
  expect(apiCalls).toBe(0);
  // Özet okunurken ekrandaki özet metni de vurgulanır.
  expect(await startChunk(page, 0)).toBe(true);
  await expect(page.locator(".core-sentence .tts-sentence.is-active").first()).toBeVisible();
  await finishSpeechChunks(page);
  const speech = await page.evaluate(() => {
    const fake = window.__ttsFake;
    const texts = fake.utterances.map((utterance) => utterance.text);
    return {
      speakCalls: fake.speakCalls,
      total: texts.reduce((sum, value) => sum + value.length, 0),
      largest: Math.max(0, ...texts.map((value) => value.length)),
    };
  });
  expect(speech.total).toBeGreaterThan(800);
  expect(speech.largest).toBeLessThanOrEqual(240);
  expect(speech.speakCalls).toBeGreaterThan(1);

  // Zincir tamamlandığında düğme yeniden "Sesli dinle" durumuna döner.
  await expect(page.getByRole("button", { name: "Sesli dinle" })).toBeVisible();
});

test("375px mobilde sesli okuma okunan cümleyi renklendirir", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  await openFirstCover(page);

  const firstPage = page.locator(".cover-reader__page").first();
  await expect(firstPage.locator("p .tts-sentence")).not.toContainText("yükleniyor");

  await page.getByRole("button", { name: "Sesli dinle" }).click();
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();

  // Vurgu onstart olayıyla parça numarasından gelir; bağımlı olay dizisi yok.
  await expect(firstPage.locator(".tts-sentence.is-active")).toHaveCount(0);
  expect(await startChunk(page, 0)).toBe(true);
  await expect(firstPage.locator("h2 .tts-sentence")).toHaveClass(/is-active/);
  expect(await startChunk(page, 1)).toBe(true);
  await expect(firstPage.locator(".cover-reader__year .tts-sentence")).toHaveClass(/is-active/);
  expect(await startChunk(page, 2)).toBe(true);
  await expect(firstPage.locator("p .tts-sentence")).toHaveClass(/is-active/);
  await expect(firstPage.locator("h2 .tts-sentence")).not.toHaveClass(/is-active/);

  await page.getByRole("button", { name: "Sesli dinlemeyi durdur" }).click();
  await expect(firstPage.locator(".tts-sentence.is-active")).toHaveCount(0);
});

test("ayrıntı panelinde sesli okuma okunan cümleyi renklendirir", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/event/jikji-1377");
  await page.locator(".detail-toggle").click();
  await expect(page.getByLabel("Olay detayı")).toBeVisible();

  const listen = page.locator('.detail-panel button[aria-label="Sesli dinle"]');
  await listen.click();
  await expect(page.locator('.detail-panel button[aria-label="Duraklat"]')).toBeVisible();

  // Konuşma listesi özet cümleyle başlıyor; özet ekranda olmadığı için ilk
  // parçada vurgu yok. İkinci parça ilk detay cümlesini okur.
  await expect(page.locator(".detail-sentences .tts-sentence.is-active")).toHaveCount(0);
  expect(await startChunk(page, 0)).toBe(true);
  await expect(page.locator(".detail-sentences .tts-sentence.is-active")).toHaveCount(0);
  expect(await startChunk(page, 1)).toBe(true);
  await expect(page.locator(".detail-sentences .tts-sentence.is-active")).toHaveCount(1);
  await expect(page.locator(".detail-sentences .tts-sentence").first()).toHaveClass(/is-active/);

  await page.locator('.detail-panel button[aria-label="Sesli dinlemeyi durdur"]').click();
  await expect(page.locator(".detail-sentences .tts-sentence.is-active")).toHaveCount(0);
});

test("normal okumada tarayıcı sesi periyodik olarak duraklatılmaz", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  await openFirstCover(page);

  await page.getByRole("button", { name: "Sesli dinle" }).click();
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();
  await page.waitForTimeout(3500);
  const counts = await page.evaluate(() => ({
    pause: window.__ttsFake.pauseCalls,
    resume: window.__ttsFake.resumeCalls,
  }));
  // iOS/Android'ta "8 kelime oku, sus, yeniden başla" döngüsü bu çağrılarla
  // oluşuyordu; normal akışta hiçbiri yapılmamalı.
  expect(counts.pause).toBe(0);
  expect(counts.resume).toBe(0);
});

test("tarayıcı utterance sessizce durduğunda okuma kaldığı yerden devam eder", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await mockBrowserSpeech(page);
  // Gerçek eşikler 14/30 saniye; testte kısaltıyoruz.
  await page.addInitScript(() => {
    window.__ttsTiming = { pulse: 1000, stall: 1500 };
  });
  await openFirstCover(page);

  await page.getByRole("button", { name: "Sesli dinle" }).click();
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();
  const initialCalls = await page.evaluate(() => window.__ttsFake.speakCalls);
  expect(initialCalls).toBeGreaterThan(1);

  // Mobil Chrome kuyruğu sessizce bırakabilir: speaking ve pending birden
  // false'a döner. Sürücü kaldığı cümleden yeniden başlatmalı, atlamamalı.
  await page.evaluate(() => {
    window.__ttsFake.speaking = false;
    window.__ttsFake.pending = false;
  });
  await expect
    .poll(() => page.evaluate(() => window.__ttsFake.speakCalls), { timeout: 12000 })
    .toBeGreaterThan(initialCalls);
  await expect(page.getByRole("button", { name: "Duraklat" })).toBeVisible();
});

test("375px mobilde okuyucu ayrı katmanda, alt gezinme gizli ve yazılar okunur", async ({ page }) => {
  await mockStatus(page, STATUS_READY);
  await openFirstCover(page);

  const info = await page.evaluate(() => {
    const reader = document.querySelector(".cover-reader");
    const hint = document.querySelector(".cover-reader__hint");
    const bodyText = document.querySelector(".cover-reader__page p");
    const tab = document.querySelector(".mobile-tab-btn");
    const nav = document.querySelector(".mobile-bottom-nav");
    return {
      parent: reader && reader.parentElement ? reader.parentElement.tagName : null,
      readerOpen: document.body.classList.contains("reader-open"),
      navDisplay: nav ? getComputedStyle(nav).display : null,
      hintSize: hint ? parseFloat(getComputedStyle(hint).fontSize) : 0,
      bodySize: bodyText ? parseFloat(getComputedStyle(bodyText).fontSize) : 0,
      tabSize: tab ? parseFloat(getComputedStyle(tab).fontSize) : 0,
    };
  });

  expect(info.parent).toBe("BODY");
  expect(info.readerOpen).toBe(true);
  expect(info.navDisplay).toBe("none");
  expect(info.hintSize).toBeGreaterThanOrEqual(12);
  expect(info.bodySize).toBeGreaterThanOrEqual(16);
  expect(info.tabSize).toBeGreaterThanOrEqual(12);

  await page.getByRole("button", { name: "Okuyucuyu kapat" }).click();
  await expect(page.locator(".cover-reader")).toHaveCount(0);
  await expect(page.locator(".mobile-bottom-nav")).toBeVisible();
});
