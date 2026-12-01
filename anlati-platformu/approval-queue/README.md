# Onay Kuyruğu (approval-queue)

Onay bekleyen içeriklerin bekletildiği alan; **otomatik yayın yapılmaz**.
`graph_api.py` yalnızca `backend/data-model/approved/` altındaki dosyaları okur; bu klasör asla API'ye sunulmaz.

## Alt klasörler

| Klasör | İçerik | Durum |
|---|---|---|
| `references/` | Referans önerileri (`refs-*.json`) | 12 dosya `status: pending` |
| `tr-disi/` | Telif durumu "belirsiz" içerikler | Boş (yalnızca README) |
| `wikipedia-fair-use/` | Adil kullanım değerlendirmesi gereken içerikler | Boş (yalnızca README) |
| `suggestions/` | Kullanıcı önerileri (`sug-*.json`) | GÖREV 11; `POST /api/suggestions` yazabilir, `status: pending` |
| `complaints/` | Telif/atıf şikayetleri (`cmp-*.json`) | GÖREV 12; `POST /api/complaints` yazabilir, `status: pending` |
| `pipeline/` | Pipeline adım onay kayıtları | GÖREV 10; `event_pipeline.py run/approve` yönetir |

## `references/` dosyalarının durumu (23.11.2026)

Kuyruktaki 12 dosyanın tamamı `status: pending` olarak korunur; bu bir **denetim izidir**.
Bunlardan 11'i için `backend/data-model/approved/refs-*.json` altında `status: approved` kopyaları oluşturuldu
(kullanıcı onayı: referansların **yerel gösterimi**). `refs-sample-matbaa-1450.json` özgün örnektir;
kopyası `refs-sample-matbaa-1450-v2.json` olarak da kuyrukta durur.

| Dosya | Yerel onaylı kopya |
|---|---|
| `refs-bi-sheng-1040.json` | ✅ |
| `refs-gobeklitepe-mo9600.json` | ✅ |
| `refs-gutenberg-bible-1455.json` | ✅ |
| `refs-halley-1705.json` | ✅ |
| `refs-ilahi-komedya-1321.json` | ✅ |
| `refs-jikji-1377.json` | ✅ |
| `refs-organon-mo4.json` | ✅ |
| `refs-printed-newspaper-700.json` | ✅ |
| `refs-sample-matbaa-1450.json` | ✅ (`-v2` kopyası üzerinden) |
| `refs-tanzimat-1839.json` | ✅ |
| `refs-woodblock-593.json` | ✅ |

## Kurallar

- Kuyruk dosyası değiştirilerek **doğrudan** onaylı klasöre taşınmaz; kopyalanır ve `status` alanı `approved` yapılır.
- `license_verified: false`, `fair-use` veya `belirsiz` içerik bu kuyruktan çıkmaz.
- Yerel gösterim onayı, üretim yayını onayı **değildir**. Prod dağıtımı için ayrı onay gerekir.
- Dosya işlemleri öncesi zaman damgalı yedek alınır: `C:\Users\Emre\Documents\Hafıza\backups\yedek-<yyyyMMdd-HHmmss-fff>`.
