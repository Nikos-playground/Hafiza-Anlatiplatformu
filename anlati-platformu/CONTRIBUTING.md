# Hafıza'ya Katkı Rehberi

Bu belge Hafıza projesine nasıl katkı verileceğini açıklar. Katkılar yerel geliştirme ve onay kuyruğu akışına tabidir; **üretim yayını / prod dağıtımı** bu rehberle otomatik onaylanmaz.

## Temel ilkeler

- `SKILL.md` zorunludur: her görevde önce okunur.
- Her dosya işlemi öncesi zaman damgalı yedek alınır: `backups/yedek-<yyyyMMdd-HHmmss-fff>`.
- Dış veri çekimi, telif kararı, şema değişikliği, çeviri ve prod dağıtımı **ayrı kullanıcı onayı** gerektirir.
- Onay kuyruğu (`approval-queue/`) doğrudan yayın kanalı değildir; denetim izi ve bekleme alanıdır.

## Rol sistemi

Roller `backend/data/roles.json` dosyasında tanımlanır. Kimlik doğrulama (auth) yoktur; roller katkı sürecinin sorumluluk sınırlarını belgeler. API katmanında rol bilgisi kayıtla birlikte saklanabilir, ancak kendi başına yetki yükseltmesi değildir.

| Rol | Yetkiler | Sınırlar |
|---|---|---|
| **katkici** | Öneri gönderme, hata bildirimi, yerel belgeleri iyileştirme, test çalıştırma | Onay kuyruğunu onaylama/reddetme, şema değiştirme, yayın yapma |
| **editör** | Öneriyi/akışı inceleme, içerik taslağı düzenleme, onay kuyruğuna hazırlama, referans gözden geçirme | Telif kararı verme, prod dağıtımı, şema değişikliği, dış kaynak entegrasyonu |
| **denetçi** | Lisans/telif/atıf denetimi, onay kuyruğu kararı kaydı, yayın öncesi kontrol listesi | Kendi başına prod dağıtımı, şema değişikliği, belirsiz içeriği yayına alma |

## Öneri akışı

1. Kullanıcı arayüzündeki **"Öneri Gönder"** düğmesi veya `POST /api/suggestions` kullanılır.
2. Öneri `approval-queue/suggestions/<id>.json` altına `status: pending` olarak yazılır.
3. Editör öneriyi inceler; gerekirse içerik/telif/atıf denetçisi devreye girer.
4. Kabul/red kararı dosya üzerinde kaydedilir; **API otomatik karar vermez**.
5. Kabul edilen öneri, ilgili görevin onayı ve yedeği alındıktan sonra uygulanır.

## Öneri alanları

| Alan | Zorunlu | Açıklama |
|---|---:|---|
| `title` | Evet | Kısa öneri başlığı |
| `suggestion_type` | Evet | `duzeltme`, `yeni-kayit`, `kaynak`, `erisimlilik`, `diger` |
| `summary` | Evet | Ne değişmeli ve neden |
| `related_record_id` | Hayır | Varsa ilgili kayıt kimliği |
| `role` | Evet | `katkici`, `editör`, `denetçi` (varsayılan: katkici) |
| `consent` | Evet | Anonim saklama rızası |

IP adresi, e-posta, ad-soyad veya oturum kimliği saklanmaz.

## Yerel geliştirme

```powershell
# Backend testleri
cd C:\Users\Emre\Documents\Hafıza\anlati-platformu
$py = 'C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
& $py -B -m unittest discover -s tests -p "test_*.py"

# Frontend
cd frontend
npm run dev

# Servis API (8001)
& $py -B -u ..\..\..\AppData\Local\Temp\opencode\hafiza-gorev8\start_service.py
```

## Kod katkısı kuralları

- Mevcut stil ve dosya düzenine uyun; gereksiz yeniden adlandırma yapmayın.
- Okuma deneyimi kurallarını koruyun: `.core-sentence`, `.detail-toggle`, `.reference-item` vb. seçicileri bozmayın.
- Test ekleyin: yeni Python davranışı için `tests/test_*.py`, arayüz davranışı için Playwright.
- Onay gerektiren bir kapıyı tetikliyorsanız işi durdurun ve kullanıcı onayı isteyin.

## Reddetme / kabul kayıtları

- Öneri red/kabul notları ilgili kuyruk dosyasına yazılır.
- Yayın dışı bırakılan içerik `docs/rejections/` altına gerekçeyle kaydedilir.
- Telif durumu belirsiz içerik `approval-queue/tr-disi/` veya `approval-queue/wikipedia-fair-use/` altından çıkarılmaz.
