// Sayfa geçişlerinde ve "ana sayfa" eylemlerinde okuma konumunu sıfırlar.
// Kök öğede scroll-behavior: auto olduğu için ek animasyon veya geçici stil
// değişikliği gerekmiyor; hızlı kaydırmada smooth animasyon boş kare yaratır.
export function scrollToTop() {
  if (typeof window === "undefined" || typeof document === "undefined") return;

  window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  if (document.documentElement) document.documentElement.scrollTop = 0;
  if (document.body) document.body.scrollTop = 0;
}
