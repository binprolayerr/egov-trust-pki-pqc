# EGOV TRUST PKI PQC

**Phạm vi:** PKI lab (CA/OCSP/TSA), authorization/delegation PoC, signing intent và PQC functional lab.

> PoC cục bộ phục vụ giáo dục, chỉ dùng danh tính giả lập và khóa thử nghiệm. Không phải CA production hay dịch vụ tin cậy có giá trị pháp lý.

## Yêu cầu
- OpenSSL 3.x; Week 3 cần build có ML-KEM, ML-DSA, SLH-DSA (khuyến nghị 3.5+).
- Bash; Python 3.9+ (chỉ thư viện chuẩn).
- Tùy chọn: SoftHSM2 và OpenSC.

## PKI quick start
```bash
git clone https://github.com/binprolayerr/egov-trust-pki-pqc
cd egov-trust-pki-pqc
chmod +x scripts/*.sh
./scripts/00-check-prereqs.sh
./scripts/01-build-pki-lab.sh
./scripts/02-test-pki-lab.sh
```

## Week 2 — Authorization
Policy: config/authorization-policy.json; implementation: src/signing_poc.py.
```bash
mkdir -p build
printf 'Synthetic administrative document\nCase: DEMO-0001\nVersion: 1\n' > build/demo-document.txt
python3 src/signing_poc.py create-intent --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
./scripts/05-test-authorization-signing.sh
```
Actor CLI chưa được IdP xác thực; nonce chưa được tiêu thụ một lần; intent chưa được ký mật mã.

## Week 3 — PQC
- FIPS 203 ML-KEM-768: encapsulation/decapsulation, shared-secret equality, ciphertext tampering.
- FIPS 204 ML-DSA-65: sign/verify, context string, altered-message/signature rejection.
- FIPS 205 SLH-DSA-SHA2-128s: sign/verify và negative tests.

```bash
./scripts/06-pqc-lab.sh
./scripts/06-pqc-lab.sh --iterations 10
```
Artifacts và JSON kết quả nằm trong build/pqc/. Xem docs/runbook.md để biết yêu cầu, diễn giải và giới hạn.

ML-KEM không xác thực peer. PEM size không phải raw FIPS size. Functional pass không phải FIPS validation hay side-channel assurance. Lab chưa tích hợp PQC vào X.509/CMS, CA/TSA hoặc remote signing.

## SoftHSM2
```bash
./scripts/03-softhsm-smoke.sh
./scripts/04-setup-signing-token.sh
```
SoftHSM2 là software token; chưa nối vào remote signing đầu-cuối.

## Thành phần chính
- config/: OpenSSL profiles và authorization policy.
- src/signing_poc.py: authorization và signing intent.
- src/pqc_lab.py: PQC functional tests.
- scripts/: setup, test và cleanup.
- docs/: architecture, threat model, standards map, key inventory, runbook.

`build/` chứa khóa và artifacts, được Git ignore. Không commit bí mật.
