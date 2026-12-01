# Pipeline Onay Kuyruğu

`backend/pipeline/event_pipeline.py` her adım sonunda burada `pending` onay dosyası üretir.

- Akış: `collect → license_check → cidoc_map → narrative_generate → reference_build → editor_queue`
- Onay: `python backend/pipeline/event_pipeline.py approve <event_id> <adim> --note "..."`
- Onay verilmeden sonraki adım çalışmaz; `editor_queue` yayın/deploy yapmaz.
