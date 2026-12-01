// Backend API çağrıları için basit fetch sarmalayıcısı.
// Bu dosya içe aktarıldığında hiçbir istek yapmaz; fonksiyonlar açıkça çağrılmalıdır.

// Varsayılan olarak API host'u tarayıcının açıldığı adresten türetilir.
// NEXT_PUBLIC_* yalnızca farklı bir hedef açıkça tanımlandığında devreye girer.
import { allowedOverride, serviceOrigin } from "./origin";

const API_BASE = allowedOverride(
  process.env.NEXT_PUBLIC_API_URL,
  serviceOrigin(8000, "http://localhost:8000"),
);
// GÖREV 9+: geri bildirim/öneri/şikayet servisi mevcut stdlib API'sinden ayrıdır.
const SERVICE_BASE = allowedOverride(
  process.env.NEXT_PUBLIC_SERVICE_URL,
  serviceOrigin(8001, "http://localhost:8001"),
);

async function fetchJson(base, path, options = {}) {
  const url = `${base}${path.startsWith("/") ? path : `/${path}`}`;
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API hatası: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

export async function request(path, options = {}) {
  return fetchJson(API_BASE, path, options);
}

export async function serviceRequest(path, options = {}) {
  return fetchJson(SERVICE_BASE, path, options);
}

export function getEvents() {
  return request("/graph.json").then((data) => data.nodes || []);
}

export function getEvent(id) {
  return request(`/events/${encodeURIComponent(id)}`);
}

export function getEventReferences(id) {
  return request(`/events/${encodeURIComponent(id)}/references`);
}

export function getGraph() {
  // 5000 düğümlü graf ilk soğuk istekte bazen zaman aşımı veriyor; tek bir
  // yeniden deneme arayüzü boş bırakmadan kurtarır (ikinci istek önbellekte).
  return request("/graph.json").catch(() => request("/graph.json"));
}
