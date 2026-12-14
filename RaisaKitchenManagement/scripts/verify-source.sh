#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for test in remote_policy_test remote_access_test driver_ops_test customer_address_test whatsapp_receipt_test; do
  bash "tests/$test.sh"
done
bash tests/receipt150_test.sh
bash tests/v154_model_test.sh
bash tests/v157_model_test.sh
bash tests/audit162_test.sh
bash tests/v165_model_test.sh
python3 tests/v159_backup_sql.py
python3 tests/v160_print_sql.py
python3 tests/audit162_sql.py
python3 tests/v157_migration.py
python3 tests/schema_test.py
bash tests/workflow_alert153_test.sh
bash tests/v112_policy_flow_test.sh
bash tests/v114_kot_access_test.sh
python3 tests/sync_queue_test.py
python3 tests/v143_retirement_source.py
bash tests/voice174_adapter_compile.sh
node --check app/src/main/assets/app.js
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
javac -d "$work" tests/ParseJava.java
java -cp "$work" ParseJava app/src/main/java
