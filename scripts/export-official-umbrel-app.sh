#!/usr/bin/env bash
# Export pavlenex-proto-fleet/ into an unprefixed proto-fleet/ directory
# conforming to official getumbrel/umbrel-apps submission rules (no icon field,
# empty gallery array, unprefixed id and container/export names).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_ROOT="${1:-${REPO_ROOT}/dist/official}"
DEST="${OUT_ROOT}/proto-fleet"

rm -rf "$DEST"
mkdir -p "$DEST"
cp -R "${REPO_ROOT}/pavlenex-proto-fleet/." "$DEST/"

sed -i.bak \
  -e 's/pavlenex-proto-fleet/proto-fleet/g' \
  -e 's/APP_PAVLENEX_PROTO_FLEET_/APP_PROTO_FLEET_/g' \
  "$DEST/docker-compose.yml" "$DEST/exports.sh"
rm -f "$DEST/docker-compose.yml.bak" "$DEST/exports.sh.bak"

python3 - "$DEST/umbrel-app.yml" <<'PY'
import pathlib, re, sys

path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
text = text.replace("id: pavlenex-proto-fleet", "id: proto-fleet", 1)
# Remove Community Store icon line (official store hosts icons externally)
text = re.sub(r"^icon:.*\n", "", text, flags=re.MULTILINE)
# Remove Community Store disclaimer paragraph for official store package
text = re.sub(
    r"  Unofficial, community-maintained open-source Umbrel package for Proto Fleet\..*?\n\n\n",
    "",
    text,
    flags=re.DOTALL,
)
# Official store uses empty gallery: [] and upstream support URL
text = re.sub(
    r"^gallery:\n(?:  - .*\n)+",
    "gallery: []\n",
    text,
    flags=re.MULTILINE,
)
text = text.replace(
    "support: https://github.com/pavlenex/umbrel-proto-fleet/issues",
    "support: https://github.com/block/proto-fleet/issues",
)
path.write_text(text, encoding="utf-8")
PY

echo "Exported official getumbrel/umbrel-apps package to: $DEST"
