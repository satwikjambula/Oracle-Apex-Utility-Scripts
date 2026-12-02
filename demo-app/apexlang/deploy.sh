#!/usr/bin/env bash
# Import the APEXlang app into a workspace schema, installing the supporting objects
# (tables, seed data, packages, ORDS module, endpoint rows) in the same run.
#   SQLCL_BIN=/path/to/sql SQLCL_CONNECTION_STRING='user/pass@host:1521/service' ./deploy.sh
# For Autonomous Database use a wallet connection string, e.g. user/pass@mydb_high with
# SQLcl's -cloudconfig option set via SQLCL_OPTS.
set -euo pipefail
cd "$(dirname "$0")"
: "${SQLCL_BIN:=sql}"
: "${SQLCL_CONNECTION_STRING:?set SQLCL_CONNECTION_STRING}"
"$SQLCL_BIN" ${SQLCL_OPTS:-} "$SQLCL_CONNECTION_STRING" <<'EOF'
begin
  apex_application_install.set_auto_install_sup_obj(p_auto_install_sup_obj => true);
end;
/
apex import -input apex-utility-showcase
exit
EOF
