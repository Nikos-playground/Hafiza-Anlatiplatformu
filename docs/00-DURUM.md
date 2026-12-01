# Hafıza — Durum ve Onay Kayıtları

> Proje: **Hafıza**
> Kök dizin: `C:\Users\Emre\Documents\Hafıza`
> Uygulama kökü: `C:\Users\Emre\Documents\Hafıza\anlati-platformu`
> Son güncelleme: **30.11.2026**
> İşletim kuralları: [`../SKILL.md`](../SKILL.md) — her görevde okunur.
> Ayrıntılı devam dosyası: [`OTURUM-DURUMU.md`](OTURUM-DURUMU.md)

---

## 1. Mevcut Konum

| Öğe | Durum |
|---|---|
| Proje | Sıfırdan başlatıldı; `niko` projesinden bağımsız, **`niko` hiç değiştirilmedi** |
| GÖREV 0–12 | ✅ Tamamlandı |
| Onaylı kayıt | **5000** (ilk 1000 korundu + 4000 yeni; `anlati-platformu/backend/data-model/approved/`, `refs-*` hariç) |
| Onaylı referans | **5000** (`refs-*.json`, `status: approved`) |
| Graf | **5000 düğüm / 17929 benzersiz kenar** |
| Disiplin dağılımı | din 500, tarih 800, bilim 750, edebiyat 700, sosyoloji 650, antropoloji 600, felsefe 500, mantik 500 |
| İçerik derinliği | **159466** kaynak destekli ayrıntı cümlesi; kayıt başına en fazla 50 benzersiz cümle (yeni kayıtlarda en az 12) |
| Atıf | 4954 farklı `oldid`; her kayıtta tam permalink + "Bu içerik değiştirilerek kullanılmıştır" |
| Arayüz | Koyu arşiv, bağlam haritası (disiplin/yıl filtresi), dergi kapakları, mobil web görünümü |
| Mobil | Native uygulama yok; aynı web arayüzü 375px'te bağlam haritası, kartpostal öneriler, kapak okuyucu ve 5 alt sekme |
| Cihaz içi arama | Web arayüzünde Türkçe kök/eş anlamlı arama; sorgu cihazdan çıkmaz |
| Anonim popülerlik | Yalnızca 4 alanlık olay, yerel JSONL, tekrar engelleme, varsayılan kapalı opt-in; rıza olmadan GET/POST yok; öneri gerekçesinde görünür |
| Mobil dağıtım | Native/Expo hedefi kaldırıldı; mağaza paketi yok |
| Sesli dinleme | Uzun metinde Web Speech cümle kuyruğu + cümle vurgusu; kısa metinde yerel Chatterbox, tek seferlik paket doğrulaması |
| Lokal sunucular | `0.0.0.0` üzerinde: 8000 (graf/olay API), 8001 (geri bildirim/TTS), 3000 (Next.js) — 27.11.2026'da ayrık süreçlerle yeniden başlatıldı |
| Android erişimi | `http://192.168.1.102:3000` (aynı Wi-Fi; VPN/mobil veri kapalı). API host'u tarayıcıdan otomatik türetiliyor; IP değişince `Get-NetIPAddress` ile yeniden okunur |
| Telif kararı | ✅ Yalnızca izinli Vikipedi metinleri (CC-BY-SA-3.0/4.0; revizyon tarihine göre); fair-use/belirsiz/yabancı dil kaydı yok. Kök `LICENSE`: kod MIT, içerik kayıt bazlı CC BY-SA + değiştirilme atıfı; içerik yeniden lisanslanmaz. Proje lisans dili "izinli/ücretsiz"; `tim-berners-lee.json` içindeki "telifsiz" sözcüğü kaynağın tarihsel W3C alıntısıdır, proje beyanı değildir |
| Şema | `din` disiplin enum + UI metadata eklendi; kayıt şeması değişmedi |
| Yayınlama / prod dağıtım | ❌ Yapılmadı, onay da verilmedi |
| Yedekleme | ✅ Her dosya işlemi öncesi zaman damgalı klasöre |

---

## 2. Faz Takibi

| Faz / Görev | Ad | Durum | Not |
|---|---|---|---|
| GÖREV 0 | Yönetişim ve temel kurulum | ✅ Tamamlandı | FAZ 0 onaylandı |
| GÖREV 1 | Veri modeli ve alan zorunlulukları | ✅ Tamamlandı | `SKILL.md` kuralları kodda doğrulanıyor |
| GÖREV 2 | Kaynak keşfi ve telif taraması | ✅ Tamamlandı | Yalnızca tr.wikipedia.org kalıcı revizyonlar |
| GÖREV 3 | İçerik işleme ve çekirdek cümle | ✅ Tamamlandı | 1000 kayıt |
| GÖREV 4 | Referans zinciri | ✅ Tamamlandı | 1000 onaylı referans, 5067 benzersiz kenar |
| GÖREV 5 | Backend API | ✅ Tamamlandı | `/graph.json`, `/events/:id`, LAN CORS |
| GÖREV 6 | Frontend arayüz | ✅ Tamamlandı | Mobil uygulama katmanı dahil |
| GÖREV 7 | Atıf ve medya lisansı | ✅ Tamamlandı | 954 `oldid`, değiştirilmiş içerik ibaresi |
| GÖREV 8 | Test ve doğrulama | ✅ Tamamlandı | 50 Python + 20 Playwright + Lighthouse |
| GÖREV 9–12 | Geri bildirim, pipeline, öneri, hukuki | ✅ Tamamlandı | Yerel JSONL kuyrukları, uzman onayı bekleyen taslaklar |
| İçerik derinleştirme | 1000 kayıt, kayıt başına en fazla 50 cümle | ✅ Tamamlandı | 33.596 kaynak destekli cümle |
| Mobil yeniden tasarım | 6 yeni istek | ✅ Tamamlandı | 15/15 Playwright testi geçti |
| Sesli dinleme iyileştirmesi | 5 yeni istek | ✅ Tamamlandı | Tek seferlik indirme, duraklatma, mobil bildirim, hız, katman/font |
| Oturum kapanışı | Kullanıcı isteği | ✅ Tamamlandı | 8000/8001/3000 durduruldu; hatırlatmalar `OTURUM-DURUMU.md` §8'de |
| Bağlantı düzeltmesi | LAN/Android erişimi | ✅ Tamamlandı - 25.11.2026 | Eski IP bindings/CORS kaldırıldı; API host'u otomatik; 8000/8001/3000 yeniden başlatıldı; o dönem 49/49 Python + 18/18 Playwright |
| Mobil sekme düzenlemesi | Bağlantı haritası → "Bağlantılar" sekmesi; "gezün" → "gezin" | ✅ Tamamlandı - 25.11.2026 | Disiplin filtresi ve seçili kayıt detayı korundu; o dönem 49/49 Python + 18/18 Playwright |
| 1000 konu genişletmesi | Din disiplini + 8 disiplin, birbiriyle bağlantılı konular | ✅ Tamamlandı - 26.11.2026 | Din 100 (İslam tarihi dahil); diğer disiplinler 100–160; 50 cümle hedefi, TTS cümle vurgusu; 50/50 Python + 20/20 Playwright |
| Klasör düzeni | Proje kökü `Hafıza`, tüm yedekler `Hafıza\backups` | ✅ Tamamlandı - 25.11.2026 | Eski `hafiza` yolu kaldırıldı; 111 yedek aynı kökte; oturum ve sunucu yolları güncellendi |
| Sesli okuma hızı | 1,25× ve 1,5× kaldırıldı | ✅ Tamamlandı - 25.11.2026 | Yalnızca `0,75× / 1×`; test ve dokümanlar güncellendi |
| Bağlam haritası kartı | Karta tıklamak makaleyi açar | ✅ Tamamlandı - 28.11.2026 | 30/30 Playwright; kartın altındaki ayrı düğme bağlı kayıtları gösterir |
| 5000 kayıt genişletmesi | 1000 korunarak +4000 onaylı kayıt | ✅ Tamamlandı - 29.11.2026 | Kademeli partiler, 5000/5000 referans, şema/atıf/kalite hatası 0; o dönem 51/51 Python + 30/30 Playwright |
| Arama + popülerlik + Expo | Cihaz içi arama, anonim sayaç, mobil kabuk | ✅ Tamamlandı - 29.11.2026 | O dönem 61/61 Python + 34/34 Playwright; Expo yönü kullanıcı kararıyla kaldırıldı |
| Mobil web + kaydırma düzeltmesi | Hızlı kaydırmada beyazlaşma, arama çubuğu, opt-out GET, origin whitelist | ✅ Tamamlandı - 29.11.2026 | Koyu opak canvas + anında sayfa adımı; 55/55 Python + 38/38 Playwright; native hedef yok |
| Hukuki öneriler (kullanıcı onayı) | Varsayılan kapalı opt-in, ayrı `LICENSE`, sorumluluk reddi notu, iletişim placeholder'i | ✅ Tamamlandı - 30.11.2026 | Kod MIT / içerik CC BY-SA; rıza yokken GET/POST yok; 55/55 Python + 38/38 Playwright doğrulandı |
| — | Üretim yayını / prod dağıtımı | ⏳ Onay bekliyor | Açık kullanıcı onayı olmadan yapılmaz |
| — | Yeni veri kaynağı / yabancı dil | ⏳ Onay bekliyor | Yalnızca tr.wikipedia.org kullanılıyor |

---

## 3. Onay Kayıtları

| Tarih | Karar | Sonuç |
|---|---|---|
| 22.11.2026 | FAZ 0 planı, proje adı "Hafıza", ayrı klasör, yedekleme kuralı | ✅ Onaylandı |
| 23.11.2026 | Vikipedi çekimleri, graf/tünel/kapak tasarımı, yerel referans gösterimi | ✅ Onaylandı |
| 23.11.2026 | Mobil dikey reels akışı + "İlginizi Çekecekler" | ✅ Onaylandı |
| 24.11.2026 | 30 "Bilim" kaydı; toplam 141 kayıt | ✅ Tamamlandı |
| 24.11.2026 | Tüm kayıtlar için kaynak destekli 30 cümle | ✅ Tamamlandı |
| 26.11.2026 | Din disiplini, İslam tarihinden 100 konu, toplam 1000 konu, mümkünse 50 cümle, TTS vurgusu | ✅ Tamamlandı |
| 28–29.11.2026 | İlk 1000 korunarak kademeli +4000 kayıt, toplam 5000; 5× orantılı kota, yalnızca tr.wikipedia.org | ✅ Tamamlandı |
| 24.11.2026 | Mobil bağlantı haritası/kartpostal/tünel/kapak okuyucu/alt sekmeler | ✅ Tamamlandı |
| 24.11.2026 | Sesli dinleme: tek seferlik indirme, duraklat/devam, mobil bildirim, hız ayarı, katman/font düzenlemesi | ✅ Tamamlandı |
| 30.11.2026 | Sunulan hukuki önerilerin tümü: opt-in varsayılanı, gerçek iletişim adresi (placeholder bekliyor), ayrı `LICENSE`, sorumluluk reddi notu | ✅ Kullanıcı kabul etti / uygulandı |
| — | Üretim yayını / prod dağıtımı | ⏳ Onay bekliyor |

---

## 4. Yedek Kaydı (son seçili)

| Zaman | Klasör | Kapsam |
|---|---|---|
| 24.11.2026 22:29:25 | `backups/yedek-20261124-222925-114` | Bilim kayıtları öncesi |
| 24.11.2026 22:30:27 | `backups/yedek-20261124-223027-765` | Graf beklentileri güncellemesi |
| 24.11.2026 22:36:33 | `backups/yedek-20261124-223633-964` | Mobil yeniden tasarım öncesi |
| 24.11.2026 22:39:49 | `backups/yedek-20261124-223949-307` | Playwright test güncellemesi öncesi |
| 24.11.2026 22:41:48 | `backups/yedek-20261124-224148-097` | `next.config.js` öncesi |
| 24.11.2026 22:54:18 | `backups/yedek-20261124-225418-799` | 30 cümle içerik güncellemesi öncesi |
| 24.11.2026 22:56:05 | `backups/yedek-20261124-225605-381` | HTML varlığı temizliği öncesi |
| 24.11.2026 22:58:04 | `backups/yedek-20261124-225804-513` | Dokümantasyon güncellemesi öncesi |
| 24.11.2026 22:58:46 | `backups/yedek-20261124-225846-979` | Favicon eklemesi öncesi |
| 24.11.2026 23:22:20 | `backups/yedek-20261124-232220-116` | Sesli dinleme ve mobil katman/font değişiklikleri öncesi |
| 25.11.2026 00:04:45 | `backups/yedek-20261125-000445-931` | Oturum kapanış notları öncesi |
| 25.11.2026 13:01:27 | `backups/yedek-20261125-130127-823` | Bağlantı düzeltmesi öncesi |
| 25.11.2026 13:09:47 | `backups/yedek-20261125-130947-424` | Mobil Bağlantılar sekmesi ve yazım düzeltmeleri öncesi |
| 25.11.2026 13:26:34 | `backups/yedek-20261125-132634-208` | Klasör `Hafıza` olarak yeniden adlandırılmadan önce |
| 25.11.2026 13:34:05 | `backups/yedek-20261125-133405-261` | Sesli okuma hız seçenekleri sadeleştirilmeden önce |
| 26.11.2026 16:14:06 | `backups/yedek-20261126-161406-781` | Din/TTS arayüz değişiklikleri öncesi |
| 26.11.2026 17:02:35 | `backups/yedek-20261126-170235-1101` | 1000 kayıt yazımı öncesi (141 kayıtlık onaylı arşiv) |
| 26.11.2026 17:06:31 | `backups/yedek-20261126-170631-1101` | Son 1000 kayıt yazımı öncesi (tüm eski kimlikler korundu) |
| 28.11.2026 21:26 | `backups/yedek-20261128-212006-082376-4000-expansion` | 5000 kaydın son partileri öncesi |
| 29.11.2026 00:25 | `backups/yedek-20261129-002514-116146-5000-dokuman-test` | 5000 sonrası doküman/test güncellemesi öncesi |

---

## 5. Kapanış Koşulu

Yayın/prod dağıtımı için açık onay gerekir:

> **Yerel önizleme yeterli; üretim yayın onayı veriyor musun?**

Onay gelene kadar dağıtım yapılmaz; yeni veri kaynağı, yabancı dil ve telif kararı değişikliği yapılmaz.
