# Hafıza — Oturum Durumu (devam dosyası)

> Son kayıt: **30.11.2026** (5000 kayıt doğrulandı §1G; arama/sayaç §1H; kaydırma, mobil web ve GitHub temizliği §13; hukuki öneriler §14)
> Bu dosya, sonraki oturumda kaldığımız yerden devam etmek içindir.
> Bağlayıcı kurallar: [`../SKILL.md`](../SKILL.md). Onay geçmişi: [`00-DURUM.md`](00-DURUM.md).
> Burada verilen sayılar doğrulanmış çalışma anlık görüntüsüdür.

---

## 1. Şu anki durum (özet)

| Öğe | Durum |
|---|---|
| Proje kökü | `C:\Users\Emre\Documents\Hafıza` |
| Uygulama kökü | `C:\Users\Emre\Documents\Hafıza\anlati-platformu` |
| `Hafıza` ve `niko` | Ayrı projeler; **`niko` hiçbir zaman değiştirilmedi** |
| Git | Depo değil; sürüm kontrolü yok, yedekler klasör bazlı |
| Onaylı kayıt / referans | **5000 / 5000** (ilk 1000 korundu + 4000 yeni; `refs-*` hariç / `status: approved`) |
| Ayrıntı cümlesi | **159466** (kayıt başına en fazla 50 benzersiz, kaynak destekli; yeni kayıtlar en az 12) |
| Atıf | 4954 farklı `oldid`; tam permalink + "Bu içerik değiştirilerek kullanılmıştır" |
| Graf | **5000 düğüm / 17929 benzersiz kenar**; bağlam haritasında disiplin + yıl filtresi |
| Cihaz içi arama | Web arayüzünde Türkçe kök/eş anlamlı arama; sorgu hiçbir yere gönderilmez |
| Anonim popülerlik | `POST/GET /api/popularity`; yalnızca 4 alan, tekrar engelleme, varsayılan kapalı opt-in; rıza yokken GET/POST yok; öneri gerekçesinde görünür |
| Mobil | Native/Expo hedefi kaldırıldı; aynı web uygulaması 375px görünümde kullanılır |
| Testler | **55 Python / 55 OK**, **38 Playwright / geçti**; veri doğrulama 0 hata |
| Disiplinler | din 500, tarih 800, bilim 750, edebiyat 700, sosyoloji 650, antropoloji 600, felsefe 500, mantik 500 |
| Sunucular | `0.0.0.0:8000`, `0.0.0.0:8001`, `0.0.0.0:3000` çalışıyor (27.11.2026; ayrık süreçler) |
| Android görüntüleme | `http://192.168.0.26:3000` — aynı Wi-Fi, VPN/mobil veri kapalı. IP değişirse `Get-NetIPAddress` ile yeniden okunur; API host'u otomatik türetilir |
| TTS | Uzun metinlerde Web Speech API cümle kuyruğu; periyodik `pause/resume` yok, 30 sn gerçek donma kurtarma, cümle vurgusu `onstart` ile. Kısa metinlerde yerel Chatterbox; klonlama kapalı |
| Üretim / dağıtım | ❌ Yapılmadı, onay da verilmedi |
| Dış kaynak / çeviri | Yalnızca tr.wikipedia.org; yabancı dil kaynağı yok, çeviri yok |

---

## 1A. 26.11.2026 — 1000 konu genişletmesi (son oturum)

- Kullanıcı onayı: yalnızca izinli kamu malı veya CC-BY-SA-3.0/4.0 veri (“telifsiz” ifadesi kullanılmaz); kaynak + `oldid` + permalink + "Bu içerik değiştirilerek kullanılmıştır" ibaresi zorunlu; mevcut İslamî kayıtlar Din'e taşındı; cümle hedefi "mümkünse 50".
- Kaynak: yalnızca `tr.wikipedia.org`. Düz metin `extract` yetersiz kaldığı için ham wikitext (`rvprop=content`) önbelleğe alındı; 1337 başlık, 1359 `oldid`, 1359 ham metin.
- Sonuç: **1000 kayıt / 1000 onaylı referans / 33.596 ayrıntı cümlesi**; 954 farklı `oldid`; graf **1000 düğüm / 5067 benzersiz kenar**.
- Disiplinler: din 100 (İslam tarihi konuları dahil), tarih 160, bilim 150, edebiyat 140, sosyoloji 130, antropoloji 120, felsefe 100, mantık 100. Bağlantılar ortak kavram + disiplin + dönem yakınlığıyla kuruldu.
- 141 eski kaydın tamamı (`sample-matbaa-1450`, `jikji-1377`, `halley-1705`, `gobeklitepe-mo9600` dahil) kimliği, özel alanları ve referans dosyaları korundu.
- Cümle sayısı kaynak metne göre değişiyor: 428 kayıtta 50 cümle; daha kısa maddelerde `detail_sentence_note` ile gerekçe kaydı var; tekrar/likalite için 50'ye zorlanmadı.
- Arayüz: Din filtresi/renk tonları, 50'lik sayfalama, TTS sırasında okunan cümlenin renklenmesi (`onboundary`/`ontimeupdate`).
- Doğrulama: **50/50 Python**, **20/20 Playwright** (2 worker, 10 sn bekleme), `/graph.json` 1000 düğüm / 5067 kenar / 100 Din.
- Yedekler: `backups\yedek-20261126-170015-1101` (ilk deneme), `backups\yedek-20261126-170235-1101`, `backups\yedek-20261126-170631-1101` (son yazılış öncesi). Üretim dağıtımı **yapılmadı**.

---

## 1B. 26.11.2026 — bildirilen iki arayüz hatası

- **Kapak kaydırması:** mobilde `scroll-snap-type: y mandatory` ve `scroll-snap-stop: always` küçük kaydırmaları aynı kapağa geri çekiyor, kart yüksekliği ile kutu yüksekliği uyuşmadığı için font/yerleşim titremesi görünüyordu. `proximity` hizalamasına geçildi, `scroll-snap-stop` kaldırıldı, kart yüksekliği kaydırma kutusuna göre sabitlendi, hover efekti yalnızca `hover: hover` cihazlara bırakıldı ve okuyucu kaydırması `requestAnimationFrame` ile tekillendi.
- **Makale içi "Sesli oku":** 50 cümlelik metin tek Chatterbox çağrısında modelin konum gömme sınırını aşıyor ve `500` dönüyordu. Frontend 800 karakter üzeri metinleri tarayıcı sesine (Web Speech API) aktarıyor; backend `split_text()` ile uzun metni cümle/kelime sınırından 700 karakterlik parçalara bölüp WAV'ları kısa sessizlikle birleştiriyor. Cümle vurgusu için ayırıcı ve metin eşlemesi de düzeltildi.
- **Ek düzeltme (aynı gün, ikinci bildirim):** kullanıcı "ana sayfaya tıklayınca en başa almalı" ve "sesli oku hâlâ doğru çalışmıyor" dedi. `frontend/lib/scroll.js` eklendi; breadcrumb "Ana Sayfa", mobil "Keşfet", panel "Keşfe dön" ve makaledeki "Kronolojiye dön" okonumu sıfırlıyor. Tarayıcı sesi 240 karakterlik parçalara bölünüp `onend` zinciriyle okutuluyordu.
- **Üçüncü bildirim (aynı gün):** kullanıcı mobilde okumanın yarıda donup devam etmediğini, tek kaydırmanın 2-3 satıra atladığını ve cümle vurgusunun hâlâ çalışmadığını belirtti.
  - `frontend/lib/usePagedScroll.js` eklendi: kapak ızgarası ve kapak okuyucu yerel kaydırmayı devralıyor; tekerlek/dokunma hareketi başına tam bir kart ilerleniyor, animasyon bitene kadar (650 ms) yeni hareketler yok sayılıyor. Dokunma (tap) kaydırma sanılıp `preventDefault` ile iptal edilmiyor; yalnızca gerçek kaydırma (10 px üzeri) engelleniyor. Bu sayede kart tıklaması da çalışıyor.
  - `TtsControls.jsx` önce parçaları elle ilerletiyordu; mobil tarayıcıda `speaking/pending` durumlarının yanlış okunması atlama ve durmaya yol açtı. Yaklaşım değiştirildi: cümle cümle (uzun cümleler 240 karakterlik dilimlerle) kuyruk kuruluyor ve **tamamı tarayıcının kendi `speechSynthesis` kuyruğuna veriliyor**. Sıralama ve `onend` artık tarayıcıda; elle ilerletme/zaman aşımıyla atlama yok. Vurgu her parçanın `onstart` olayında işaretleniyor.
  - Kullanıcı Android/iOS Chrome’da “8 kelime oku, sus, yeniden başla” döngüsünü bildirdi. Canlı ölçümde bu döngünün 10 saniyelik `pause/resume` nabzı ve 5 saniyelik donma denetimi tarafından üretildiği görüldü. İkisi de kaldırıldı: normal akışta **hiçbir `pause`/`resume`/`cancel` çağrısı yapılmıyor** (yalnızca başlangıçta bir kez `cancel`). Donma denetimi 30 saniyeye çıkarıldı ve yalnızca gerçek ilerleme yoksa kaldığı cümleyi yeniden kuyruğa alıyor. Sunucu tarafında 150 karakterlik ses üretimi ~18-20 saniye sürdüğü için Chatterbox’a geçiş mümkün değil; tarayıcı sesi korunuyor.
  - Vurgunun kaybolma nedeni de bulundu: kapak okuyucuda özet metin biraz sonra yüklendiğinde `useEffect` vurguyu sıfırlıyordu. Metin değişimi artık oynatma sırasında vurguyu temizlemiyor. Makalede okunan ilk parça (çekirdek cümle) artık sayfa üstündeki özet metninde de vurgulanıyor; `DetailPanel` aktif cümle numarasını sayfaya iletiyor.
  - Doğrulama: **51/51 Python**, **27/27 Playwright**; yeni regresyonlar tek kaydırma = tek kart, dokunmanın iptal edilmemesi, cümle vurgusunun kapak/ayrıntı panelinde sürmesi, normal okumada `pause/resume` yapılmaması ve utterance sessizce durduğunda devam edilmesi. Canlı tarayıcıda `fransiz-1789` makalesinde 53 parça kuyruğa verildi; 30 saniye boyunca `pause=0`, `resume=0`, `cancel=1` (yalnızca başlangıç), vurgu üç cümleye sırayla geçti, `/api/tts` isteği yapılmadı ve konsol hatası oluşmadı. Üretim dağıtımı **yapılmadı**.
- **Dördüncü bildirim (aynı gün):** kullanıcı mobilde makale sayfasındaki bağlantı bloğunun özetin hemen altında görünmesini istemedi; "Devamını Oku" sonrası sayfanın en altına alınmasını istedi.
  - `pages/event/[id].jsx`: `connection-section` artık `DetailPanel` ve öneri bölümünden sonra, `footer` öncesinde render ediliyor; detay kapalıyken `is-collapsed` sınıfı ekleniyor.
  - `styles/reading.css`: 600 px altında `.connection-section.is-collapsed { display: none; }`. Özet mobilde bağlantı haritasıyla bölünmüyor; detay açılınca blok en altta görünüyor.
  - `tests/interface.spec.js`: 375 px'te kapalıyken gizli, detay açılınca görünür ve detay ile footer arasında kaldığı regresyonu eklendi.
  - Doğrulama: **51/51 Python**, **28/28 Playwright**. Üretim dağıtımı **yapılmadı**.
- **Beşinci bildirim (aynı gün):** kullanıcı bağlantı haritasını kaydırınca düğümlerin iç içe girdiğini, çizgilerin kırılıp karıştığını bildirdi; disiplinlerin seçilebilir ve aktif tikli olmasını, yıl aralığı ve/veya okunan makaleye göre şekillenen modern bir arayüz istedi. Kullanışsızlık değerlendirmesi sonucu **özellik rafa kaldırılmadı**; 1000 kayıt / 5067 kenar verisi korundu, kırık görsel şema kaldırıldı.
  - `frontend/components/ContextMap.jsx` eklendi: masaüstü ve mobil tek bileşeni kullanıyor. Kullanıcının sıraladığı 8 disiplin (Tarih, Antropoloji, Felsefe, Mantık, Edebiyat, Sosyoloji, Bilim, Din) `aria-pressed` + görünür ✓ ile seçiliyor; "Tümü" seçimi sıfırlıyor. Üstte başlangıç/bitiş yıl kaydırıcıları ve sonuç özeti var. "Okunan kayda göre" anahtarı `localStorage.hafiza_viewed` içindeki son kaydı merkez alıp komşularını gösteriyor; kapalıyken tüm arşiv süzülüyor. Kart seçilince bağlı kayıtlar altta link listesi olarak çıkıyor. Kenar çizimi/yatay kaydırma yok.
  - `pages/index.jsx` hem masaüstü SVG grafiğini hem mobil gezgini bu bileşene bağladı; `ArchiveExplorer.jsx` içindeki `GraphNetwork` ve `MobileArchive.jsx` içindeki `MobileNetwork` ölü kodları ve ilgili CSS kuralları kaldırıldı.
  - `tests/interface.spec.js`: disiplin sırası/aktif tik, yıl aralığı filtresi, seçili kaydın bağlantıları, 375 px'te taşma olmaması ve SVG grafiğin kalmadığı regresyonları eklendi.
  - Doğrulama: **51/51 Python**, **29/29 Playwright**. Konsol hatası yok. Üretim dağıtımı **yapılmadı**.

---

## 1C. 27.11.2026 — ağ değişimi ve zaman tünelinin kaldırılması

- Kullanıcı ağ altyapısının/iplerin değiştiğini bildirdi. 3000/8000/8001 yeniden başlatıldı;
  LAN adresi `192.168.1.102` oldu ve üç port da `200` döndü. Arka plan kabuğuna bağlı
  süreçler 120 sn zaman aşımında kapandığı için servisler `Start-Process` ile ayrık başlatıldı
  (§2'ye eklendi).
- Kullanıcı, bağlam haritası ile zaman tünelinin neredeyse aynılaşmasını gerekçe göstererek
  zaman tüneli kavramının tamamen kaldırılmasını istedi.
  - `ArchiveExplorer.jsx`: `TimelineRail` ve ona özel `shortTitle` kaldırıldı.
  - `pages/index.jsx`: ayrı "Zaman tüneli" bölümü silindi; masthead metni, breadcrumb
    ("Keşfet"), "Kayıt dizini" başlığı ve bölüm numaraları güncellendi.
  - `pages/event/[id].jsx`: komşu rayı yerine sade bir `.connection-list` link listesi;
    geri bağlantısı "Ana sayfaya dön" oldu.
  - `styles/reading.css`: tüm `.timeline-*` kuralları ve mobil dönem atlama stilleri silindi.
  - `_app.jsx` meta açıklaması ve test adları/adresleri güncellendi. Referans bağlantısı
    testleri artık `.reference-link` kapsamında; yeni bağlantı listesiyle aynı başlık
    iki kez eşleşmiyor.
- Doğrulama: **51/51 Python**, **29/29 Playwright**; kaynak dosyalarda `timeline`/
  `kronoloji`/`zaman tüneli` izi yok, 375 px'te taşma yok. Üretim dağıtımı **yapılmadı**.

---

## 1D. 28.11.2026 — bağlam haritasında kart tıklaması

- Kullanıcı, bağlam haritasındaki bir kayda tıkladığında makalenin açılmadığını bildirdi.
  Kart yalnızca seçim yapıyordu; makale bağlantısı alttaki detay panelindeydi.
- `ContextMap.jsx`: kart artık `/event/{id}` adresine giden bir `Link` içeriyor; karta
  dokunmak makaleyi doğrudan açıyor. Bağlı kayıtlar önizlemesi korundu: kartın altındaki
  “Bağlı kayıtlar / Bağlı kayıtları gizle” düğmesi detay panelini açıp kapatıyor.
- `reading.css`: kart kabı `div`, açılış bağlantısı ve küçük bağlantı düğmesi için stiller eklendi.
- `pages/index.jsx`: bölüm açıklaması yeni davranışa göre güncellendi.
- `tests/interface.spec.js`: kartın makaleye gittiğini doğrulayan yeni regresyon eklendi;
  detay paneli ve mobil sekme testleri yeni düğme seçicisine uyarlandı; 593 kaydı testindeki
  referans bağlantıları `.reference-link` kapsamına alındı.
- Canlı doğrulama: `http://localhost:3000` üzerinde ilk kart (`islam-tarihi`) tıklandı,
  `/event/islam-tarihi` açıldı, başlık ve detay düğmesi göründü, konsol hatası yok.
- Doğrulama: **30/30 Playwright**. Python tarafında değişiklik yok. Üretim dağıtımı **yapılmadı**.

---

## 1E. 28.11.2026 — tek kişilik dış erişim

- Kullanıcı, arkadaşının yerel sistemi görmesi için dışarıdan erişim istedi; yöntem olarak
  hesapsız Cloudflare Protected Quick Tunnel seçildi. `cloudflared 2026.11.2`,
  `C:\Users\Emre\AppData\Local\Temp\opencode\cloudflared.exe` altına indirildi.
- Tünel komutu: `cloudflared tunnel --url http://localhost:3000 --allowed-mail ruhitemel06@gmail.com`
- Geçici adres: **https://pci-suspected-poker-collar.trycloudflare.com**
- Yalnızca `ruhitemel06@gmail.com` adresine tek kullanımlık kod gönderiliyor; doğrulama
  `curl -I` ile kontrol edildi ve istek `302` ile `login.trycloudflare.com` adresine yönleniyor.
  Başka e-posta ile giriş yapılamaz. Bu bir prod dağıtımı değil, geçici önizleme erişimidir.
- Süreç ayrık başlatıldı (PID 5052); loglar `cloudflared-hafiza.out.log` /
  `cloudflared-hafiza.err.log`. Makine yeniden başlarsa veya süreç kapanırsa adres değişir;
  yeniden başlatılıp log'dan yeni URL okunmalı.
- **Erişim hatası ve düzeltmesi:** arkadaşının denemesinde tünel log'u
  `_next/webpack-hmr` için `malformed HTTP response "Unauthorized"` verdi. Sebep: Next 15.5
  dev sunucusu, tünel domain'inden gelen cross-origin websocket'i engelliyordu. Ayrıca
  `origin.js` API adresini `https://<tunnel>:8000` üretiyordu; tünel sadece 3000'u geçiriyor.
  - `next.config.js`: `allowedDevOrigins` içine tünel host'u eklendi; development rewrites
    ile `/graph.json` + `/events/*` → 8000, `/api/*` → 8001 aynı domain'e alındı.
  - `frontend/lib/origin.js`: `*.trycloudflare.com` için API origin'i port eklemeden döndürülüyor.
  - Next dev yeniden başlatıldı. Doğrulama: Host=tunnel ile `/graph.json` 200, websocket
    `101 Switching Protocols`, tünel kökü hâlâ `302` ile Access login'e yönleniyor.
  - Arkadaşının sekmeyi yenilemesi yeterli; eski sekmede HMR hatası kalmış olabilir.
- **Kapatma (kullanıcı isteği):** dış erişim sorun çıkardığı için tünel süreci (PID 5052)
  durduruldu; `20241` metrics portu kapandı ve `trycloudflare.com` adresi artık çalışmıyor.
  Yerel servisler (`3000/8000/8001`) açık kaldı. `next.config.js` ve `origin.js`'deki tünel
  uyumu geçici ayar olarak duruyor; yeni bir tünel açılırsa host adresi güncellenmeli.

---

## 1F. 28.11.2026 — kademeli içerik genişletmesi (5000 hedefi)

- Kullanıcı isteği: 1000 onaylı kayıt korunarak, Wiki tarafında sorun çıkarmadan,
  her açılışta yavaş yavaş tane tane ekleme; hedef toplam **5000 kayıt**, hepsi
  uygulama paketinde (kademeli indirme yok).
- Kota: mevcut 1000'in **5× orantılı** hedefi — din 500, tarih 800, bilim 750,
  edebiyat 700, sosyoloji 650, antropoloji 600, felsefe 500, mantik 500.
- Araç: `backend/content-expansion/`. `WikiClient` yalnızca `tr.wikipedia.org`,
  tek eşzamanlı istek, 2,2 sn aralık, `Retry-After`, açıklayıcı User-Agent ve disk
  önbelleği kullanır. `build_batch.py --dry-run`, `--confirm`, `--limit ≤100`,
  yazımdan önce yedek, şema + yayın kapısı ve `refs-*` üretimi yapar; var olan
  dosyaların üzerine yazılmaz.
- Kaynak disiplin havuzları kategori ağacı + kontrollü arama sorgularıdır
  (`category_pools_v5`). Eser maddeleri, eğlence/oyun/spor kişileri ve disiplinle
  uyuşmayan başlıklar filtrelenir.
- Cümle kalitesi: yeni kayıtta en az 12, en fazla 50 kaynak destekli cümle;
  küçük harfle başlayan, wiki markajı/URL/ISBN artığı taşıyan cümleler atılır.
  `repair_records.py` yalnızca yeni kayıtları yerel olarak onarır/kaldırır, ilk
  1000 kayda ve `refs-*` dosyalarına dokunmaz; bağlı referanslar yeniden üretilir.
- Konu filtreleri sıkılaştırıldı: `mantik` sözcük eşlemesi kelime sınırlarıyla
  sınırlandı (önce "akıl/kanıt/mantık" alt dizileri yanlış eşleşiyordu); başlık
  engelleyicisi spor, ödül, festival, havayolu, televizyon vb. kalıpları da kapsıyor.
  Tespit edilen 80+ disiplin dışı/eğlence-eseri kaydı `repair_records.py` ile kaldırıldı.
  `choose_disciplines()` artık parti büyüklüğünü kalan kota farkıyla sınırlıyor;
  5000 hedefi aşılmaz.
- Her partiden sonra: kayıt/ref sayısı eşitliği, şema hatası 0, yetim referans 0,
  yinelenen `oldid` 0, bozuk cümle 0, disiplin dağılımı ve `/graph.json` kontrolü.
  Güncel sayılar §1 tablosundadır; partiler tamamlanmadan üretim yayını yapılmaz.

---

## 1G. 29.11.2026 — 5000 kayıt tamamlandı

- Kademeli partiler 1000 → 5000’e ulaştı: ilk 1000 kayıt ve onaylı `refs-*`
  dosyaları değişmeden korundu, yeni kayıtlar yalnızca yeni kimliklerle yazıldı.
- `mantik` kota açığı için kategori havuzu 28’den 65 kaynağa çıkarıldı (paradoks,
  olasılık, aksiyom, matematiksel mantık, otomat/hesaplanabilirlik vb.); aynı turda
  elektronik/spor/eser/eğlence artıkları `TITLE_BLOCKLIST` ve `OFF_TOPIC` ile ayıklandı.
  Toplam 46 + 17 disiplin dışı yeni kayıt `repair_records.py` ile kaldırılıp yerine
  aynı kotada nitelikli kayıtlar eklendi; ilk 1000’e dokunulmadı.
- Son doğrulama: **5000 kayıt / 5000 referans** (hepsi `status: approved`),
  `validate_for_publication` hatası **0**, yetim referans **0**, yinelenen
  `oldid` **0**, bozuk cümle **0**, yeni kayıtlarda en az **12** cümle,
  toplam **159466** kaynak destekli cümle, **4954** farklı `oldid`.
- Disiplin dağılımı hedefle birebir: din 500, tarih 800, bilim 750, edebiyat 700,
  sosyoloji 650, antropoloji 600, felsefe 500, mantik 500.
- `/graph.json`: **5000 düğüm / 17929 benzersiz kenar**. Üretim aracı kotaya
  ulaşınca yeni kayıt eklemeyi durdurdu.
- Testler: **51/51 Python**, **30/30 Playwright** (2 worker). 5000 kayıtla bağlam
  haritasının ilk kartı değiştiği için kart tıklama testi artık graf verisi
  yüklenene kadar bekliyor; sabit başlık varsayımı kaldırıldı.
- Yedekler: her yazım/onarım öncesi `backups\yedek-*-4000-expansion`, son olarak
  `backups\yedek-20261129-002514-116146-5000-dokuman-test`.
  Üretim dağıtımı **yapılmadı**; yayın onayı bekleniyor.

---

## 1H. 29.11.2026 — cihaz içi arama, anonim sayaç ve Expo kabuğu

> Not: Expo/React Native kabuğu aynı gün kullanıcı kararıyla kaldırıldı (§13).
> Aşağıdaki kabuk maddeleri yapılmış işin kaydıdır; teslim kapsamında değildir.

- **Web araması:** `frontend/lib/localSearch.js` mevcut `/graph.json` düğümlerinden
  cihazda dizin kurar; Türkçe küçük harf/kök, yerel eş anlamlı grupları ve tek
  yazım hatası eşleşmesi kullanır. Sorgu için `fetch`, LLM veya uzak arama
  çağrısı yoktur. `SearchResults.jsx` sonuçları “neden eşleşti” gerekçesiyle
  gösterir; arama bağlam haritasını, kapakları ve dizini süzler; 375 px'te taşma
  yoktur.
- **Anonim popülerlik:** `backend/api/schemas.py` şeması `extra="forbid"` ile
  yalnızca `record_id`, `event`, `installation_id`, `time_bucket` kabul eder;
  IP/sorgu/kimlik/cihaz/konum alanları reddedilir. `popularity.py` yerel JSONL'ye
  yazar, aynı dörtlüyü tekrar saymaz ve özet çıkarır. İstemci rastgele UUID ve
  saat hassasiyetinde zaman dilimi üretir; Hukuki panelindeki opt-out kalıcıdır
  ve açıkken hiçbir istek yapılmaz. `InterestSection` artık bağlantı + disiplin
  köprüsü + yerel okuma + anonim popülerlik + yenilik sinyallerini birleştirir;
  her kartta “Neden: …” gerekçesi vardır.
- **Expo/React Native kabuğu:** `anlati-platformu/mobile/` altında yerel bir
  kabuk kuruldu. `scripts/build_mobile_data.py` onaylı dizinden 5000 kayıt,
  5000 düğüm, 17929 kenar ve kimlik dizini üretir; kaynak dosyalara yazmaz,
  bekleyen kayıt almaz, parmak izi tutar. Arama `src/localSearch.js` ile tamamen
  cihazda; TTS `expo-speech` ile cümle cümle; okunan cümle vurgusu `onStart` ile
  güncellenir; tercihler AsyncStorage'da.
  Web isteği yalnızca kullanıcı ayarladığı localhost/özel ağ adresinin 8001
  portundaki `/api/popularity` yoluyla sınırlıdır. Yeni veri kaynağı, yabancı dil
  veya LLM çağrısı eklenmedi. `npm install` ve dağıtım yapılmadı.
- **Doğrulama:** O dönem Python **61/61 OK** (yeni `test_popularity.py` ve
  `test_mobile_bundle.py` dahil; TTS vurgusunun `onStart` ile başladığı da testli;
  `test_mobile_bundle.py` native kabukla birlikte §13'te kaldırıldı),
  Playwright **34/34 geçti** (yeni
  `search-popularity.spec.js` dahil). Yeni
  `backend/content-expansion/verify_archive.py` **0 hata** verdi: 5000/5000 kayıt,
  159466 cümle, 4954 farklı ana `oldid`; 35 `oldid` ilk 1000 ile yeni kayıtlar
  arasında paylaşılıyor (ilk 1000 korundu; tek kayıt içinde yineleme yok).
  `node scripts/check_local_search.mjs` eş anlamlı/kök/normalizasyon ve ağ kodu
  yokluğunu doğruladı. Expo JS/JSX dosyaları Babel ayrıştırıcısıyla sözdizimi
  açısından kontrol edildi. Eski geçici `verify_final.py` 30 cümle varsayımı
  taşıdığı için kullanılmıyor.
- **Yedekler:** kod/doküman öncesi `backups\yedek-20261129-003057-483230-arama-popularite`
  ve `backups\yedek-20261129-004320-562176-mobil-kabuk`.
  Üretim dağıtımı **yapılmadı**; yayın onayı hâlâ bekleniyor.

---

## 2. Sunucuları yeniden başlatma

```powershell
$py   = 'C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
$root = 'C:\Users\Emre\Documents\Hafıza\anlati-platformu'

# 8000 — graf API (0.0.0.0:8000, LAN erişimi açık)
& $py -B "$root\backend\start_graph_api.py"

# 8001 — geri bildirim / TTS servisi (0.0.0.0:8001)
& $py -B "$root\backend\start_api.py"

# 3000 — Next.js
$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
Set-Location "$root\frontend"
npm.cmd run dev        # next dev -p 3000
```

> Uzun süre ayakta kalması için arka plan kabuğuna bağlı bırakmayın; 120 sn
> zaman aşımında süreç sonlandırılıyor. Bunun yerine ayrık (detached) başlatın:
>
> ```powershell
> $py = 'C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
> $root = 'C:\Users\Emre\Documents\Hafıza\anlati-platformu'
> Start-Process -FilePath $py -ArgumentList '-B',"$root\backend\start_graph_api.py" -WorkingDirectory $root -WindowStyle Hidden
> Start-Process -FilePath $py -ArgumentList '-B',"$root\backend\start_api.py" -WorkingDirectory $root -WindowStyle Hidden
> $env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
> Start-Process -FilePath 'cmd.exe' -ArgumentList '/c','npm.cmd run dev' -WorkingDirectory "$root\frontend" -WindowStyle Hidden
> ```

> Eski `hafiza-gorev8\start_backend.py` 8000'i yalnızca `127.0.0.1`'e bağlıyordu;
> yerini `backend/start_graph_api.py` aldı. `main.py` tek başına sunucu başlatmıyordu;
> yerini `backend/start_api.py` (uvicorn) aldı.

Kapatma:

```powershell
foreach ($port in 8000,8001,3000) {
  Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
}
```

**Ortam notları:** `python` PATH'te WindowsApps stub'ı → mutlaka
`C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe` kullan.
`npm.ps1` yasak → `npm.cmd` / `npx.cmd` ve PATH'i Machine+User yenile.
`frontend/.env.local` artık sabit IP içermez (satırlar yorumlu); `frontend/lib/origin.js`
API host'unu `window.location.hostname`'den türetir. PC'den `localhost:3000`,
telefondan `http://<PC-LAN-IP>:3000` açıldığında 8000/8001 aynı host üzerinden çağrılır.
Farklı bir hedef gerekirse `.env.local` içindeki `NEXT_PUBLIC_*` satırları açılır.
`next.config.js` `allowedDevOrigins` listesini yerel IPv4 adreslerinden otomatik üretir;
`devIndicators: false` korunuyor (mobil alt sekme düğmesini Next göstergesi kapatıyordu).

---

## 3. İçerik zenginleştirme (24.11.2026)

**Kural:** her kayıtta tam 30 benzersiz cümle; yalnızca tr.wikipedia.org;
her cümle kaynak metinden alınır ve atıfta kesin `oldid` permalink bulunur.

**Yöntem:** `wiki_raw.json` (127 ham wikitext), `wiki_extracts.json` (703 özet),
`wiki_info.json` (532 makale/ad/oldid) önbellekleri; ağ çağrısı olmadan üretim.
`wiki_prose.py` wikitext'ten referans/tablo/şablon/medya bloklarını ayıklar,
kalan düz metni cümlelere böler. `build_final.py` konu anahtar kelimeleriyle
puanlar, tekrarları (Jaccard ≥ 0,90) ayıklar, ilgili ek maddeleri ekler ve
şema doğrulaması yapar. Doğrulama hatası varsa hiçbir dosya yazılmaz (`DRY_RUN`).

**Sonuç:** `DRY_RUN OK 141 records x 30` → `WRITTEN 141 records x 30 = 4230 sentences`.
Doğrulama: 141 kayıt / 141 referans, cümle sayıları `{30}`, 0 şema+yayın kapısı hatası,
0 yinelenen cümle, tüm lisanslar `CC-BY-SA-4.0`, tüm diller `tr`, 262 farklı `oldid`.

**Önemli düzeltmeler:**
- `rvprop=ids|content` kullanılmadan `revid` gelmiyor, revizyon önbelleği boş kalıyordu.
- Kendi kendini kapatan `<ref ... />` etiketleri önce kaldırılmalı; aksi halde altı boş
  `ref`, sonraki `</ref>`'e kadar tüm metni yutar.
- Boş token kümesi, Jaccard karşılaştırmasında her cümleyi "tekrar" sayıyordu; boş
  kümeler atlanıyor.
- HTML varlıkları (`&nbsp;`, `&ndash;`, `&hairsp;`) düz metne çevriliyor.

---

## 4. Mobil uygulama katmanı (24.11.2026)

| Dosya | Rol |
|---|---|
| `frontend/components/MobileArchive.jsx` | `CoverReader`, `MobileBottomNav` |
| `frontend/components/ArchiveExplorer.jsx` | `CoverGrid` mobil tıklamada okuyucu açar; disiplin/yıl yardımcıları |
| `frontend/pages/index.jsx` | Mobil sekmeler ve paneller; kapak okuyucu durumu |
| `frontend/styles/reading.css` | 600px altı uygulama katmanı, tam ekran okuyucu, alt gezinme, ses denetimleri ve mobil tipografi |
| `frontend/lib/tts.js` | `GET /api/tts/status`, `POST /api/tts/prepare`, `POST /api/tts` çağrıları |
| `frontend/components/TtsControls.jsx` | Oynat/duraklat/devam/durdur, hız, mobil paket indirme bildirimi |
| `frontend/next.config.js` | LAN origin + `devIndicators: false` |
| `frontend/pages/_app.jsx` | Favicon bağlantısı (konsol 404 hatasını giderdi) |

Mobil davranış:
- **Bağlantı haritası:** geniş SVG yerine disiplin seç → yıl aralığını ayarla → bağlı kayıtlar listelenir.
- **İlginizi çekecekler:** 2 sütunlu, ~116px yüksekliğinde kartpostal kartları.
- **Kapak okuyucu:** kapağa dokununca tam ekran açılır; içeride kaydırınca sonraki olaya geçilir;
  altta "Okumak için tıklayınız" ve ses denetimleri (oynat/duraklat/devam/durdur, hız).
  Okuyucu `document.body` üzerine portal ile açılır; alt gezinme gizlenir, katmanlar iç içe kalmaz.
- **Alt sekmeler:** Keşfet / Bağlantılar / Dizin / Geri bildirim / Hukuki; dört panel tam ekran, "← Keşfe dön" ile çıkılır (§10).

Pixel 7 doğrulaması (tarihsel): 20 kapak, 141 ağ durağı, okuyucu sayacı `01/20 → 02/20`,
okuma bağlantısı ve oynat düğmesi görünür, yatay taşma 0, konsol hatası 0.
Güncel doğrulama için §1C ve §1B'ye bakın.

---

## 5. Sesli dinleme iyileştirmeleri (24.11.2026)

| İstek | Uygulama |
|---|---|
| İndirme tek seferde tamamlansın | `prepare_package()` gerekli altı dosyayı tek `snapshot_download` çağrısıyla indirir, boyutları doğrular ve `backend/api/data/tts-package/package.json` işaret dosyasını yazar. Sonraki çağrılar yalnızca yerel önbelleği okur; eşzamanlı istekler kilit ile serileşir. |
| Duraklatma olsun | `TtsControls` oynat/duraklat/devam/durdur durum makinesini hem `Audio` hem `speechSynthesis` için yönetir. |
| Mobil indirme bildirimi | Paket yoksa okuyucu içinde `role="status"` bildirimi ve "Paketi indir" düğmesi görünür; başarılı indirmede bildirim kalkar. |
| Hız ayarı | `0,75× / 1×`; yalnızca `audio.playbackRate` / `utterance.rate`. WAV ve Perth watermark değişmez, telif riski yok. |
| Katman ve font | Okuyucu React portal ile `body` katmanına taşındı, `reader-open` iken alt gezinme gizlendi; mobil etiketler ≥ 12px, gövde metni 16px, denetimlerde 44px dokunma hedefleri. |

`GET /api/tts/status` artık modeli yüklemez; `model_loaded`, `cached`,
`package_ready`, `download_required`, `preparing`, `package_error` alanlarını döner.
Doğrulama: `49/49` Python (yeni `test_tts_package.py` dahil), `18/18` Playwright
(yeni `tts-mobile.spec.js` dahil), `/api/tts/prepare` -> `download_required: false`.

---

## 6. Doğrulama komutları

```powershell
$py = 'C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
# Python testleri (49 test)
& $py -B -m unittest discover -s 'C:\Users\Emre\Documents\Hafıza\anlati-platformu\tests' -p 'test_*.py' -v

# Veri doğrulama (güncel; eski verify_final.py 30 cümle varsayımı taşır)
& $py -B 'C:\Users\Emre\Documents\Hafıza\anlati-platformu\backend\content-expansion\verify_archive.py'

# Playwright (18 test)
$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
Set-Location 'C:\Users\Emre\Documents\Hafıza\anlati-platformu\frontend'
npx.cmd --no-install playwright test

# Lighthouse (yerel HTTP LAN; HTTPS uyarısı beklenir)
npx.cmd --yes lighthouse@12 'http://192.168.0.26:3000/' --quiet --chrome-flags="--headless --no-sandbox" --only-categories=performance,accessibility,best-practices,seo --output=json --output-path='C:\Users\Emre\AppData\Local\Temp\opencode\hafiza-gorev8\lighthouse.json'
```

Sonuçlar: Python **49/49 OK**; veri doğrulama **0 hata**; Playwright **18/18 geçti**;
Lighthouse erişilebilirlik **1.00**, SEO **1.00** (performans geliştirme sunucusunda düşük,
`is-on-https` yerel HTTP nedeniyle 0). Favicon eklendikten sonra konsol hatası yeniden kontrol edildi.

---

## 7. Bilinen tuzaklar

- Wikipedia API bazen `429 Too Many Requests` / `cirrussearch-too-busy-error` verir; hata asla
  gerçek kaynak metni olarak önbelleğe alınmamalı.
- `eventYearValue()` "MÖ" değerini negatif sayar ("MÖ 4. yüzyıl" → -4).
- Playwright'ta buton adı tıklanınca değişir; `.detail-toggle` kullanılmalı.
- `locator.count()` yükleme race'i verir; `toHaveCount()` kullanılmalı.
- `GET /api/tts/status` artık model yüklemez; ilkçağrı zaman aşımı sorunu kalktı. İlk
  `POST /api/tts` CPU'da model yüklerken gecikebilir; indirme yapılmaz.
- Playwright'ta `window.speechSynthesis` doğrudan atanamaz; sahte nesne için
  `Object.defineProperty(window, "speechSynthesis", { value: fake, configurable: true })` gerekir.
- Windows Firewall kuralı izin vermedi; buna rağmen LAN erişimi PC ve Android tarayıcıda çalışıyor.
- Yayın onayı olmadan deploy/publication yapılmaz.

---

## 8. Tekrar açıldığında hatırlatma (25.11.2026 00:04)

Oturum kullanıcı isteğiyle kapatıldı; **8000 / 8001 / 3000 sunucuları durdurulmuştu**.
25.11.2026 13:05'te bağlantı sorunları giderilip üç sunucu yeniden başlatıldı;
`frontend/.env.local` ve `next.config.js` sabit IP'den çıkarıldı (bkz. §9).

Kullanıcı notundaki işler **tamamlandı** (ayrıntılar §10):

1. ✅ Mobil bağlantı haritası ayrı **Bağlantılar** sekmesine taşındı; 141 durak,
   disiplin filtresi ve seçili kayıt detayı korundu; 18 Playwright testi yeniden geçti.
2. ✅ Arayüzdeki üç "gezün" kullanımı "gezin" olarak düzeltildi
   (`pages/index.jsx`, `ArchiveExplorer.jsx`, `MobileArchive.jsx`).

Durum notu: 49/49 Python, 18/18 Playwright geçti; son yedek
`backups/yedek-20261125-130947-424`. Yayın onayı hâlâ yok.

---

## 9. Bağlantı sorunları düzeltmesi (25.11.2026 13:05)

**Belirtilen sorun:** Telefondan uygulamaya bağlanılamıyordu.

**Kök nedenler:**
1. Sunucular önceki oturum kapanışında durdurulmuştu.
2. Wi-Fi IP'si `192.168.0.26` → `10.32.115.80` değişmişti; `.env.local`,
   `next.config.js` ve 8001 CORS kuralı eski IP'ye sabitlenmişti.
3. `start_backend.py` 8000'i `127.0.0.1`'e bağlıyordu; LAN'dan erişilemezdi.
4. `backend/api/main.py` doğrudan çalıştırıldığında uvicorn başlatmıyordu (8001 kapalı kalıyordu).

**Yapılan kalıcı düzeltmeler:**
- `frontend/lib/origin.js` eklendi; API host'u tarayıcının host'undan türetiliyor.
  Artık IP değişince kodu/.env düzenleme gerekmiyor.
- `frontend/lib/api.js` ve `frontend/lib/tts.js` bu yardımcıyı kullanıyor;
  `NEXT_PUBLIC_*` yalnızca açık override olarak kaldı.
- `frontend/.env.local` sabit IP'den arındırıldı (override satırları yorumlu).
- `next.config.js` `allowedDevOrigins` listesini `os.networkInterfaces()`'ten üretiyor.
- `backend/api/main.py` CORS regex'i 10.x / 192.168.x / 172.16–31.x özel ağlarını kapsıyor.
- `backend/start_graph_api.py` (0.0.0.0:8000) ve `backend/start_api.py` (0.0.0.0:8001)
  eklendi; geçici `hafiza-gorev8` betiğine bağımlılık kalktı.
- Yedek: `backups/yedek-20261125-130127-823`.

**Doğrulama:**
- 8000/8001/3000 `0.0.0.0` üzerinde dinliyor; `http://10.32.115.80:{8000,8001,3000}` → 200.
- 8001 CORS başlığı `http://10.32.115.80:3000` origin'i için doğru döndü.
- Browser: konsol hatası 0, `/graph.json` istekleri `10.32.115.80:8000`'a gidiyor, 20 kapak kartı yüklendi.
- Python **49/49**, Playwright **18/18** geçti.

**Telefondan kontrol:** Aynı Wi-Fi (`Emre 2`), VPN/mobil veri kapalı; adres
`http://10.32.115.80:3000`. IP değişirse Windows'ta `ipconfig` ile yeni adres okunur,
aynı adresin `:3000` portuyla açılması yeterlidir.

Yayın/prod dağıtımı onayı hâlâ yok.

---

## 10. Mobil bağlantı haritası ayrı sekmeye taşındı (25.11.2026 13:12)

**Kullanıcı tercihi:** "Mobil görünümde bağlantı haritasını nereye taşıyalım?" →
**Ayrı 'Bağlantılar' sekmesi**.

**Uygulama:**
- `MobileArchive.jsx` → `MOBILE_TABS` dizisine `connections` / "Bağlantılar" eklendi;
  alt gezinme 5 sekme oldu.
- `pages/index.jsx` → `MobileNetwork` Keşfet akışından çıkarılıp
  `archive-section mobile-panel mobile-only network-panel` bölümüne taşındı;
  "← Keşfe dön" düğmesi ve ayrı başlık (`mobile-network-heading`) eklendi.
  Masaüstündeki SVG harita (`.desktop-only`) yerinde kaldı.
- `reading.css` → alt gezinme `repeat(5, ...)`, `mobile-tab-connections` için panel
  gösterimi, Keşfet'te tüm panellerin gizlenmesi eklendi. `mobile-only` sınıfı sayesinde
  yeni panel masaüstünde görünmüyor ve filtre düğmeleri testlerde çakışmıyor.
- `tests/interface.spec.js` → harita testi önce Bağlantılar sekmesini açıyor;
  141 durak, disiplin filtresi (süzme + "Tümü" ile geri yükleme) ve seçili kayıt
  detayı ayrıca doğrulanıyor. Sekme testi yeni sekmeyi de kapsıyor.

**Doğrulama (13:12):**
- Playwright **18/18 geçti** (yeni sekme ve filtre akışı dahil).
- Python **49/49 OK**.
- Tarayıcı: LAN üzerinden 5 sekme etiketi okundu, `/graph.json` istekleri
  `10.32.115.80:8000`'a gidiyor, konsol hatası 0, 20 kapak kartı yüklendi.
- Yedek: `backups/yedek-20261125-130947-424`.

Yayın/prod dağıtımı onayı hâlâ yok.

---

## 11. Proje klasörü `Hafıza` olarak yeniden adlandırıldı (25.11.2026 13:27)

**Kullanıcı isteği:** Proje adı Hafıza olduğuna göre ayrı bir klasörde tutulsun,
yedekler de aynı klasörün içinde toplansın.

**Uygulama:**
- `C:\Users\Emre\Documents\hafiza` → `C:\Users\Emre\Documents\Hafıza` (ı harfiyle).
- İçerik tamamen korundu: `anlati-platformu`, `docs`, `README.md`, `SKILL.md` ve
  **tüm 111 yedek** aynı kökteki `backups\` klasöründe.
- Aktif dosyalardaki (docs, README'ler, CONTRIBUTING, approval-queue) eski yol
  referansları `Hafıza` olarak güncellendi. Tarihi yedeklerin içeriği değiştirilmedi.
- Geçici `hafiza-gorev8\start_backend.py` yardımcısındaki yol da güncellendi
  (artık kullanılmıyor; `backend/start_graph_api.py` esaslı).
- OpenCode oturumu yeni çalışma dizinine taşındı.
- Taşıma öncesi yedek: `backups/yedek-20261125-132634-208`.

**Doğrulama (13:27):**
- Eski yol `Test-Path = False`, yeni yol `True`; kökte 5 öğe, `backups` altında 111 klasör.
- Aktif dosyalarda `Documents\hafiza` referansı kalmadı (yedekler hariç).
- Sunucular yeni yoldan yeniden başlatılıp 8000/8001/3000 doğrulandı; testler 49/49 + 18/18.

Yayın/prod dağıtımı onayı hâlâ yok.

---

## 12. Sesli okuma hız seçenekleri sadeleştirildi (25.11.2026 13:34)

**Kullanıcı isteği:** Sesli okuma özelliğinde 1,25× ve 1,5× kaldırılsın.

**Uygulama:**
- `frontend/components/TtsControls.jsx` → `RATES` yalnızca `0,75×` ve `1×`
  seçeneklerini içeriyor; oynatma hızı mantığı (`audio.playbackRate`,
  `utterance.rate`) aynen korundu.
- `frontend/tests/tts-mobile.spec.js` → hız testi `0,75×` üzerinden çalışıyor;
  ayrıca `1,25×` ve `1,5×` düğmelerinin bulunmadığını doğruluyor.
- `anlati-platformu/docs/tts/README.md` ve durum notları hız listesini
  `0,75× / 1×` olarak güncelledi.
- Yedek: `backups/yedek-20261125-133405-261`.

Yayın/prod dağıtımı onayı hâlâ yok; `niko` değiştirilmedi.

---

## 13. Kaydırma, mobil web arama ve yayın temizliği (29.11.2026)

**Kullanıcı isteği:** Hızlı kaydırmada beyazlaşma gitsin; arama çubuğu web ve
mobil web görünümünde tutarlı çalışsın; native uygulama hedefi kaldırılsın;
telif/hukuki denetim yapılsın; GitHub öncesi geçmiş ve kırıntılar temizlensin;
test sistemi açılsın.

**Kaydırma düzeltmeleri:**
- `reading.css`: `:root` `color-scheme: dark`; `html` opak `background-color`,
  `overscroll-behavior-y: none`, `scroll-behavior: auto`; `body` opak zemin.
- `.cover-grid` mobil arka planı opak, `touch-action: pan-x`, kartlarda
  `contain: layout` (paint containment kaldırıldı).
- `usePagedScroll.js`: `clientHeight` tahmini yerine ölçülen `offsetTop`;
  `behavior: "auto"` ve 180 ms kilit; snap geçici olarak kapatılıp geri kuruluyor.
- `MobileArchive.jsx`: okuyucu sayfa hedefleri ve aktif sayfa indeksi aynı
  offset ölçümünü kullanıyor.
- `scroll.js`: gereksiz inline stil değişikliği kaldırıldı.

**Arama/gizlilik düzeltmeleri:**
- Stopword-only sorgu arşivi boşaltmıyor; açıklayıcı mesaj gösteriliyor.
- `role="search"`, `aria-controls`, `autocomplete="off"`, `enterKeyHint`,
  44px dokunma hedefi ve uzun başlıklarda `overflow-wrap` eklendi.
- Özet “ilk 40 gösteriliyor” ifadesini taşıyor; sonuç listesi `aria-live`.
- `getPopularity()` opt-out iken GET isteğini de yapmıyor.
- `origin.js` yalnızca localhost, özel LAN IP'leri ve tek önizleme tünelini
  kabul ediyor; `NEXT_PUBLIC_*` override'ları da whitelist'e tabi.

**Doğrulama:** Python **55/55 OK**, Playwright **38/38 geçti**, veri doğrulama
**0 hata** (5000/5000 kayıt, 159466 cümle, 4954 farklı `oldid`).

**GitHub temizliği (kullanıcı onayıyla):**
- `backups/` (181 yedek / ~355 bin dosya / 1,33 GB) tamamen silindi; git geçmişi
  yoktu, temiz ilk commit mümkün.
- Native `mobile/`, `data/wiki_cache/`, `__pycache__/`, oluşturulmuş `.wav`
  önbellekleri ve kullanılmayan `doaj/europeana/openverse/persee/olh/
  internet_archive/wikipedia_collector` kaynak kodları kaldırıldı.
- `test_collectors.py` artık yabancı toplayıcıların geri gelmediğini denetliyor;
  `test_mobile_bundle.py` native paketle birlikte kaldırıldı (güncel Python sayısı 55).
- TTS işaretindeki kişisel mutlak yol yerine snapshot dizin adı yazılıyor.
- Kök `.gitignore` eklendi; `.next/` ve `node_modules/` açık test sunucusu için
  diskte duruyor, git'e girmiyor.

**Hukuki taslaklar:** Açık kaynak, ticari olmayan ve yalnızca bilgilendirme/okuma
alışkanlığı niteliği KVKK, kullanım koşulları ve telif formuna işlendi. Sorumluluk
reddi yasal yükümlülükleri kaldırmaz; gerçek iletişim adresi ve uzman onayı
bekliyor. `tim-berners-lee.json` içindeki "telifsiz" sözcüğü kaynağın tarihsel
W3C alıntısıdır; proje lisans dili "izinli/ücretsiz"dir.

**Açık kararlar:** GitHub yüklemesi kullanıcı isteğiyle bekletiliyor; önce yerel
ağaç toparlanacak. Üretim dağıtımı ve GitHub dışı yayın yapılmadı.

---

## 14. 30.11.2026 — Kullanıcının kabul ettiği hukuki öneriler

Kullanıcı "Senin tüm önerilerini kabul ediyorum ekle ve bana neleri eklediğini
belirt" dedi. §13'teki temizlik korundu; bu bölüm kabul edilen dört maddenin
uygulamasını kaydeder.

**1) Popülerlikte opt-in (varsayılan kapalı):**
- `frontend/lib/popularity.js`: `isOptedOut`/`setOptOut` yerine
  `isOptedIn`/`setOptIn` kullanılıyor; depolama anahtarı
  `hafiza_popularity_opt_in`. `localStorage` yoksa veya anahtar `1` değilse
  `getPopularity()` ve `recordEvent()` doğrudan boş sonuç döner; **GET ve POST
  hiç yapılmaz**.
- `frontend/pages/index.jsx`: Hukuki panelindeki kutu `#popularity-opt-in`
  artık rıza verildiğinde işaretlenir. Sayaç okuma efekti `consent`
  değişimine bağlı; rıza geri çekildiğinde sayaç sıfırlanır ve yeni istek
  çıkmaz. Makale sayfasındaki `view` olayı da aynı kapıdan geçer.
- `frontend/tests/search-popularity.spec.js`: rıza öncesi GET/POST olmadığını,
  rıza sonrası yalnızca dört izinli alanın gönderildiğini ve rıza geri
  çekildiğinde akışın durduğunu doğrulayan regresyon testi güncellendi.

**2) Gerçek iletişim adresi:** Kullanıcı placeholder'in kalmasına karar verdi.
KVKK metnindeki `[hukuk-iletisim@ornek.org]` ve "yayın öncesi doldurulmalı"
notu korundu; aynı placeholder telif şikayet formundaki "Başvuru kanalı"
alanına eklendi. Gerçek adres gelmeden taslak uyarısı kaldırılmaz.

**3) Ayrı lisans dosyası:** Kök `LICENSE` eklendi. Kaynak kod **MIT**, arşiv
içeriği kayıt bazlı **CC BY-SA 3.0/4.0** (revizyon tarihine göre) ve
"Bu içerik değiştirilerek kullanılmıştır" atıf koşulu altında. İçerik yeniden
lisanslanmaz ve proje "telifsiz" iddiası yapmaz. Kök/proje README'leri ve
kullanım koşulları bu ayrımı bağlar.

**4) Sorumluluk reddi notu:** KVKK, kullanım koşulları ve telif şikayet formunda
açık kaynak / ticari olmayan / bilgilendirme amaçlı nitelik ile birlikte
"sorumluluk reddi yasal yükümlülükleri kaldırmaz" ifadesi tutarlı biçimde yer
alıyor.

**Belge güncellemeleri:** `release-checklist.md`, `docs/00-DURUM.md`, her iki
README ve `docs/legal/*` yeni kararlarla güncellendi. Hukuki metinler **TASLAK**
olarak kaldı; uzman onayı ve gerçek iletişim adresi hâlâ bekleniyor. GitHub
yüklemesi, üretim dağıtımı, yeni veri kaynağı ve yabancı dil kaynağı için ayrı
onay alınmadı.

**Doğrulama:** Python **55/55 OK**, Playwright **38/38 geçti**,
`verify_archive.py` **5000/5000 kayıt / 5000 referans / 159466 cümle /
4954 farklı `oldid` / 0 hata**. Sunucular `3000`, `8000`, `8001` üzerinde
yeniden başlatılıp doğrulandı. `.git` yok; commit/push yapılmadı.
