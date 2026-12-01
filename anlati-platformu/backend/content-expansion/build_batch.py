"""4000 kayıt hedefi için durdurulabilir, yavaş ve doğrulanlı ekleme aracı.

Kullanım:
    py -B backend/content-expansion/build_batch.py --dry-run --limit 10
    py -B backend/content-expansion/build_batch.py --confirm --limit 25

Güvenlik:
- --confirm olmadan hiçbir kayıt veya durum dosyası yazılmaz.
- Her çalışma en fazla 100 kayıt ekler; istekler WikiClient ile hız sınırına sokulur.
- Yazmadan önce onaylı klasör yedeklenir; var olan dosyalar asla üzerilmez.
- Yeni kayıtlar şema + yayın kapısından geçer; referans dosyaları yeni kayıtlar
  için üretilir, mevcut 1000 referans dosyasına dokunulmaz.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent
PROJECT_ROOT = BACKEND.parent
sys.path.insert(0, str(BACKEND))
sys.path.insert(0, str(HERE))

from extract import build_record  # noqa: E402
from wiki_client import USER_AGENT, WikiClient  # noqa: E402
from timeline.reference_builder import (  # noqa: E402
    RELATED_CONCEPTS_LABEL,
    SIMILAR_EVENTS_LABEL,
    build_references,
)

# data-model klasörünün adı hyphen içerdiği için modülü dosya yolundan yükleriz.
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "hafiza_validators", BACKEND / "data-model" / "validators.py"
)
_validators = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_validators)
validate_for_publication = _validators.validate_for_publication


APPROVED_DIR = BACKEND / "data-model" / "approved"
BACKUPS_DIR = PROJECT_ROOT.parent / "backups"
STATE_PATH = BACKEND / "data" / "expansion_state.json"

BASE_QUOTAS = {
    "din": 100,
    "tarih": 160,
    "bilim": 150,
    "edebiyat": 140,
    "sosyoloji": 130,
    "antropoloji": 120,
    "felsefe": 100,
    "mantik": 100,
}
TARGET_MULTIPLIER = 5
TARGET_QUOTAS = {key: value * TARGET_MULTIPLIER for key, value in BASE_QUOTAS.items()}
TARGET_TOTAL = sum(TARGET_QUOTAS.values())  # 5000

SEARCH_QUERIES = {
    "din": ["din", "İslam", "Hristiyanlık", "mitoloji"],
    "tarih": ["tarih", "Osmanlı İmparatorluğu", "savaş", "antik çağ"],
    "bilim": ["bilim", "fizik", "biyoloji", " teknoloji"],
    "edebiyat": ["edebiyat", "roman", "şiir", "yazar"],
    "sosyoloji": ["sosyoloji", "toplum", "kültür", "sınıf"],
    "antropoloji": ["antropoloji", "kabile", "ritüel", "arkeoloji"],
    "felsefe": ["felsefe", "etik", "epistemoloji", "varoluş"],
    "mantik": [
        "mantık", "paradoks", "küme teorisi", "ispat", "safsata", "tümdengelim",
        "tümevarım", "aksiyom", "önerme", "matematiksel mantık", "otomat teorisi",
        "ispat teorisi", "küme kuramı", "epistemoloji", "boole cebrı", "karar problemi",
    ],
}

# Arama havuzundan gelen başlıklar kategori ağacına göre daha gürültülü;
# kayıt, ilgili disiplinin sözcüklerini taşımıyorsa alınmaz.
DISCIPLINE_WORDS = {
    "din": r"din|islâm|islam|hristiyan|yahudi|müslüman|tanrı|allah|ibadet|mezhep|teoloji|iman|dua|camii|cami|kilise|kur'?an|hadis|sufi|tasavvuf|ateizm|mitoloji",
    "tarih": r"tarih|osmanlı|savaş|imparatorluk|hanedan|çağ|yüzyıl|devrim|antik|medeniyet|krallık|cumhuriyet|asile|fatih|sultan",
    "bilim": r"bilim|fizik|kimya|biyoloji|matematik|teknoloji|araştırma|deney|kuram|teori|yöntem|mühendislik|tıp|gök|gen|evrim|atom|uzay",
    "edebiyat": r"edebiyat|roman|şiir|şair|yazar|öykü|hikâye|hikaye|tiyatro|masal|destan|anlatı|metin|dilbilim|eleştiri",
    "sosyoloji": r"sosyoloji|toplum|kültür|sınıf|aile|norm|kurum|hareket|şehir|eğitim|toplumsal|cemaat|topluluk",
    "antropoloji": r"antropoloji|kabile|ritüel|arkeoloji|kültür|insan|etnik|gelenek|mit|halk|yaşam biçimi|topluluk",
    "felsefe": r"felsefe|etik|epistemoloji|varoluş|bilgi|düşünce|filozof|ahlak|estetik|ontoloji|gerçeklik|değer",
    "mantik": (
        r"\bmantık\b|\bmantıksal\b|\bmantiki\b|\bparadoks\w*\b|\baksiyom\w*\b|"
        r"\bçıkarım\w*\b|\bönerme\w*\b|\bsafsata\w*\b|\btümdengelim\b|"
        r"\btümevarım\b|\bgeçerlilik\b|\bçelişki\w*\b|\bküme (?:teorisi|kuramı)\b|"
        r"\bispat\w*\b|\bdoğal sayı\b|\btopoloji\b|\bepistemoloji\b|"
        r"\bmatematik\b|\bmatematiksel\b|\bgeometri\b|\bcebir\b|\bistatistik\b|"
        r"\bolasılık\b|\bkombinatorik\b|\bgraf teorisi\b|\bsayı teorisi\b|"
        r"\botomat\w*\b|\bhesaplanabilir\w*\b|\bkarar problemi\b|"
        r"\banaloji\b|\bargüman\w*\b|\btartışma\b|\bdoğruluk\b|\bbiçimsel\b"
    ),
}


OFF_TOPIC = re.compile(
    r"aktris|aktör|oyuncu|manken|şarkıcı|şarkı|manga|anime|çizgi dizi|"
    r"televizyon|radyo|dizi|film|albüm|belgesel|kitabıdır|kitapla|"
    r"basketbol|futbol|NBA|lig|kupa|stadyum|havayolu|ödül|yarışma|"
    r"bibliyografya|yayınevi|terminali|sınavı|ilçeleri|depremi|pandemisi|"
    r"filateli|partisi|siyasetçi|seçimleri|şehirdir|savaşçı|hükûmeti|mobil uygulama",
    re.I,
)


def discipline_relevant(discipline: str, title: str, sentences: list[str]) -> bool:
    head = f"{title} {' '.join(sentences[:2])}"
    pattern = DISCIPLINE_WORDS.get(discipline)
    if not pattern or not re.search(pattern, head, re.I):
        return False
    if discipline != "edebiyat" and OFF_TOPIC.search(head):
        return False
    return True


CATEGORIES = {
    "din": "Kategori:Din",
    "tarih": "Kategori:Tarih",
    "bilim": "Kategori:Bilim",
    "edebiyat": "Kategori:Edebiyat",
    "sosyoloji": "Kategori:Sosyoloji",
    "antropoloji": "Kategori:Antropoloji",
    "felsefe": "Kategori:Felsefe",
    "mantik": "Kategori:Mantık",
}
MAX_PAGES_PER_DISCIPLINE = 10
MAX_REQUESTS_PER_RUN = 80
TITLE_BLOCKLIST = re.compile(
    r"\b(liste|listesi|figür|kategori|şablon|portal|vikipedi|madde|dizin|"
    r"takvim|bayrak|arması|logosu|sembolü|sezon|kupası|fifa|"
    r"olimpiyat|anlam ayrımı|gazete|belgesel|robotnik|festivali|"
    r"eurovision|youtube|punk rock|ipad|watchos|grammy|ödülleri|"
    r"bisiklet|oyunları|finali|lig|stadyumu|havayolu|şarkısı|"
    r"televizyon|radyo|yarışması|albümü)\b",
    re.I,
)


def title_ok(title: str) -> bool:
    if TITLE_BLOCKLIST.search(title):
        return False
    if title.endswith("(çok anlamlı)") or "çok anlamlılık" in title:
        return False
    if re.fullmatch(r"\d{1,4}(?:\s*['’]?\w{0,3})?", title):
        return False
    if re.fullmatch(r"\d{1,2}\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}", title):
        return False
    if title.startswith("-"):
        return False
    if re.search(r"\((?:film|dizi|roman|albüm)\b", title, re.I):
        return False
    return True


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted(APPROVED_DIR.glob("*.json")):
        if path.name.startswith("refs-"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict) and "id" in data:
            records.append(data)
    return records


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {
        "version": 1,
        "target_total": TARGET_TOTAL,
        "target_quotas": TARGET_QUOTAS,
        "processed_titles": [],
        "failed_titles": {},
        "category_continue": {},
        "runs": [],
    }


def save_state(state: dict[str, Any]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = STATE_PATH.with_suffix(".tmp")
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(STATE_PATH)


def choose_disciplines(counts: Counter[str], limit: int) -> dict[str, int]:
    """Kalan kota farkına göre en az temsil edilen disiplinleri önce seçer."""
    deficits = {
        key: max(0, TARGET_QUOTAS[key] - counts.get(key, 0)) for key in TARGET_QUOTAS
    }
    total = sum(deficits.values())
    if total == 0:
        return {}
    limit = min(limit, total)
    raw = {key: limit * value / total for key, value in deficits.items()}
    chosen = {key: int(value) for key, value in raw.items()}
    remainder = limit - sum(chosen.values())
    order = sorted(raw, key=lambda key: (-(raw[key] - chosen[key]), key))
    for key in order[:remainder]:
        chosen[key] += 1
    # Sıfır kotası olan disiplinlere gereksiz istek yapılmasın.
    return {key: value for key, value in chosen.items() if value > 0 and deficits[key] > 0}


def atomic_write(path: Path, payload: dict[str, Any]) -> None:
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def make_backup() -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    target = BACKUPS_DIR / f"yedek-{stamp}-4000-expansion"
    shutil.copytree(APPROVED_DIR, target)
    return target


def reason_for(entry: dict[str, Any], record: dict[str, Any]) -> str:
    if entry.get("score", 0) >= 0.8:
        return "Ortak kavram ve dönem yakınlığı"
    if record.get("discipline") == entry.get("discipline"):
        return "Aynı disiplin"
    return "Disiplinler arası bağlantı"


def build_refs_payload(record: dict[str, Any], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    payload = build_references(record, candidates, limit=7)
    payload["status"] = "approved"
    for label in (SIMILAR_EVENTS_LABEL, RELATED_CONCEPTS_LABEL):
        for entry in payload.get(label, []) or []:
            entry["reason"] = reason_for(entry, record)
    return payload


def ensure_category_pools(client: WikiClient, state: dict[str, Any]) -> None:
    """Her disiplin için ana kategori + birkaç alt kategori havuzu oluşturur."""
    pools = state.setdefault("category_pools_v5", {})
    for discipline, base in CATEGORIES.items():
        if pools.get(discipline):
            continue
        try:
            subs = client.subcategories(base, limit=500)
        except RuntimeError:
            subs = []
        chosen = [base]
        for title in subs:
            short = title.split(":", 1)[-1]
            if title_ok(short) and title not in chosen:
                chosen.append(title)
            if len(chosen) >= 120:
                break
        for query in SEARCH_QUERIES.get(discipline, []):
            chosen.append(f"SEARCH:{query}")
        pools[discipline] = chosen


def collect_for_discipline(
    client: WikiClient,
    state: dict[str, Any],
    discipline: str,
    needed: int,
    processed: set[str],
    failed: dict[str, str],
    used_titles: set[str],
    used_ids: set[str],
    used_oldids: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    records: list[dict[str, Any]] = []
    attempted: list[str] = []
    pools = (
        state.get("category_pools_v5")
        or state.get("category_pools_v4")
        or state.get("category_pools_v3")
        or state.get("category_pools_v2")
        or state.get("category_pools")
        or {}
    )
    for category in pools.get(discipline, [CATEGORIES[discipline]]):
        if len(records) >= needed:
            break
        if client.request_count >= MAX_REQUESTS_PER_RUN:
            break
        pages_fetched = 0
        token = state.get("category_continue", {}).get(category)
        while len(records) < needed and pages_fetched < MAX_PAGES_PER_DISCIPLINE:
            if client.request_count >= MAX_REQUESTS_PER_RUN:
                break
            titles, next_token = client.category_members(
                category, limit=50, continue_token=token
            )
            pages_fetched += 1
            if not titles:
                break
            fresh = [
                title for title in titles
                if title_ok(title)
                and title not in processed
                and title not in failed
                and title not in used_titles
            ]
            for start in range(0, len(fresh), 10):
                if len(records) >= needed or client.request_count >= MAX_REQUESTS_PER_RUN:
                    break
                pages = client.pages(fresh[start:start + 10])
                for title, page in pages.items():
                    if len(records) >= needed:
                        break
                    attempted.append(title)
                    oldid = page.get("oldid")
                    if not oldid or not page.get("timestamp"):
                        failed[title] = "revision bilgisi yok"
                        continue
                    record, note = build_record(
                        title=title,
                        oldid=oldid,
                        timestamp=page["timestamp"],
                        wikitext=page.get("text", ""),
                        discipline=discipline,
                        redirected_from=page.get("redirected_from"),
                    )
                    if record is None:
                        failed[title] = note or "kaynak yetersiz"
                        continue
                    if not discipline_relevant(
                        discipline, title, record.get("detail_sentences", []) or []
                    ):
                        failed[title] = "disiplinle uyuşmuyor"
                        continue
                    errors = validate_for_publication(record)
                    if errors:
                        failed[title] = "; ".join(errors[:2])
                        continue
                    oldid_key = str(record.get("wikipedia", {}).get("oldid") or oldid)
                    if oldid_key in used_oldids:
                        failed[title] = "aynı revizyon zaten kayıtlı"
                        continue
                    used_oldids.add(oldid_key)
                    base_id = record["id"]
                    candidate_id = base_id
                    suffix = 2
                    while candidate_id in used_ids:
                        candidate_id = f"{base_id}-{suffix}"
                        suffix += 1
                    record["id"] = candidate_id
                    if "wikipedia" in record:
                        record["wikipedia"]["record_id"] = candidate_id
                    used_ids.add(candidate_id)
                    records.append(record)
            token = next_token
            state.setdefault("category_continue", {})[category] = token
            if not token:
                break
    return records, attempted


def run(args: argparse.Namespace) -> int:
    confirm = args.confirm and not args.dry_run
    limit = min(max(args.limit, 1), 100)
    records = load_records()
    counts = Counter(record.get("discipline") for record in records)
    state = load_state()
    processed = set(state.get("processed_titles", []))
    failed: dict[str, str] = state.get("failed_titles", {})
    used_titles = {
        str(record.get("wikipedia", {}).get("article") or record.get("title"))
        for record in records
    }
    used_ids = {str(record.get("id")) for record in records}
    used_oldids = {
        str(record.get("wikipedia", {}).get("oldid"))
        for record in records
        if record.get("wikipedia", {}).get("oldid") is not None
    }
    plan = choose_disciplines(counts, limit)
    if not plan:
        print("Hedef kotaya ulaşıldı; yeni kayıt eklenmedi.")
        return 0

    client = WikiClient()
    print(f"User-Agent: {USER_AGENT}")
    print(f"Mevcut: {len(records)} kayıt; hedef: {TARGET_TOTAL}; bu çalışma: {limit}")
    print(f"Disiplin dağılımı: {plan}")

    new_records: list[dict[str, Any]] = []
    attempted: list[str] = []

    ensure_category_pools(client, state)
    for discipline, needed in plan.items():
        found, tried = collect_for_discipline(
            client, state, discipline, needed, processed, failed, used_titles, used_ids, used_oldids
        )
        new_records.extend(found)
        attempted.extend(tried)

    print(f"Üretilen kayıt: {len(new_records)}; disk isteği: {client.request_count}; önbellek: {client.cache_hits}")
    if failed:
        print(f"Red edilen: {len(failed)}")
        for title, reason in list(failed.items())[:8]:
            print(f"  ! {title}: {reason}")
    for record in new_records:
        print(f"  + {record['discipline']:12s} {record['id']} — {record['title']}")

    if not confirm:
        print("DRY RUN: hiçbir dosya yazılmadı.")
        return 0

    if not new_records:
        state["processed_titles"] = sorted(processed | set(attempted))
        state["failed_titles"] = failed
        save_state(state)
        print("Eklenecek kayıt yok; durum güncellendi.")
        return 0

    backup = make_backup()
    print(f"Yedek: {backup}")

    all_records = records + new_records
    for record in new_records:
        atomic_write(APPROVED_DIR / f"{record['id']}.json", record)
        refs = build_refs_payload(record, all_records)
        atomic_write(APPROVED_DIR / f"refs-{record['id']}.json", refs)

    state["processed_titles"] = sorted(processed | set(attempted))
    state["failed_titles"] = failed
    state.setdefault("runs", []).append(
        {
            "at": utc_now(),
            "limit": limit,
            "added": len(new_records),
            "records": [record["id"] for record in new_records],
            "requests": client.request_count,
            "cache_hits": client.cache_hits,
        }
    )
    save_state(state)
    total_after = len(records) + len(new_records)
    print(f"YAZILDI: {len(new_records)} kayıt + {len(new_records)} referans; toplam {total_after}/5000")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Hafıza 4000 kayıt kademeli üretimi")
    parser.add_argument("--limit", type=int, default=25, help="Bu çalışmadaki en fazla kayıt (1-100)")
    parser.add_argument("--dry-run", action="store_true", help="Yazmadan üretimi dene")
    parser.add_argument("--confirm", action="store_true", help="Kayıtları onaylı klasöre yazar")
    parser.add_argument("--discipline", default="", help="(Şimdilik yalnızca bilgi; dağılım otomatik)")
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
