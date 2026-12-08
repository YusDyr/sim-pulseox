"""Print the top lots from tools/aer_search.sh output: sales | item id | price RUB | title | store.

    python3 tools/aer_parse.py <outdir> [rows]

Item page: https://aliexpress.ru/item/<id>.html. The price is the cheapest variant of the lot,
often 1 pc or a welcome deal: open the page before quoting it.
"""
import glob
import json
import os
import re
import sys

for f in sorted(glob.glob(sys.argv[1] + "/*.json")):
    items = json.load(open(f))["data"]["productsFeed"]["productsV2"]
    rows = []
    for it in items:
        c = it.get("snippetContainer", {}).get("itemData", {})
        pd, pr = c.get("pdpInfo", {}).get("preloadedData", {}), c.get("properties", {})
        if not pd:
            continue
        sales = int(re.sub(r"\D", "", pd.get("salesCount") or "0") or 0)
        rows.append((sales, pr.get("id"), pd["price"]["value"], pd["title"][:90], pd["store"]["name"], pr.get("isP4p")))
    rows.sort(reverse=True)
    print("==", os.path.basename(f), len(rows))
    for r in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 10]:
        print(f"  {r[0]:>6} | {r[1]} | {r[2]:>6} ₽ | {r[3]} | {r[4]}{' | AD' if r[5] else ''}")
