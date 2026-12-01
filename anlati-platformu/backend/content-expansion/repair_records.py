"""Yeni kayıtlarda cümle artıklarını yerel olarak onaran bakım aracı.

Yalnızca expansion_state.json içinde izlenen yeni kayıtlara dokunur; ilk 1000
kayıt olduğu gibi kalır. Vikipedi'ye hiç istek yapmaz: kayıt içindeki kaynak
destekli cümleleri denetler, artıkları atar ve üstveriyi yeniden çıkarır.
Yetersiz cümle kalan kayıtlar kaldırılır; onlara bağlı referanslar yeniden
üretilir. Varsayılan olarak hiçbir şey yazmaz; --confirm gerekir.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BACKEND))

from build_batch import build_refs_payload  # noqa: E402
from extract import SKIP_PATTERNS, infer_place, infer_span  # noqa: E402

APPROVED_DIR = BACKEND / "data-model" / "approved"
STATE_PATH = BACKEND / "data" / "expansion_state.json"
MIN_SENTENCES = 12
OFF_TOPIC_IDS = {
    "uma-thurman",
    "nono-chan",
    "sigara",
    "61-turkiye-hukumeti",
    "nba-tarihinin-en-iyi-50-oyuncusu",
    "kozmos-carl-sagan-kitabi",
    "inaturalist",
    "doctor-who-klasik-seri-3-sezon",
    "2010-fifa-dunya-kupasi",
    "prehistoric-planet",
    "dr-ivo-eggman-robotnik",
    "google",
    "hurriyet-gazete",
    "kapikiri-milas",
    "3-haziran",
    "guven-anlam-ayrimi",
    "history-101",
    "ipad",
    "watchos",
    "behzat-c-ankara-yaniyor",
    "18-ankara-uluslararasi-film-festivali",
    "1994-eurovision-sarki-yarismasi",
    "youtube-kakasi",
    "michael-sheen",
    "punk-rock",
    "virgin-boy-egg",
    "mentalup",
    "okey",
    "arap-ayaklanmasi",
    "kore-cayi",
    "zeytin-agaclari-van-gogh-serisi",
    "da-vinci-kids",
    "arch-linux",
    "yeni-asir",
    "adi-mutluluk",
    "potsdam-konferansi",
    "otegezegen",
    "kum",
    "glam-metal",
    "shah-rukh-khan",
    "ios-8",
    "ios-9",
    "syfy",
    "heroes-mans-zelmerlow-sarkisi",
    "muhtesem-yuzyil",
    "shooting-dogs",
    "kara-mizah",
    "2013-grammy-odulleri",
    "2005-fransa-bisiklet-turu",
    "2018-akdeniz-oyunlari",
    "1993-football-league-cup-finali",
    "2019-20-2-lig",
    "borat",
    "d4dj",
    "royal-air-maroc",
    "cicek-hastaligi",
    "teslis",
    "merkezsiz-finans",
    "suriye-sosyal-milliyetci-partisi",
    "joseph-conrad",
    "iii-vlad",
    "kisa-sureli-bellek",
    "almanya-da-egitim",
    "bati-felsefesi-tarihi",
    "trento-konsili",
    "ivan-moskvitin",
    "ceviz-kabugundaki-evren",
    "yildiz-gecidi-atlantis",
    "unas-yildiz-gecidi",
    "gercek-mu-min-sendromu",
    "atlasglobal",
    "turk-telekom",
    "bursa-buyuksehir-belediye-stadyumu",
    "serpil-cakir",
    "meta",
    "lagertha",
    "irredantizm",
    "etnik-milliyetcilik",
    "amerikan-bagimsizlik-bildirisi",
    "gelinlik",
    "mumya",
    "celaleddin-harezmsah",
    "saga",
    "windows-server-2008",
    "qnb-turkiye",
    "hamamatsu",
    "1967-mudurnu-depremi",
    "yakapinar-yuregir",
    "kizil-meydan",
    "yerkurenin-jeolojik-tarihi",
    "italya-da-covid-19-pandemisi",
    "karelya-nin-posta-tarihi-ve-posta-pullari",
    "2020-azerbaycan-genel-secimleri",
    "dblp",
    "azerbaycan-vahit-komunist-partisi",
    "mevlut-karakaya",
    "ayhatun-atesin",
    "yeniler-grubu",
    "hasanpasa-gazhanesi",
    "yasar-kemal-bibliyografyasi",
    "tulum-hayri",
    "ramazanoglu-huseyin-riza-pasa",
    "ermenistan-kulturu",
    "diyarbakir-in-ilceleri",
    "ayse-pasali-cinayeti",
    "bursa-sehirlerarasi-otobus-terminali",
    "thirty-minutes-over-tokyo",
    "yuksekogretim-kurumlari-sinavi",
    "kandidat",
    "mo-88",
    "kuru-hastalik",
    "niteroi",
    "on-iki-koloni",
    "bilgi-yayinevi",
    "beyaz-gul-grup",
    "dram",
    "siber-savas",
    "elektronik-tasarim-otomasyonu",
    "28-nm-uretim-sureci",
    "gereksinim-cozumleme",
    "algoritma-analizi",
    "birinci-tirnovo-isyani",
    "sirem-ilce",
    "izcilik",
    "umberto-eco",
    "altay-dilleri",
    "windows-nt-4-0",
    "devlet-su-isleri-genel-mudurlugu",
    "arda-kralliklari",
    "flash-gordon",
    "fikret-hakan",
    "nelson-mandela",
    "populer-kulturde-schrodinger-in-kedisi",
    "mimarlik-teorisi",
    "gemstone-s-veri-tabani",
    "cok-yongali-modul",
    "karbonhidrat",
    "oylama",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def is_clean(sentence: str) -> bool:
    """Okuma akışında güvenle kullanılabilecek kaynak cümle."""
    text = (sentence or "").strip()
    if not text or not (text[0].isupper() or text[0].isdigit()):
        return False
    return not any(pattern.search(text) for pattern in SKIP_PATTERNS)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()

    state = load_json(STATE_PATH)
    added = {record_id for run in state.get("runs", []) for record_id in run.get("records", [])}
    paths = sorted(
        path for path in APPROVED_DIR.glob("*.json") if not path.name.startswith("refs-")
    )
    records: list[dict[str, Any]] = []
    for path in paths:
        record = load_json(path)
        record["_path"] = str(path)
        records.append(record)

    repair: list[dict[str, Any]] = []
    remove: list[dict[str, Any]] = []
    for record in records:
        if record.get("id") not in added:
            continue
        if str(record.get("id")) in OFF_TOPIC_IDS:
            remove.append(record)
            continue
        original = record.get("detail_sentences", []) or []
        sentences = [text for text in original if is_clean(text)]
        if len(sentences) < MIN_SENTENCES:
            remove.append(record)
        elif len(sentences) != len(original):
            repair.append((record, sentences))

    print(f"Onarılacak kayıt: {len(repair)}; kaldırılacak kayıt: {len(remove)}")
    if not args.confirm:
        for record, sentences in repair[:10]:
            print(f"  ~ {record['id']}: {len(record['detail_sentences'])} -> {len(sentences)} cümle")
        for record in remove[:10]:
            print(f"  - {record['id']}: {record['title']}")
        print("DRY RUN: hiçbir dosya değiştirilmedi.")
        return 0

    for record, sentences in repair:
        record["core_sentence"] = sentences[0][:400]
        record["detail_sentences"] = sentences
        record["time_span"] = infer_span(sentences)
        record["place"] = infer_place(sentences)
        note = record.get("detail_sentence_note", "")
        record["detail_sentence_note"] = (note + " Artık cümleler denetimde kaldırıldı.").strip()
        write_json(Path(record.pop("_path")), record)

    removed_ids = {str(record["id"]) for record in remove}
    for record in records:
        record.pop("_path", None)
    for record in remove:
        record_id = str(record["id"])
        (APPROVED_DIR / f"{record_id}.json").unlink(missing_ok=True)
        (APPROVED_DIR / f"refs-{record_id}.json").unlink(missing_ok=True)
        reason = (
            "disiplin/eğlence eseri filtresi"
            if str(record["id"]) in OFF_TOPIC_IDS
            else "cümle kalitesi"
        )
        state.setdefault("failed_titles", {})[str(record["title"])] = reason
        for run in state.get("runs", []):
            run["records"] = [item for item in run.get("records", []) if item != record_id]
    processed = set(state.get("processed_titles", []))
    processed.update(removed_ids)
    state["processed_titles"] = sorted(processed)

    rebuilt = 0
    if removed_ids:
        records = [record for record in records if str(record.get("id")) not in removed_ids]
        for path in sorted(APPROVED_DIR.glob("refs-*.json")):
            payload = load_json(path)
            entries = []
            for label in ("Benzer Olaylar", "İlgili Kavramlar"):
                entries.extend(payload.get(label, []) or [])
            if not any(str(entry.get("id")) in removed_ids for entry in entries):
                continue
            record = load_json(APPROVED_DIR / f"{path.name[5:-5]}.json")
            write_json(path, build_refs_payload(record, records))
            rebuilt += 1

    write_json(STATE_PATH, state)
    print(f"Onarılan: {len(repair)}; kaldırılan: {len(remove)}; yenilenen referans: {rebuilt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
