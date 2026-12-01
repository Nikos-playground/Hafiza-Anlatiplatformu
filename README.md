# Hafıza

Hafıza; tarih, felsefe, sosyoloji, mantık ve antropoloji disiplinlerini edebiyatla harmanlayan interaktif bir bilgi platformudur. Olayları birbiriyle kıyaslar, benzer olayları referanslar; kaynağı anonim olanı anonim olarak korur.

## Okuma deneyimi

1. **Çekirdek cümle** — Kısa, edebî anlatı.
2. **Tıklama** — Tam metne geçiş.
3. **Detay ve referans zinciri** — Kaynak, lisans ve ilgili olaylar.

## Çalışma ilkeleri

Projenin bağlayıcı kuralları [`SKILL.md`](SKILL.md) dosyasındadır. Özetle:

- Dış kaynaktan otomatik veri çekme, belirsiz/adil kullanım içeriğini yayına alma, yeni veri kaynağı ekleme, şema değişikliği, üretim dağıtımı ve çeviri **onay gerektirir**.
- Her kayıtta `source_url`, `license`, `license_verified`, `anonymized`, `collected_at`, `language` ve gerekiyorsa `attribution_text` alanları zorunludur.
- Kaynaklar Türkçe veya Türkçeleştirilmiş olur; yabancı kaynak için ayrıca onay alınır.
- Vikipedi metin ve medya lisansları ayrı değerlendirilir; atıf şablonu `SKILL.md`'de tanımlıdır.

## Durum

Yerel geliştirme tamamlandı: 5000 onaylı kayıt, 5000 onaylı referans, cihaz içi arama, koyu tema ve mobil web görünümü çalışıyor. Native mobil uygulama hedefi kaldırıldı; mobil deneyim tarayıcıda 375px görünüm olarak sunulur. Anonim popülerlik ölçümü **varsayılan kapalı (opt-in)** çalışır; açık rıza olmadan hiçbir GET/POST isteği yapılmaz. Üretim dağıtımı ve yayın onayı **verilmedi**; GitHub yüklemesi öncesi geçmiş/yedek temizliği yapılır.

## Lisans

Kaynak kod [MIT](LICENSE), arşiv içeriği kayıt bazlı **CC BY-SA 3.0/4.0** lisansları altındadır. İçerikler değiştirilerek kullanılmıştır; kaynak, `oldid`, permalink ve atıf her kayıtta belirtilir. Proje "telifsiz" iddiası yapmaz; lisans ayrıntıları [`LICENSE`](LICENSE) ve [`anlati-platformu/docs/legal/`](anlati-platformu/docs/legal/) klasöründedir.
