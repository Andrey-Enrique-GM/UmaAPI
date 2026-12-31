import json
from pathlib import Path



API_BASE = "https://andrey-enrique-gm.github.io/UmaAPI/api/v1"
UMA_BASE = f"{API_BASE}/uma"

RAW_FILE = Path("data/umapyoi_raw.json")
EXTRAS_FILE = Path("data/extras.json")
API_DIR = Path("api/v1")
OUT_DIR = API_DIR / "uma"


def write_json(path: Path, data: dict):
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8") as out:
    json.dump(data, out, ensure_ascii=False, indent=2)


def build():
  OUT_DIR.mkdir(parents=True, exist_ok=True)

  with RAW_FILE.open("r", encoding="utf-8") as f:
    raw_data = json.load(f)

  extras_data = {}
  if EXTRAS_FILE.exists():
    with EXTRAS_FILE.open("r", encoding="utf-8") as f:
      extras_data = json.load(f)

  results = []

  # Buckets para los endpoints filtrados
  filters = {
      "strategy": {"front": [], "pace": [], "late": [], "end": []},
      "surface": {"turf": [], "dirt": []},
      "distance": {"sprint": [], "mile": [], "medium": [], "long": []},
  }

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

    # Guardar por nombre y por ID
    write_json(OUT_DIR / f"{slug}.json", uma)
    if game_id is not None:
      write_json(OUT_DIR / f"{game_id}.json", uma)

    uma_ref = {"name": slug, "url": f"{UMA_BASE}/{slug}.json"}
    results.append(uma_ref)

    # Clasificar en los filtros si la uma tiene aptitudes con rango "A"
    aptitudes = uma.get("aptitudes") or {}
    for category, keys in filters.items():
      cat_values = aptitudes.get(category) or {}
      for key in keys:
        if cat_values.get(key) == "A":
          filters[category][key].append(uma_ref)

  # Índice principal: /api/v1/uma/index.json
  write_json(
      OUT_DIR / "index.json",
      {"count": len(results), "results": results},
  )

  # Generar endpoints filtrados: /api/v1/{category}/{key}.json y su index.json
  for category, keys in filters.items():
    cat_index = []
    for key, uma_list in keys.items():
      write_json(
          API_DIR / category / f"{key}.json",
          {
              "name": key,
              "category": category,
              "rank": "A",
              "count": len(uma_list),
              "umas": uma_list,
          },
      )
      cat_index.append(
          {"name": key, "url": f"{API_BASE}/{category}/{key}.json"}
      )
    write_json(
        API_DIR / category / "index.json",
        {"count": len(cat_index), "results": cat_index},
    )

  print(f"Listo: {len(results)} umas generadas en {OUT_DIR}/")
  print(f"Filtros generados en {API_DIR}/strategy, surface y distance.")


if __name__ == "__main__":
  build()
