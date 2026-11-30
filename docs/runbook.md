# Sổ tay vận hành lab PKI-PQC

## Chế độ lab được hỗ trợ

Kiểm thử cục bộ trên Linux, macOS hoặc WSL2. Week 1 sử dụng CA/OCSP/TSA của OpenSSL. RA được mô phỏng bằng bước phê duyệt cục bộ, không phải dịch vụ RA độc lập. Phần authorization Week 2 là PoC Python dùng danh tính giả lập; chưa có IdP/OIDC thật.

## Yêu cầu

- OpenSSL 3.x trở lên và Bash.
- Python 3.9+ (chỉ dùng thư viện chuẩn) cho authorization PoC.
- Tùy chọn: SoftHSM2 và OpenSC `pkcs11-tool`.

## Week 1: xây dựng và kiểm thử PKI

```bash
./scripts/00-check-prereqs.sh
./scripts/01-build-pki-lab.sh
./scripts/02-test-pki-lab.sh
```

Dữ liệu sinh ra nằm trong `build/`, bao gồm CA database, khóa thử nghiệm, chứng chỉ, CMS, OCSP và TSA artifacts. Thư mục này được Git ignore.

## Week 1: smoke test SoftHSM2

Cài SoftHSM2 và OpenSC theo trình quản lý gói hệ điều hành, sau đó:

```bash
./scripts/03-softhsm-smoke.sh
```

Đây chỉ là kiểm tra token software hoạt động, không chứng minh bảo vệ phần cứng.

## Week 2: authorization và signing intent

Chính sách mẫu nằm tại `config/authorization-policy.json`. Tạo tài liệu thử nghiệm và chạy:

```bash
mkdir -p build
printf 'Synthetic administrative document\nCase: DEMO-0001\nVersion: 1\n' > build/demo-document.txt
python3 src/signing_poc.py authorize --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
python3 src/signing_poc.py create-intent --actor carol-signer --case-id DEMO-0001 --workflow-state approved --document build/demo-document.txt
```

Signing intent mặc định được ghi tại `build/signing-intent.json`. Nó chứa SHA-256 của tài liệu, actor, case ID, kết quả authorization, nonce, thời hạn và policy version.

Chạy bộ kiểm thử:

```bash
chmod +x scripts/*.sh
./scripts/05-test-authorization-signing.sh
```

Kiểm thử gồm quyền ký hợp lệ, tạo intent, từ chối người không có quyền ký trực tiếp và từ chối workflow chưa approved. Policy có delegation mẫu cho `alice-clerk` trên case `DEMO-0001`; có thể kiểm tra bằng cách truyền actor đó. Delegation chỉ minh họa kiểm tra quyền, không phải quy trình quản trị ủy quyền production.

## Khởi tạo token ký SoftHSM2

```bash
./scripts/04-setup-signing-token.sh
```

Có thể override PIN và đường dẫn module bằng biến môi trường `SOFTHSM_USER_PIN`, `SOFTHSM_SO_PIN`, `PKCS11_MODULE`. Giá trị mặc định chỉ dùng cho lab. Không commit PIN. Script tạo RSA-2048 test key trong token. Token này chưa được tích hợp với lệnh tạo signing intent thành một dịch vụ remote signing đầu-cuối.

## Khắc phục sự cố

- `Unknown option -addext`: dùng OpenSSL mới (khuyên dùng 3.x).
- OCSP báo `unknown`: kiểm tra chứng chỉ có được cấp bởi CA lab và `build/pki/db/index.txt` tồn tại.
- TSA verification thất bại: kiểm tra EKU `timeStamping` và CA thử nghiệm.
- Không tìm thấy `libsofthsm2.so`: tìm module trên hệ thống và đặt `PKCS11_MODULE=/path/to/libsofthsm2.so`.
- Token đã tồn tại: chạy `./scripts/99-clean.sh` để xóa toàn bộ dữ liệu lab rồi khởi tạo lại. Lệnh này xóa mọi dữ liệu trong build/.

## Giới hạn bảo mật

CLI nhận actor từ tham số người vận hành cung cấp; không thực hiện authentication. Nonce được sinh ra nhưng chưa được lưu trạng thái/tiêu thụ một lần. Signing intent chưa được ký mật mã. Không dùng PoC này để ký tài liệu thật hoặc làm dịch vụ production.
