# Hafıza

Hafıza; tarih, antropoloji, felsefe, mantık, edebiyat, sosyoloji, bilim ve din disiplinlerini harmanlayan interaktif bir bilgi platformudur. Olayları birbiriyle kıyaslar, benzer olayları referanslar; kaynağı anonim olanı anonim olarak korur. Sesli dinleme sırasında okunan cümle ekranda vurgulanır.

## Okuma deneyimi

1. **Çekirdek cümle** — Kısa, edebî anlatı.
2. **Tıklama** — Tam metne geçiş.
3. **Detay ve referans zinciri** — Kaynak, lisans ve ilgili olaylar.

## Çalışma ilkeleri

Projenin bağlayıcı kuralları [`../SKILL.md`](../SKILL.md) dosyasındadır. Özetle:

- Dış kaynaktan otomatik veri çekme, belirsiz/adil kullanım içeriğini yayına alma, yeni veri kaynağı ekleme, şema değişikliği, üretim dağıtımı ve çeviri **onay gerektirir**.
- Her kayıtta `source_url`, `license`, `license_verified`, `anonymized`, `collected_at`, `language` ve gerekiyorsa `attribution_text` alanları zorunludur.
- Kaynaklar Türkçe veya Türkçeleştirilmiş olur; yabancı kaynak için ayrıca onay alınır.
- Vikipedi metin ve medya lisansları ayrı değerlendirilir; atıf şablonu `SKILL.md`'de tanımlıdır.

## Durum

- **5000 onaylı kayıt / 5000 onaylı referans**; ilk 1000 kayıt korundu.
- Web arayüzü (`frontend/`) hem masaüstünde hem 375px mobil görünümde çalışır.
  Native uygulama/Expo hedefi kaldırıldı; mağaza paketi yok.
- Arama sorguları cihazdan gönderilmez. Anonim popülerlik yalnızca dört alanlık
  olaylarla sınırlıdır; **varsayılan kapalı opt-in** ile çalışır, açık rıza
  olmadan GET/POST yapılmaz ve rıza geri çekilebilir.
- Yerel önizleme dışında **üretim dağıtımı yapılmadı**; yayın onayı bekleniyor.
  Yeni veri kaynağı, yabancı dil kaynağı ve çeviri eklenmedi.

## Lisans ve hukuki taslaklar

Kök [`LICENSE`](../LICENSE) kaynak kod için MIT, Vikipedi kaynaklı arşiv içeriği
için kayıt bazlı CC BY-SA 3.0/4.0 koşullarını belirtir. İçerik yeniden
lisanslanmaz; her kayıtta kaynak/`oldid`/atıf ve "Bu içerik değiştirilerek
kullanılmıştır" ibaresi vardır. KVKK/koşullar/telif formları
[`docs/legal/`](docs/legal/) altında taslak olarak durur; hukuki uzman onayı ve
gerçek iletişim adresi beklenir.

Ayrıntı: [`../docs/00-DURUM.md`](../docs/00-DURUM.md) ve
[`../docs/OTURUM-DURUMU.md`](../docs/OTURUM-DURUMU.md).
