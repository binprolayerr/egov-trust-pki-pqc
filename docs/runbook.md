# Sổ tay vận hành lab PKI-PQC

## Môi trường
Linux/macOS/WSL2; OpenSSL 3.x; Bash; Python 3.9+. Week 3 cần OpenSSL build có native ML-KEM, ML-DSA và SLH-DSA (khuyến nghị 3.5+). OpenSSL 3.x không mặc nhiên có PQC. RA hiện chỉ là bước phê duyệt mô phỏng; authorization Week 2 dùng danh tính giả lập, chưa có IdP/OIDC.

## Week 1 — PKI
```bash
./scripts/00-check-prereqs.sh
./scripts/01-build-pki-lab.sh
./scripts/02-test-pki-lab.sh
./scripts/03-softhsm-smoke.sh
```
Artifacts và khóa thử nghiệm nằm trong build/; SoftHSM2 là software token, không phải HSM vật lý.

## Week 2 — Authorization / signing intent
```bash
mkdir -p build
printf 'Synthetic administrative document\nCase: DEMO-0001\nVersion: 1\n' > build/demo-document.txt
python3 src/signing_poc.py authorize --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
python3 src/signing_poc.py create-intent --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
./scripts/05-test-authorization-signing.sh
./scripts/04-setup-signing-token.sh
```
Actor CLI chưa được xác thực bởi IdP; nonce chưa được lưu/tiêu thụ một lần; intent chưa được ký mật mã; SoftHSM key chưa nối vào remote signing flow.

## Week 3 — PQC functional lab

Ba thuật toán được thực thi là ML-KEM-768 (FIPS 203), ML-DSA-65 (FIPS 204) và SLH-DSA-SHA2-128s (FIPS 205). FN-DSA/FIPS 206 và HQC không được giả lập hoặc tuyên bố đã chuẩn hóa.

```bash
chmod +x scripts/06-pqc-lab.sh
./scripts/06-pqc-lab.sh
./scripts/06-pqc-lab.sh --iterations 10
OPENSSL=/path/to/openssl ./scripts/06-pqc-lab.sh --iterations 5
```

Runner sinh khóa, thực hiện KEM encaps/decaps, ký/xác minh và negative tests. JSON và artifacts nằm trong build/pqc/results.json và build/pqc/; không commit khóa.

**Kết quả kỳ vọng**
- ML-KEM: shared secret gửi/nhận trùng nhau. Ciphertext hợp lệ về độ dài nhưng bị sửa phải đi qua implicit rejection và sinh secret khác; không đòi API báo lỗi rõ ràng.
- ML-DSA và SLH-DSA: chữ ký nguyên vẹn verify thành công; sửa message hoặc signature phải bị từ chối.
- Thời gian báo median của các lần chạy trên máy hiện tại, không phải benchmark công bằng giữa các máy.
- Kích thước PEM là kích thước container, không phải raw FIPS size.

Nếu thuật toán không hỗ trợ, kiểm tra:
```bash
openssl version
openssl list -kem-algorithms
openssl list -signature-algorithms
```

**Ranh giới:** ML-KEM không xác thực peer; hybrid KEM không tự mang lại PQ authentication. Functional pass không phải FIPS validation, constant-time/side-channel assurance, X.509/CMS interoperability hay production readiness. Week 3 chưa thay CA/TSA RSA, chưa phát hành PQ certificate, chưa tích hợp PQ signing vào signing intent hoặc PKCS#11.

## Dọn dẹp
```bash
./scripts/99-clean.sh
```
Lệnh xóa toàn bộ build/, chỉ chạy khi chấp nhận mất artifacts.

## Giới hạn bảo mật
Chỉ dùng danh tính, tài liệu và khóa thử nghiệm. Không dùng cho tài liệu thật hoặc dịch vụ production.
