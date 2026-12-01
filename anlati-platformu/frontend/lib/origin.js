// Ağ hedefi whitelist: yalnızca yerel makine, özel ağ IP'si ve Next rewrites
// kullanan tek kişilik önizleme tüneli kabul edilir. Başka bir host'tan açılan
// sayfa keyfi bir API origin'ine yönlendirilmez.

const TUNNEL_HOST = "pci-suspected-poker-collar.trycloudflare.com";

const LOCAL_HOSTS = new Set(["localhost", "127.0.0.1", "::1", "[::1]"]);
const PRIVATE_LAN = /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/;

export function isAllowedHost(hostname) {
  const host = String(hostname || "").replace(/^\[|\]$/g, "").toLowerCase();
  return LOCAL_HOSTS.has(host) || host === TUNNEL_HOST || PRIVATE_LAN.test(host);
}

// Açıkça tanımlanmış NEXT_PUBLIC_* değeri de whitelist dışına çıkamaz.
export function allowedOverride(value, fallback) {
  if (!value) return fallback;
  try {
    const url = new URL(value);
    if (isAllowedHost(url.hostname) && (url.protocol === "http:" || url.protocol === "https:")) {
      return url.origin;
    }
  } catch (error) {
    // Geçersiz adres sessizce yerel varsayılana düşer.
  }
  return fallback;
}

export function serviceOrigin(port, fallback) {
  if (typeof window === "undefined" || !window.location) return fallback;
  const protocol = window.location.protocol || "http:";
  const host = window.location.hostname || "localhost";
  if (!isAllowedHost(host)) return fallback;
  // Tünel yalnızca 3000'u geçiriyor; API Next rewrites ile aynı domain'de.
  if (host === TUNNEL_HOST) return `${protocol}//${host}`;
  return `${protocol}//${host}:${port}`;
}
