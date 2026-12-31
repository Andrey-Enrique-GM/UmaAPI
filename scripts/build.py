import json
from pathlib import Path



BASE_URL = "https://andrey-enrique-gm.github.io/UmaAPI/api/v1/uma"

RAW_FILE = Path("data/umapyoi_raw.json")
EXTRAS_FILE = Path("data/extras.json")
OUT_DIR = Path("api/v1/uma")


def build():
  OUT_DIR.mkdir(parents=True, exist_ok=True)

  with RAW_FILE.open("r", encoding="utf-8") as f:
    raw_data = json.load(f)

  extras_data = {}
  if EXTRAS_FILE.exists():
    with EXTRAS_FILE.open("r", encoding="utf-8") as f:
      extras_data = json.load(f)

  results = []

  for item in raw_data:
    slug = item.get("preferred_url") or item.get("name_en_internal")
    game_id = item.get("game_id")

    if not slug:
      continue

    uma = {
        "id": game_id,
        "internal_id": item.get("id"),
        "name": slug,
        "display_name": {
            "en": item.get("name_en"),
            "jp": item.get("name_jp"),
        },
        "colors": {
            "main": item.get("color_main"),
            "sub": item.get("color_sub"),
        },
        "profile": {
            "birth_month": item.get("birth_month"),
            "birth_day": item.get("birth_day"),
            "height": item.get("height"),
            "sizes": {
                "b": item.get("size_b"),
                "w": item.get("size_w"),
                "h": item.get("size_h"),
            },
        },
        "sprites": {"thumb": item.get("thumb_img")},
    }

    # Mezclar aptitudes, stats, growth_rates, unique_skill, rarity y cv si existen
    if slug in extras_data:
      uma.update(extras_data[slug])

    # Guardar por nombre: /api/v1/uma/gentildonna.json
    with (OUT_DIR / f"{slug}.json").open("w", encoding="utf-8") as out:
      json.dump(uma, out, ensure_ascii=False, indent=2)

    # Guardar por ID: /api/v1/uma/1116.json
    if game_id is not None:
      with (OUT_DIR / f"{game_id}.json").open("w", encoding="utf-8") as out:
        json.dump(uma, out, ensure_ascii=False, indent=2)

    results.append({"name": slug, "url": f"{BASE_URL}/{slug}.json"})

  # Guardar índice principal: /api/v1/uma/index.json
  index_payload = {"count": len(results), "results": results}
  with (OUT_DIR / "index.json").open("w", encoding="utf-8") as out:
    json.dump(index_payload, out, ensure_ascii=False, indent=2)

  print(f"Listo: {len(results)} umas generadas en {OUT_DIR}/")


if __name__ == "__main__":
  build()
