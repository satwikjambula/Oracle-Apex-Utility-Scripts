#!/usr/bin/env bash
# Validate the APEXlang app with SQLcl (no database connection needed).
#   SQLCL_BIN=/path/to/sqlcl/bin/sql ./validate.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${SQLCL_BIN:=sql}"
out=$("$SQLCL_BIN" /nolog 2>&1 <<'EOF'
apex validate -input apex-utility-showcase
exit
EOF
) || true
printf '%s\n' "$out"
# SQLcl can print validation errors and still exit 0, so check for the success marker.
grep -Fq "Validation successful" <<<"$out" || { echo "APEXlang validation FAILED" >&2; exit 1; }
