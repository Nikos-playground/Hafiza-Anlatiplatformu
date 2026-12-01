# Yayın Öncesi Kontrol Listesi

> Bu liste yayın onayı öncesi elle doğrulanır. Maddeler otomatik onay anlamına gelmez.
>
> Durum (**30.11.2026**): Arşiv **5000 onaylı kayıt / 5000 onaylı referans** ve
> **159466 kaynak destekli ayrıntı cümlesi** (ilk 1000 korundu; kayıt başına en fazla 50,
> yeni kayıtlar en az 12 benzersiz cümle) içeriyor. Disiplin dağılımı 5× orantılı hedefle
> birebir; `/graph.json` 5000 düğüm / 17929 benzersiz kenar. Koyu arşiv + bağlam haritası
> (disiplin/yıl filtresi) + dergi kapakları + mobil web görünümü yerelde çalışıyor.
> Zaman tüneli kaldırıldı. Cihaz içi arama ve anonim popülerlik eklendi; sorgular
> cihazdan çıkmaz, popülerlik **varsayılan kapalı opt-in** ile çalışır. Kök
> `LICENSE` kod için MIT, içerik için kayıt bazlı CC BY-SA koşullarını belirtir.
> Native mobil uygulama/Expo hedefi kaldırıldı. Yayın/prod dağıtımı onayı
> **verilmedi**.

- [x] Tüm kayıtlarda `source_url` ve `license` dolu mu? — kayıtların tamamı `license_verified: true`,
  `language: tr`; ilk 1000 `CC-BY-SA-4.0`, yeni kayıtlar revizyon tarihine göre `CC-BY-SA-3.0`
  veya `CC-BY-SA-4.0`. Kaynaklar yalnızca tr.wikipedia.org kalıcı revizyonları.
- [x] `license_verified=false` kayıtlar yayında mı? (olmamalı) — yok; şema + yayın kapısı 0 hata.
- [x] fair-use / belirsiz kayıtlar onay kuyruğundan geçti mi? — böyle bir kayıt oluşmadı; kaynaklar yalnızca CC-BY-SA-3.0/4.0 lisanslı tr.wikipedia.org revizyonları.
- [x] `anonymized=true` kayıtların isimleri gizli mi? — anonim kayıt yok.
- [x] Türkçe olmayan kaynaklar onaylandı mı? — yabancı dil kaynağı yok, çeviri yapılmadı.
- [x] Wikipedia atıf şablonu kalıcı bağlantı içeriyor mu? — 4954 farklı `oldid`; her kayıtta
  tam permalink listesi ve "Bu içerik değiştirilerek kullanılmıştır" ibaresi var; yeni
  kayıtlarda yinelenen `oldid` yok.
- [x] 50 cümle hedefi uygulandı mı? — kaynakta yeterli metin olan kayıtlarda 50 cümle, eksik olanlarda gerekçe kaydı var, tekrar yok,
  her cümle kaynak metinden alınır. `backend/content-expansion/verify_archive.py`: 0 hata.
- [x] Referanslar onay kuyruğundan geçti mi? — 5000 `refs-*.json` onaylı kopya `approved/` altında
  (`status: approved`); bekleyen dosyalar denetim izi olarak ayrı tutuldu.
- [x] Graf kenarları tekilleştirildi mi? — 5000 düğüm / 17929 benzersiz kenar; çift yönlü tekrarlar ayıklanıyor.
- [x] "İlginizi Çekecekler" sıralaması şeffaf mı? — temel puan `benzersiz bağlantı × 2 + farklı disiplin köprüsü × 3`;
  yerel okuma geçmişi, anonim popülerlik (en fazla +6) ve yakın dönem yeniliği eklenir;
  kartlarda puan ve “Neden: …” gerekçesi görünür; yıla göre sıralı dizin etkilenmez.
- [x] Mobil görünüm test edildi mi? — Pixel 7 / 375px: bağlam haritası (8 disiplin + yıl
  aralığı + son okunan kayda göre), 2 sütunlu kartpostal öneriler, kapak okuyucu
  (`01/20 → 02/20`, okuma bağlantısı + ses denetimleri), 5 alt sekme. Okuyucu ayrı katmanda,
  alt gezinme gizli, etiketler ≥ 12px / gövde 16px. Yatay taşma 0.
- [x] Erişilebilirlik kontrolü yapıldı mı? — Lighthouse erişilebilirlik **1.00**, SEO **1.00**;
  `prefers-reduced-motion` akış animasyonunu kapatıyor; konsol hatası **0** (favicon eklendi).
- [ ] Lighthouse performans / en iyi uygulamalar neden 1.00 değil? — yerel geliştirme
  sunucusunda LCP/TBT yüksek; LAN üzerinden düz HTTP olduğu için `is-on-https` 0.
  Üretim dağıtımında HTTPS + build çıktısı ile yeniden ölçülmeli (onay bekliyor).
- [x] TTS telif/gizlilik ayarı doğru mu? — uzun metinlerde Web Speech API (`tr-TR`) cümle
  kuyruğu; normal okumada periyodik `pause/resume` yok, 30 sn gerçek donma kurtarma,
  cümle vurgusu `onstart` ile. Kısa metinlerde yerel Chatterbox, tek seferlik paket
  doğrulaması ve `local_files_only=True`; ses klonlama kapalı (`audio_prompt_path=None`).
- [x] FSEK 70 yıl kuralı kontrol edildi mi? — kamu malı görseller için ölüm + 70 < 2026;
  CC-BY-SA metinlerde atıf ve değiştirme ibaresi mevcut.
- [x] Testler güncel mi? — Python **55 test / OK**, veri doğrulama **0 hata**,
  Playwright **38 test / geçti** (2 worker, konsol hatası 0); bağlam haritasında kart tıklaması doğrudan makaleyi açıyor, bağlı kayıtlar ayrı düğmede. Arama/gizlilik, opt-in GET/POST gating'i, origin whitelist, hızlı kaydırma ve mobil web testleri eklendi.
- [x] İlk 1000 kayıt ve `refs-*` dosyaları korundu mu? — evet; genişletme yalnızca yeni
  kimliklerle yazdı, mevcut dosyaların üzerine yazılmadı, onarım aracı yalnızca yeni
  kayıtlara dokundu.
- [x] Yeni kayıtlarda kaynak/lisans/permalink denetimi var mı? — evet; yalnızca
  `tr.wikipedia.org`, `oldid` başına tek kayıt, tam permalink ve "Bu içerik
  değiştirilerek kullanılmıştır" ibaresi; lisans kararı cihazda yapılır.
- [x] Yeni cümleler kalite denetiminden geçti mi? — evet; en az 12 kaynak destekli
  cümle, küçük harfle başlayan/wiki markajı/URL artığı olan cümleler atıldı; bozuk
  cümle ve yinelenen `oldid` sayısı 0.
- [x] Arama sorgusu cihazdan çıkıyor mu? — hayır; web ve mobil web görünümünde
  Türkçe kök/eş anlamlı eşleşme yerel dizinde yapılır; `localSearch.js` içinde
  `fetch`, `XMLHttpRequest` veya WebSocket yoktur; testler sorgunun URL/gövdeye
  sızmadığını doğrular.
- [x] Anonim sayaç veri minimizasyonuna uygun mu? — evet; yalnızca `record_id`,
  olay türü, rastgele UUID ve saat dilimi; `extra="forbid"`, tekrar engelleme,
  yerel JSONL, varsayılan kapalı opt-in. IP/sorgu/kimlik/cihaz/konum alanları
  yoktur. Açık rıza olmadan hem POST olayları hem sayaç GET isteği yapılmaz;
  rıza geri çekildiğinde akış durur. API origin'i whitelist ile sınırlıdır.
- [x] Mobil web katmanı yeni veri kaynağı veya LLM çağrısı getiriyor mu? — hayır;
  aynı web uygulaması 375px görünümde çalışır, TTS tarayıcıda `tr-TR` ile
  cihazda çalışır, tek istek yolu whitelist'teki yerel servis olup kullanıcı
  tarafından kapatılabilir. Native paket/mağaza dağıtımı yoktur.
- [x] Wiki istekleri sınırlı mı? — evet; tek eşzamanlı istek, 2,2 sn aralık,
  `Retry-After`, açıklayıcı User-Agent ve repo dışı yeniden üretilebilir disk
  önbelleği; parti başına en fazla 80 istek / 100 kayıt.
- [x] 5000 kayıt hedefi tamamlandı mı? — evet; kademeli partilerle 5000 kayıt /
  5000 onaylı referans, 8 disiplinde 5× orantılı kota, şema/atıf/kalite hatası 0.
  Üretim aracı hedefe ulaşınca durdu; ayrıntı `docs/00-DURUM.md` ve
  `docs/OTURUM-DURUMU.md` dosyalarında.
- [x] GitHub teslimi temiz mi? — `backups/` (yedek geçmişi), native `mobile/`
  kabuğu, `wiki_cache/`, `__pycache__/`, oluşturulmuş `.wav` önbelleği ve
  kullanılmayan yabancı/üçüncü taraf collector kodları kaldırıldı. `.gitignore`
  bağımlılıkları, build çıktılarını, yerel ayarları ve önbellekleri dışlar.
  `.next/` ve `node_modules/` açık test sistemi için diskte durur, git'e girmez.
- [x] Çalışma kodunda kişisel mutlak yol kaldı mı? — hayır; TTS paket
  işaretindeki kullanıcı yolu yerine yalnızca snapshot dizin adı yazılır ve
  işaret dosyası makineden bağımsızdır. Yerel komut notlarındaki Windows
  yolları yalnızca dokümantasyondaki ortam örnekleridir, çalışma verisi değildir.
- [x] Lisans dosyası eklendi mi? — evet; kök `LICENSE` kaynak kodu MIT, arşiv
  içeriğini kayıt bazlı CC BY-SA 3.0/4.0 ve "değiştirilerek kullanılmıştır"
  atıf koşulunu belirtir. İçerik yeniden lisanslanmaz veya "telifsiz" denmez.
- [ ] Hukuki metinler onaylandı mı? — **HAYIR**. KVKK/koşullar/telif formu
  taslak olarak duruyor. Açık kaynak, ticari olmayan ve bilgilendirme amaçlı
  nitelik metinlere işlendi; sorumluluk reddi yasal yükümlülükleri kaldırmaz.
  Popülerlik ölçümü varsayılan kapalı opt-in olarak güncellendi. Gerçek iletişim
  adresi (`[hukuk-iletisim@ornek.org]` placeholder'i) ve hukuki uzman onayı bekleniyor.
- [ ] Üretim yayın onayı alındı mı? — **HAYIR**. Bu olmadan deploy/publication yapılmaz.
