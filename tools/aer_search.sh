#!/bin/bash
# Search aliexpress.ru (prices in roubles) through its JSON API, one file per query.
#   tools/aer_search.sh <outdir> "query 1" "query 2" ...
#   python3 tools/aer_parse.py <outdir> [rows]
# Needs the Cookie header of a live aliexpress.ru session in Firefox: set FF_COOKIES_CMD to a command
# that prints it for a host, e.g. FF_COOKIES_CMD="python3 ff_cookies.py". Cookies are re-read per query.
# Two quick calls trip the anti-bot (FAIL_SYS_USER_VALIDATE): open any search in Firefox, then retry;
# the script sleeps 25-45 s between queries.
set -eu
: "${FF_COOKIES_CMD:?set FF_COOKIES_CMD to a command that prints the Firefox Cookie header for a host}"
out=$1; shift; mkdir -p "$out"
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0"
for q in "$@"; do
  ck=$($FF_COOKIES_CMD aliexpress.ru)
  f="$out/$(echo "$q" | tr ' /.' '___').json"
  body=$(python3 -c 'import json,sys;print(json.dumps({"searchText":sys.argv[1],"page":1}))' "$q")
  ref=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote_plus(sys.argv[1]))' "$q")
  curl -s -X POST -b "$ck" -A "$UA" -H "Content-Type: application/json" -H "Origin: https://aliexpress.ru" \
    -H "Referer: https://aliexpress.ru/wholesale?SearchText=$ref" -d "$body" \
    https://aliexpress.ru/aer-jsonapi/v1/search -o "$f"
  if grep -q FAIL_SYS_USER_VALIDATE "$f"; then echo "BLOCKED at: $q"; rm "$f"; exit 2; fi
  echo "ok $(wc -c <"$f") $q"
  sleep $((25 + RANDOM % 20))
done
