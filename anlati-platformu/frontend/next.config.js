const os = require("os");

// Wi-Fi/IP değişince elle güncelleme gerekmesin: yerel IPv4 adresleri otomatik eklenir.
function lanHosts() {
  return Object.values(os.networkInterfaces())
    .flat()
    .filter((item) => item && (item.family === "IPv4" || item.family === 4) && !item.internal)
    .map((item) => item.address);
}

// Geçici tek kişilik önizleme tüneli; Cloudflare Access ile korunuyor.
const TUNNEL_HOST = "pci-suspected-poker-collar.trycloudflare.com";

/** @type {import('next').NextConfig} */
const nextConfig = {
  // Android/Linux cihazlardan LAN ve tünel üzerinden erişirken Next uyarısı vermesin.
  allowedDevOrigins: ["localhost", "127.0.0.1", TUNNEL_HOST, ...lanHosts()],
  // Geliştirme göstergesi mobilde alt sekmelerin ilk düğmesini kapatıyordu.
  devIndicators: false,
  async rewrites() {
    if (process.env.NODE_ENV !== "development") return [];
    // Tünel yalnızca 3000'u geçiriyor; graf ve servis API'lerini aynı domain'e al.
    return [
      { source: "/graph.json", destination: "http://127.0.0.1:8000/graph.json" },
      { source: "/events/:path*", destination: "http://127.0.0.1:8000/events/:path*" },
      { source: "/api/:path*", destination: "http://127.0.0.1:8001/api/:path*" },
    ];
  },
};

module.exports = nextConfig;
