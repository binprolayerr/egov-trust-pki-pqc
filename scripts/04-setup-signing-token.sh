#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

for cmd in softhsm2-util pkcs11-tool; do
  command -v "$cmd" >/dev/null || { echo "ERROR: missing $cmd (install SoftHSM2 and OpenSC)"; exit 1; }
done

TOKEN_DIR="$ROOT/build/softhsm/tokens"
CONF="$ROOT/build/softhsm/softhsm2.conf"
mkdir -p "$TOKEN_DIR"
chmod 700 "$TOKEN_DIR"
printf 'directories.tokendir = %s\nobjectstore.backend = file\n' "$TOKEN_DIR" > "$CONF"
export SOFTHSM2_CONF="$CONF"

: "${SOFTHSM_USER_PIN:=1234}"
: "${SOFTHSM_SO_PIN:=12345678}"
: "${PKCS11_MODULE:=/usr/lib/softhsm/libsofthsm2.so}"
if [[ ! -f "$PKCS11_MODULE" ]]; then
  for candidate in /usr/lib/x86_64-linux-gnu/softhsm/libsofthsm2.so /usr/lib/softhsm/libsofthsm2.so /usr/lib64/softhsm/libsofthsm2.so; do
    if [[ -f "$candidate" ]]; then PKCS11_MODULE="$candidate"; break; fi
  done
fi
[[ -f "$PKCS11_MODULE" ]] || { echo "ERROR: cannot find libsofthsm2.so; set PKCS11_MODULE"; exit 1; }

if softhsm2-util --show-slots | grep -q 'Label:.*egov-signing-token'; then
  echo "Token already exists. Use scripts/99-clean.sh to reset the disposable lab."
  exit 1
fi

softhsm2-util --init-token --free --label "egov-signing-token" --so-pin "$SOFTHSM_SO_PIN" --pin "$SOFTHSM_USER_PIN"
pkcs11-tool --module "$PKCS11_MODULE" --token-label "egov-signing-token" --login --pin "$SOFTHSM_USER_PIN" \
  --keypairgen --key-type RSA:2048 --id 01 --label "egov-signing-key" --usage-sign
mkdir -p build/softhsm
printf '%s\n' "$PKCS11_MODULE" > build/softhsm/module.path
printf '%s\n' "Token and RSA signing key created. This is a software token, not a hardware HSM."
echo "Keep PINs local; do not commit them."
