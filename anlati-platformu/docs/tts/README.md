# Sesli Okuma (Chatterbox Multilingual TTS) — Açık Kaynak

Hafıza, makaleleri sesli okumak için **Chatterbox Multilingual TTS** (Resemble AI, MIT lisanslı, açık kaynak) kullanır.
Chatterbox kurulu değilse veya model yüklenemiyorsa arayüz tarayıcının yerleşik **Web Speech API**'sine (`speechSynthesis`) geri düşer; hiçbir içerik dışarı gönderilmez.

## Modül konumu

- `backend/tts/chatterbox_tts.py` — Chatterbox sarmalayıcısı (`prepare_package`, `package_status`, `is_available`, `synthesize`, `status`)
- API: `GET /api/tts/status` (paket durumu, modeli yüklemez), `POST /api/tts/prepare` (tek seferlik indirme/doğrulama), `POST /api/tts` (metin → WAV)
- Frontend: `frontend/lib/tts.js` (API çağrıları), `frontend/components/TtsControls.jsx` (oynat/duraklat/devam/durdur, hız, mobil indirme bildirimi)
- Kullanım: olay sayfası (`DetailPanel`) ve mobil kapak okuyucu (`CoverReader`) aynı denetimleri kullanır

## Kurulum

Chatterbox Python 3.15 ile kurulmuştur:

```powershell
cd C:\Users\Emre\Documents\Hafıza\anlati-platformu
$py='C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
& $py -m pip install chatterbox-tts
# setuptools<81 (pkg_resources için)
& $py -m pip install "setuptools<81"
```

Model paketi (~1-2 GB) yalnızca açıkça istenildiğinde indirilir:
`POST /api/tts/prepare` gerekli altı dosyayı **tek `snapshot_download` çağrısında** alır,
hepsini boyutlarıyla doğrular ve `backend/api/data/tts-package/package.json` işaret
dosyasını yazar. Paket zaten önbellekteyse bu uç nokta ağ çağrısı yapmaz; eşzamanlı
çağrılar sunucuda kilit ile serileştirilir.

### Yerel önbellek / yeniden indirme yok (24.11.2026 doğrulandı)

`backend/tts/chatterbox_tts.py` artık **ses üretimi sırasında hiç indirme yapmaz**.
`get_model()` yalnızca `local_files_only=True` ile bulunan yerel snapshot'ı yükler;
paket yoksa `download_required: true` döner ve model yüklenmez. `GET /api/tts/status`
modeli yüklemediği için ilk çağrıda da hızlıdır (`model_loaded` ayrı bir alandır).

Doğrulanan önbellek yolu: `C:\Users\Emre\.cache\huggingface\hub\models--ResembleAI--chatterbox`
(`ve.pt`, `t3_mtl23ls_v2.safetensors`, `s3gen.pt`, `grapheme_mtl_merged_expanded_v1.json`,
`conds.pt`, `Cangjie5_TC.json` dosyaları mevcut). Ses klonlama kapalıdır
(`audio_prompt_path=None`). İlk model yüklenmesi CPU'da birkaç dakika sürebilir; bu
nedenle ilk `POST /api/tts` gecikebilir. Tarayıcıda Chatterbox yanıt vermezse arayüz
Web Speech API (`speechSynthesis`, `tr-TR`) fallback'ine geçer.

### Durum alanları

`GET /api/tts/status` şunları döndürür: `cached`, `package_ready`, `download_required`,
`preparing`, `package_error`, `model_loaded`, `snapshot`, `voice_cloning`, `note`.

### Mobil indirme bildirimi ve oynatma denetimleri

- Mobilde paket yoksa okuyucu içinde "Sesli dinleme paketi bu cihazda henüz yok …"
  bildirimi ve **Paketi indir** düğmesi görünür; indirme tamamlanınca bildirim kalkar.
- **Duraklat / Devam et / Durdur** düğmeleri hem Chatterbox sesi hem Web Speech
  fallback'i için çalışır.
- Hız `0,75× / 1×` arasında seçilebilir. WAV dosyası yeniden üretilmez;
  hız yalnızca `audio.playbackRate` (ve fallback'te `utterance.rate`) olarak uygulanır.
  Perth watermark ve model çıktısı korunur; telif açısından ek bir risk oluşmaz.

## Telif / gizlilik (önemli)

- **Chatterbox yazılımı:** MIT lisanslı, açık kaynak.
- **Ses klonlama kapalı:** `audio_prompt_path=None` kullanılır; telifli sesler klonlanmaz (telif güvenli ayar).
- **Perth watermark:** üretilen ses Perth watermark içerir (Resemble AI provenance izi).
- **Yerel çalışma:** hiçbir metin dışarı gönderilmez.
- **Yeniden dağıtım:** ses, kaynak metnin (CC-BY-SA-4.0) ve modelin türevi sayılır; yayın yapacaksanız her iki lisansa uyulmalı ve atıf verilmeli.
- **Model lisansı:** Chatterbox model ağırlıkları ayrıca kontrol edilmelidir; çoğu CC-BY-SA veya benzeri lisanslıdır.

## Durum kontrolü

```powershell
$py='C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'
cd C:\Users\Emre\Documents\Hafıza\anlati-platformu
& $py -B -c "import sys; sys.path.insert(0,'backend'); from tts.chatterbox_tts import status; import json; print(json.dumps(status(), indent=2, ensure_ascii=False))"
```

## Öneriler
- Telif güvenli ayar: ses klonlama kapalı (varsayılan konuşmacı), Perth watermark açık.
- Ses dosyalarını kalıcı olarak saklamayın; isteğe bağlı geçici önbellek kullanın.
- UI'da "Ses, açık kaynak Chatterbox TTS ile yerelde üretilmiştir; metin CC-BY-SA-4.0 lisanslıdır" notu eklenebilir.
- Model indirme yalnızca `POST /api/tts/prepare` ile, tek seferde ve doğrulanarak yapılır (~1-2 GB).
- Hız ayarı oynatma katmanındadır; kaynak metin, üretilen WAV ve watermark değişmez.
