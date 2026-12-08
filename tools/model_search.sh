#!/bin/bash
# Search 3D-model sites that answer scripts (Printables GraphQL, MakerWorld API).
#   tools/model_search.sh "pulse oximeter" "spo2" ...
# Thingiverse and GrabCAD sit behind a Cloudflare challenge: search them in the browser.
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0"
for q in "$@"; do
  echo "## printables: $q"
  curl -s https://api.printables.com/graphql/ -H 'content-type: application/json' -H "User-Agent: $UA" \
    -H 'Origin: https://www.printables.com' \
    --data "$(python3 -c 'import json,sys;print(json.dumps({"query":"query{searchPrints2(query:%s,limit:25){items{id name license{name} downloadCount}}}" % json.dumps(sys.argv[1])}))' "$q")" |
    python3 -c 'import json,sys
for i in json.load(sys.stdin)["data"]["searchPrints2"]["items"]:
    print("  https://www.printables.com/model/%s | %s | %s | dl %s" % (i["id"], i["name"], i["license"]["name"], i["downloadCount"]))'
  echo "## makerworld: $q"
  curl -s -G https://makerworld.com/api/v1/search-service/select/design2 --data-urlencode "keyword=$q" -d limit=20 \
    -H "User-Agent: $UA" |
    python3 -c 'import json,sys
for h in json.load(sys.stdin).get("hits", []):
    print("  https://makerworld.com/en/models/%s | %s | %s | dl %s" % (h["id"], h["title"], h.get("license"), h.get("downloadCount")))'
  sleep 2
done
# Details of one Printables model (description, files):
#   query{print(id:"<id>"){name summary description license{name} user{publicUsername} stls{name}}}
# MakerWorld: GET https://makerworld.com/api/v1/design-service/design/<id>
