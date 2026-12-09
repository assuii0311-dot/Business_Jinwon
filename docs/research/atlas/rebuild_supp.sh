#!/usr/bin/env bash
# 보충 수집을 합친 뒤 도감·비용·구간 지도를 다시 만든다.
# Usage: bash rebuild_supp.sh <작업 폴더>
#   작업 폴더에는 extract_atlas.py로 만든 in/G*/ 가 있어야 한다(build_atlas.py가 ID·주소를 대조한다).
#   묶음 결과(groups/G*.json)는 작업 폴더의 out/로 복사한다.
# 순서: 1) 새 유형(NS-)을 더한 유형 목록 2) 보충 가격 점 → 비용 3) 유형별 보충 층(결정 칸 등) 4) 도감 5) 구간 지도 6) 엑셀 계산값
set -euo pipefail
A="$(cd "$(dirname "$0")" && pwd)"
RES="$(cd "$A/.." && pwd)"
W="${1:?작업 폴더}"
mkdir -p "$W/out" "$W/site" "$W/reclass"
cp "$A"/groups/G*.json "$W/out/"
cp "$A/build_atlas.py" "$A/costxl.py" "$A/build_segmap.py" "$A/segmap.tpl.html" "$W/"
cp "$A/index.html" "$W/site/index.html"
if [ -f "$A/reclass/reclass.json" ]; then cp "$A/reclass/reclass.json" "$W/reclass/"; else rm -f "$W/reclass/reclass.json"; fi
# 1) 유형 목록(비용·보충 층 없이)
rm -f "$W/cost.json" "$W/supp.json"
(cd "$W" && python3 build_atlas.py > /dev/null)
cp "$W/site/atlas.json" "$A/atlas.json"
# 2) 비용
python3 "$A/cost/supp_points.py" "$RES"
python3 "$A/cost/build_cost.py" "$A/cost.json" | head -3
cp "$A/cost.json" "$W/cost.json"
# 3) 보충 층
python3 "$A/supp_layer.py" "$RES" "$A/supp.json" "$A/cost.json"
cp "$A/supp.json" "$W/supp.json"
# 4) 도감(저장소로 복사)
(cd "$W" && python3 build_atlas.py "$RES" | tail -30)
# 5) 구간 지도
(cd "$W" && python3 build_segmap.py "$RES")
# 6) 엑셀 계산값
D="$(mktemp -d)"
(cd "$D" && soffice --headless --calc --convert-to xlsx --outdir "$D/o" "$RES/device-atlas.xlsx" > /dev/null 2>&1 && cp "$D/o/device-atlas.xlsx" "$RES/device-atlas.xlsx") || echo "엑셀 다시 계산 실패: LibreOffice로 열어 저장"
rm -rf "$D"
echo "끝: $RES/device-atlas.html, device-atlas.xlsx, segment-map.html"
