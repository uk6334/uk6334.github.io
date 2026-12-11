#!/usr/bin/env bash
# sitemap.xml에 있는 주소를 IndexNow(https://api.indexnow.org/indexnow)로 알린다.
# 사이트를 GitHub Pages에 올리고 키 파일(<key>.txt)이 실제로 열린 뒤에 실행한다.
# 사용법: ./indexnow.sh            (robots.txt의 Sitemap 주소 사용)
#         ./indexnow.sh https://아이디.github.io/
set -euo pipefail
cd "$(dirname "$0")"

BASE="${1:-$(sed -n 's/^Sitemap: \(.*\)sitemap\.xml$/\1/p' robots.txt)}"
BASE="${BASE%/}/"
KEY="$(tr -d '[:space:]' < indexnow_key.txt)"
HOST="$(printf '%s' "$BASE" | sed -E 's#^https?://([^/]+).*#\1#')"

if [[ -z "$HOST" || "$HOST" == "USERNAME.github.io" ]]; then
  echo "아직 주소가 정해지지 않았습니다(USERNAME). 실제 주소를 넣어서 실행하세요." >&2
  exit 1
fi

if ! grep -q "$BASE" sitemap.xml; then
  echo "sitemap.xml의 주소가 $BASE 와 다릅니다. build.py --base-url $BASE 로 다시 만든 뒤 배포하세요." >&2
  exit 1
fi

echo "키 파일 확인: ${BASE}${KEY}.txt"
curl -fsS "${BASE}${KEY}.txt" >/dev/null || { echo "키 파일이 열리지 않습니다. 배포 후 다시 실행하세요." >&2; exit 1; }

BODY="$(python3 - "$HOST" "$KEY" "$BASE" sitemap.xml <<'PY'
import json, re, sys
host, key, base, sm = sys.argv[1:5]
urls = re.findall(r"<loc>([^<]+)</loc>", open(sm, encoding="utf-8").read())
urls = [u.replace("&amp;", "&") for u in urls]
print(json.dumps({"host": host, "key": key, "keyLocation": base + key + ".txt", "urlList": urls}, ensure_ascii=False))
PY
)"

echo "제출할 주소:"
python3 -c 'import json,sys; [print(" ", u) for u in json.loads(sys.argv[1])["urlList"]]' "$BODY"
curl -sS -o /dev/stderr -w '\nHTTP %{http_code}\n' -X POST "https://api.indexnow.org/indexnow" \
  -H 'Content-Type: application/json; charset=utf-8' --data "$BODY"
