# EGOV TRUST PKI PQC

**Phạm vi:** kiến trúc, threat model, ánh xạ tiêu chuẩn, phòng lab PKI thử nghiệm (CA/RA, OCSP, TSA), authorization/delegation PoC, signing intent và danh mục khóa/bí mật.

> Đây là PoC cục bộ phục vụ mục đích giáo dục, chỉ sử dụng danh tính giả lập và khóa thử nghiệm. Không phải CA production, dịch vụ tin cậy đủ điều kiện hay hệ thống có giá trị pháp lý.

## Yêu cầu hệ thống

- OpenSSL 3.x trở lên.
- Bash và các tiện ích hệ thống thông dụng.
- Python 3.9+ (thư viện chuẩn) cho authorization PoC.
- Tùy chọn: SoftHSM2 + OpenSC (`softhsm2-util`, `pkcs11-tool`).
- Khuyên dùng Linux, macOS hoặc WSL2.

## Bắt đầu nhanh — PKI

```bash
git clone https://github.com/binprolayerr/egov-trust-pki-pqc
cd egov-trust-pki-pqc
chmod +x scripts/*.sh
./scripts/00-check-prereqs.sh
./scripts/01-build-pki-lab.sh
./scripts/02-test-pki-lab.sh
```

## Authorization và signing intent

Chính sách mẫu nằm trong `config/authorization-policy.json`; mã PoC nằm trong `src/signing_poc.py`.

```bash
mkdir -p build
printf 'Synthetic administrative document\nCase: DEMO-0001\nVersion: 1\n' > build/demo-document.txt
python3 src/signing_poc.py authorize --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
python3 src/signing_poc.py create-intent --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
./scripts/05-test-authorization-signing.sh
```

Signing intent ghi lại actor, case ID, SHA-256 tài liệu, workflow state, nonce, expiry và policy version. Đây là PoC; actor nhập qua CLI chưa được xác thực bởi IdP, nonce chưa có cơ chế tiêu thụ một lần và intent chưa được ký mật mã.

## SoftHSM2 / PKCS#11

```bash
./scripts/03-softhsm-smoke.sh
./scripts/04-setup-signing-token.sh
```

Các script tạo software token và khóa thử nghiệm. SoftHSM2 không phải HSM vật lý; khóa token hiện chưa được nối thành dịch vụ ký từ xa đầu-cuối với signing intent.

## Cấu trúc repository

- `config/openssl/` — cấu hình OpenSSL cho CA và TSA.
- `config/authorization-policy.json` — danh tính giả lập, role, permission, workflow và delegation.
- `src/signing_poc.py` — kiểm tra authorization và tạo signing intent.
- `scripts/` — script kiểm tra prereq, dựng PKI, kiểm thử, tạo token và dọn dẹp.
- `docs/architecture.md` — kiến trúc và luồng tin cậy.
- `docs/threat-model.md` — tài sản, STRIDE, biện pháp giảm thiểu và rủi ro tồn dư.
- `docs/standards-map.md` — ánh xạ tiêu chuẩn và phạm vi triển khai.
- `docs/key-inventory.md` — danh mục khóa/bí mật và cấp độ bảo vệ.
- `docs/runbook.md` — hướng dẫn cài đặt, chạy và khắc phục sự cố.

## Dọn dẹp

```bash
./scripts/99-clean.sh
```

Thư mục `build/` chứa khóa bí mật và dữ liệu sinh ra, được Git ignore. Không commit khóa, PIN hoặc dữ liệu thật.
