// Anonim popülerlik sinyali — cihaz tarafı.
// Gönderilen alanlar yalnızca: record_id, olay türü, rastgele kurulum ID'si ve
// saat hassasiyetinde zaman dilimi. Arama metni, IP, kimlik, cihaz adı, konum
// veya okuma geçmişi payload'a eklenmez. Varsayılan kapalıdır; kullanıcı
// Hukuki panelinden açık rıza vermeden hiçbir GET/POST isteği yapılmaz ve
// rıza geri çekildiğinde akış yeniden durur.

import { allowedOverride, serviceOrigin } from "./origin";

const SERVICE_BASE = allowedOverride(
  process.env.NEXT_PUBLIC_SERVICE_URL,
  serviceOrigin(8001, "http://localhost:8001"),
);
const OPT_IN_KEY = "hafiza_popularity_opt_in";
const INSTALL_KEY = "hafiza_installation_id";
const EVENTS = new Set(["view", "open", "listen"]);

const UUID_PATTERN = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const RECORD_PATTERN = /^[a-z0-9-]{1,120}$/;

function storage() {
  if (typeof window === "undefined") return null;
  try {
    return window.localStorage;
  } catch (error) {
    return null;
  }
}

export function isOptedIn() {
  const store = storage();
  return store ? store.getItem(OPT_IN_KEY) === "1" : false;
}

export function setOptIn(value) {
  const store = storage();
  if (!store) return;
  if (value) store.setItem(OPT_IN_KEY, "1");
  else store.removeItem(OPT_IN_KEY);
}

function newInstallationId() {
  if (typeof crypto !== "undefined" && crypto.randomUUID) return crypto.randomUUID();
  const bytes = new Uint8Array(16);
  if (typeof crypto !== "undefined" && crypto.getRandomValues) crypto.getRandomValues(bytes);
  else for (let i = 0; i < bytes.length; i += 1) bytes[i] = Math.floor(Math.random() * 256);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export function installationId() {
  const store = storage();
  if (!store) return null;
  let value = store.getItem(INSTALL_KEY);
  if (!value || !UUID_PATTERN.test(value)) {
    value = newInstallationId();
    store.setItem(INSTALL_KEY, value);
  }
  return value;
}

export function timeBucket(date = new Date()) {
  const iso = (date instanceof Date ? date : new Date(date)).toISOString();
  return `${iso.slice(0, 13)}`; // 2026-11-29T00 — saat hassasiyeti, dakika/saniye yok
}

/**
 * Tek bir anonim olayı gönderir. Hata sessizce yutulur: popülerlik önerileri
 * için yardımcı sinyaldir, okuma akışını asla engellemez.
 */
export function recordEvent(recordId, event = "view") {
  if (!isOptedIn()) return Promise.resolve(false);
  const id = installationId();
  const cleanId = String(recordId || "");
  if (!id || !RECORD_PATTERN.test(cleanId) || !EVENTS.has(event)) return Promise.resolve(false);
  const body = {
    record_id: cleanId,
    event,
    installation_id: id,
    time_bucket: timeBucket(),
  };
  return fetch(`${SERVICE_BASE}/api/popularity`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    keepalive: true,
  })
    .then((response) => response.ok)
    .catch(() => false);
}

export function getPopularity() {
  // Açık rıza yoksa POST'u da, sayaç okumasını da durdurur: "hiç istek
  // yapılmaz" taahhüdü bunu gerektirir.
  if (!isOptedIn()) return Promise.resolve({ counts: {} });
  return fetch(`${SERVICE_BASE}/api/popularity`)
    .then((response) => (response.ok ? response.json() : { counts: {} }))
    .catch(() => ({ counts: {} }));
}
