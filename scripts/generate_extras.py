import json
from pathlib import Path



UMADB_FILE = Path("data/umamusumedb_characters.json")
RAW_FILE = Path("data/umapyoi_raw.json")
EXTRAS_FILE = Path("data/extras.json")


def safe_parse_json(value):
  if isinstance(value, str):
    try:
      return json.loads(value)
    except json.JSONDecodeError:
      return None
  return value


def main():
  with UMADB_FILE.open("r", encoding="utf-8") as f:
    umadb = json.load(f)

  with RAW_FILE.open("r", encoding="utf-8") as f:
    umapyoi = json.load(f)

  # Mapear game_id -> registro base en umamusumedb (prioriza traje base terminado en 01)
  by_char_id = {}
  for entry in umadb:
    cid = entry.get("char_id")
    card_id = entry.get("card_id", 0)
    if cid is None:
      continue
    if cid not in by_char_id or str(card_id).endswith("01"):
      by_char_id[cid] = entry

  extras = {}
  matched = 0
  missing = []

  for item in umapyoi:
    slug = item.get("preferred_url") or item.get("name_en_internal")
    game_id = item.get("game_id")
    if not slug or not game_id:
      continue

    entry = by_char_id.get(game_id)
    if not entry:
      missing.append({"name": slug, "game_id": game_id})
      continue

    raw_apt = safe_parse_json(entry.get("aptitudes")) or {}
    raw_stats = safe_parse_json(entry.get("initial_stats")) or {}
    raw_growth = safe_parse_json(entry.get("growth_rates")) or {}
    raw_unique = safe_parse_json(entry.get("unique_skill")) or {}

    extras[slug] = {
        "rarity": entry.get("rarity"),
        "cv": entry.get("cv"),
        "aptitudes": {
            "surface": {
                "turf": raw_apt.get("turf"),
                "dirt": raw_apt.get("dirt"),
            },
            "distance": {
                "sprint": raw_apt.get("sprint"),
                "mile": raw_apt.get("mile"),
                "medium": raw_apt.get("medium"),
                "long": raw_apt.get("long"),
            },
            "strategy": {
                "front": raw_apt.get("escape"),
                "pace": raw_apt.get("lead"),
                "late": raw_apt.get("between"),
                "end": raw_apt.get("chase"),
            },
        },
        "stats": {
            "speed": raw_stats.get("speed"),
            "stamina": raw_stats.get("stamina"),
            "power": raw_stats.get("power"),
            "guts": raw_stats.get("guts"),
            "wit": raw_stats.get("wisdom"),
        },
        "growth_rates": {
            "speed": raw_growth.get("speed"),
            "stamina": raw_growth.get("stamina"),
            "power": raw_growth.get("power"),
            "guts": raw_growth.get("guts"),
            "wit": raw_growth.get("wisdom"),
        },
        "unique_skill": raw_unique or None,
    }
    matched += 1

  EXTRAS_FILE.parent.mkdir(parents=True, exist_ok=True)
  with EXTRAS_FILE.open("w", encoding="utf-8") as f:
    json.dump(extras, f, ensure_ascii=False, indent=2)

  print(f"Listo: {matched} umas enriquecidas en {EXTRAS_FILE}")
  print(f"Sin datos en umamusumedb (NPCs / aún no jugables): {len(missing)}")


if __name__ == "__main__":
  main()
  