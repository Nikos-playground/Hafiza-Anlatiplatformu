# Olay İşleme Hattı (GÖREV 10)

`event_pipeline.py` yerel onaylı bir kaydı altı adımda işler. Her adım sonunda
iş durur ve `approval-queue/pipeline/<event-id>/` altına `pending` onay dosyası
yazılır. Onay verilmeden sonraki adım başlamaz.

## Adımlar

1. `collect` — `backend/data-model/approved/<id>.json` okunur; zorunlu alanlar raporlanır.
2. `license_check` — `backend/license-checker/rules.yaml` kurallarıyla yönlendirme kararı.
3. `cidoc_map` — `cidoc-mapping.json` alanlarıyla kayıt eşlenir (şema değişmez).
4. `narrative_generate` — `templates/<discipline>.yaml` ile şablon tabanlı anlatı; LLM/API yok.
5. `reference_build` — `timeline.reference_builder` ile aday referanslar; yayın yok.
6. `editor_queue` — editör/denetçi incelemesine bırakılır; prod dağıtım yok.

## Komutlar

```powershell
cd C:\Users\Emre\Documents\Hafıza\anlati-platformu
$py = 'C:\Users\Emre\AppData\Local\Programs\Python\Python315\python.exe'

# Durum
& $py backend/pipeline/event_pipeline.py status organon-mo4

# Sıradaki adımı çalıştır (durur ve pending onay üretir)
& $py backend/pipeline/event_pipeline.py run organon-mo4

# Onay ver (sonraki run'dan önce gerekli)
& $py backend/pipeline/event_pipeline.py approve organon-mo4 collect --note "kullanıcı onayı"
```

## Çıktılar

| Yol | Amaç |
|---|---|
| `backend/pipeline/artifacts/<id>/<NN>-<adim>.json` | Adım çıktısı |
| `approval-queue/pipeline/<id>/<NN>-<adim>.json` | Onay kaydı (`pending` / `approved`) |
| `backend/pipeline/templates/*.yaml` | Disiplin şablonları |

## Güvenlik / kısıtlar

- Dış veri çekimi, telif kararı, şema değişikliği, LLM çağrısı ve yayın yapılmaz.
- `editor_queue` adımı bile dosyayı `approved/` altına taşımaz.
- Dosya işlemleri öncesi yedek kuralı SKILL.md ile aynıdır.
