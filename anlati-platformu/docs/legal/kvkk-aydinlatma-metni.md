# KVKK Aydınlatma Metni (Taslak)

> **TASLAK — HUKUKİ ONAY GEREKİR.** Bu metin bilgilendirme amaçlı taslaktır; hukuki danışmanlık değildir. Yayınlanmadan önce bir hukuk uzmanı tarafından gözden geçirilmelidir.

**Son güncelleme:** 30.11.2026  
**Veri sorumlusu:** Hafıza / Anlati Platformu (yerel önizleme aşaması)  
**İletişim:** [hukuk-iletisim@ornek.org] *(yayın öncesi doldurulmalı)*

## 1. Amaç

Bu metin, Hafıza platformunda geri bildirim, öneri, telif şikayeti formları ve isteğe bağlı anonim popülerlik olayları aracılığıyla işlenen veriler hakkında 6698 sayılı Kişisel Verilerin Korunması Kanunu (“KVKK”) kapsamında bilgilendirme yapmak için hazırlanmıştır.

**Proje niteliği:** Hafıza açık kaynaklı, ticari olmayan, yalnızca bilgilendirme ve okuma alışkanlığı kazandırma amaçlı bir projedir. Reklam, satış, üyelik ve ücretli hizmet yoktur. Bu nitelik, aşağıda sayılan işlemlerin KVKK'ya tabi olmadığı anlamına gelmez; sorumluluk reddi yasal yükümlülükleri ortadan kaldırmaz.

## 2. İşlenen veri kategorileri

| Form | İşlenen alanlar | İşlenmeyenler |
|---|---|---|
| Geri bildirim | Anlaşılırlık puanı (1–5), kademeli erişim puanı (1–5), isteğe bağlı yorum, sayfa yolu, zaman damgası, açık rıza | IP adresi, ad-soyad, e-posta, tarayıcı parmak izi |
| Öneri | Başlık, tür, açıklama, rol, ilgili kayıt kimliği, sayfa yolu, zaman damgası, açık rıza | IP adresi, ad-soyad, e-posta |
| Telif şikayeti | Şikayet eden iletişim bilgisi (e-posta/ad - formda verilen), şikayet edilen URL/kayıt, açıklama, iyi niyet beyanı, zaman damgası | Gereksiz hassas veri; yalnızca şikayetin incelenmesi için gerekli bilgiler |
| Anonim popülerlik (açık rızaya bağlı) | Rastgele kurulum UUID'si, kayıt kimliği, olay türü (`view`/`open`/`listen`), saat hassasiyetinde zaman dilimi | IP, arama sorgusu, ad-soyad, e-posta, cihaz adı, konum, okuma geçmişi; açık rıza verilmeden veya rıza geri çekildikten sonra hiçbir GET/POST isteği yapılmaz |

> Not: Telif şikayetinde iletişim bilgisi, şikayete geri dönüş ve hukuki yükümlülükler nedeniyle işlenebilir; bu alan ayrı hukuki değerlendirme gerektirir.

## 3. İşleme amaçları ve hukuki sebepler

- **Geri bildirim/öneri:** Platform deneyimini iyileştirmek — KVKK m.5/1 açık rıza.
- **Telif şikayeti:** Telif ihlali iddiasını incelemek, gerekli kaldırma/düzeltme sürecini yürütmek — KVKK m.5/2 hukuki yükümlülüğün yerine getirilmesi ve/veya veri sorumlusunun meşru menfaati (uzman değerlendirmesi gerekir).
- **Anonim popülerlik:** Öneri sıralamasında yalnızca toplulaştırılmış sinyal kullanmak — KVKK m.5/1 açık rıza. Uygulama **varsayılan kapalı (opt-in)** başlar; Hukuki panelinden açık rıza verilmeden hiçbir istek yapılmaz. Rıza aynı panelden her zaman geri çekilebilir; geri çekme sonrası GET ve POST akışı durur. Açık rızanın metin ve saklama yönünden yeterliliği hukuki uzman onayına tabidir.

## 4. Saklama süreleri (taslak)

| Veri | Önerilen saklama | Not |
|---|---:|---|
| Geri bildirim | 6 ay | Toplulaştırılmış metrikler anonim kalır |
| Öneri | Karar sonrası 1 yıl | Denetim izi olarak kuyrukta kalabilir |
| Telif şikayeti | 3 yıl | Hukuki yükümlülük ve zamanaşımı değerlendirmesi gerekir |

Kesin süreler hukuk uzmanı tarafından belirlenmelidir.

## 5. Aktarım

Veriler yerel dosya sisteminde (`backend/api/data`, `approval-queue/`) saklanır. Bu sürümde üçüncü taraf bulut hizmetine aktarım **yoktur**; arama sorgusu cihazdan çıkmaz, popülerlik olayları yalnızca açık rıza sonrası whitelist'teki yerel servise gönderilir. PostgreSQL adaptörü etkinleştirilirse veri işleyen/sunucu konumu ayrıca değerlendirilmelidir.

## 6. İlgili kişi hakları

KVKK m.11 kapsamında başvurarak; işlenip işlenmediğini öğrenme, düzeltme, silme, işleme itiraz, zararın giderilmesini talep etme haklarına sahipsiniz. Başvurular yayın öncesi belirlenen iletişim kanalına yapılmalıdır.

## 7. Güvenlik tedbirleri (taslak)

- IP/kimlik alanları geri bildirim ve önerilerde toplanmaz.
- Onay kuyruğu yayın kanalı değildir.
- Erişim kontrolü ve loglama üretim ortamında ayrıca tanımlanmalıdır.

## 8. Onay

Bu taslak prod yayını veya hukuki uyum beyanı yerine geçmez. Yayın öncesi hukuk uzmanı onayı zorunludur.
