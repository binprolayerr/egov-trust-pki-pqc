#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
command -v python3 >/dev/null || { echo "ERROR: python3 is required"; exit 1; }
mkdir -p build
printf 'Synthetic administrative document\nCase: DEMO-0001\nVersion: 1\n' > build/demo-document.txt

python3 src/signing_poc.py authorize --actor carol-signer --case-id DEMO-0001 \
  --workflow-state approved --document build/demo-document.txt
python3 src/signing_poc.py create-intent --actor carol-signer --case-id DEMO-0001 \
  --workflow-state approved --document build/demo-document.txt

if python3 src/signing_poc.py authorize --actor alice-clerk --case-id DEMO-0001 \
  --workflow-state approved --document build/demo-document.txt; then
  echo "ERROR: unauthorized actor unexpectedly received direct signing permission"
  exit 1
else
  echo "PASS: unauthorized direct signing was denied"
fi

if python3 src/signing_poc.py authorize --actor carol-signer --case-id DEMO-0001 \
  --workflow-state draft --document build/demo-document.txt; then
  echo "ERROR: unapproved workflow unexpectedly allowed signing"
  exit 1
else
  echo "PASS: unapproved workflow was denied"
fi

echo "Authorization and signing-intent checks passed."
echo "Note: these tests do not claim a real IdP, production workflow engine, or completed PKCS#11 remote-signing service."
