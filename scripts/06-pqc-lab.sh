#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v python3 >/dev/null || { echo "python3 is required" >&2; exit 1; }
OPENSSL_BIN="${OPENSSL:-openssl}"
command -v "$OPENSSL_BIN" >/dev/null || { echo "OpenSSL not found: $OPENSSL_BIN" >&2; exit 1; }
echo "== EGOV PKI-PQC Week 3 =="; "$OPENSSL_BIN" version
echo "Requires an OpenSSL build with ML-KEM, ML-DSA and SLH-DSA support (recommended 3.5+)."
exec python3 src/pqc_lab.py --openssl "$OPENSSL_BIN" "$@"
