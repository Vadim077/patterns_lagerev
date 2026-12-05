#!/usr/bin/env bash
set -e

API="http://127.0.0.1:8080/api/entities"
PY="./.venv/Scripts/python.exe"
[ -f "$PY" ] || PY="python"

format_recipe() {
    "$PY" -c '
import json, sys
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
r = json.load(sys.stdin)
out = {
    "id": r["id"],
    "name": r["name"],
    "brutto": r["brutto"],
    "netto": r["netto"],
    "rows": [
        {
            "id": x["id"],
            "name": x["name"],
            "nomenclature_id": x["nomenclature"]["id"],
            "brutto": x["brutto"],
            "netto": x["netto"],
        }
        for x in r.get("rows", [])
    ],
}
print(json.dumps(out, indent=2, ensure_ascii=False))
'
}

read -r RECIPE_ID ITEM_ID < <(curl -fsS "$API" | "$PY" -c '
import json, sys
sys.stdin.reconfigure(encoding="utf-8")
data = json.load(sys.stdin)
recipe = next(r for r in data["recipe_model"] if "Ромашка" in r["name"])
row = next(x for x in recipe["rows"] if "Коробка" in x["nomenclature"]["name"])
print(recipe["id"], row["nomenclature"]["id"])
' | tr -d '\r')

echo "Список рецептов (до удаления):"
curl -fsS "$API" | "$PY" -c '
import json, sys
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
data = json.load(sys.stdin)
print(json.dumps([{"id": r["id"], "name": r["name"]} for r in data["recipe_model"]], indent=2, ensure_ascii=False))
'

echo "Состав рецепта ДО удаления:"
curl -fsS "$API/recipe_model/$RECIPE_ID" | format_recipe

echo "Удаляем номенклатуру $ITEM_ID:"
curl -fsS -X DELETE -w "\nHTTP %{http_code}\n" "$API/nomenclature_model/$ITEM_ID"

echo "Состав рецепта ПОСЛЕ удаления:"
curl -fsS "$API/recipe_model/$RECIPE_ID" | format_recipe
