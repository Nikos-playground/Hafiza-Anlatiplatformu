// Sesli dinleme API çağrıları. Metin yalnızca yerel servise gönderilir.
// Varsayılan host tarayıcının açıldığı adresten türetilir; NEXT_PUBLIC_* yalnızca
// farklı bir hedef açıkça tanımlandığında kullanılır.

import { allowedOverride, serviceOrigin } from "./origin";

export const SERVICE_BASE = allowedOverride(
  process.env.NEXT_PUBLIC_SERVICE_URL,
  serviceOrigin(8001, "http://localhost:8001"),
);

async function jsonRequest(path, options = {}) {
  const response = await fetch(`${SERVICE_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    let detail = "";
    try {
      const body = await response.json();
      detail = body && body.detail && body.detail.mesaj ? body.detail.mesaj : "";
    } catch (e) {
      detail = "";
    }
    throw new Error(detail || `API hatası: ${response.status}`);
  }
  return response.json();
}

// Durum çağrısı modeli yüklemez; paket bilgisi hızlı döner.
export function getTtsStatus() {
  return jsonRequest("/api/tts/status");
}

// Paketi tek seferde indirir/doğrular. Yerel önbellek varsa ağ çağrısı yapmaz.
export function prepareTtsPackage() {
  return jsonRequest("/api/tts/prepare", { method: "POST" });
}

export async function synthesizeSpeech(text) {
  const response = await fetch(`${SERVICE_BASE}/api/tts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    throw new Error(`Ses üretilemedi: ${response.status}`);
  }
  return response.blob();
}
