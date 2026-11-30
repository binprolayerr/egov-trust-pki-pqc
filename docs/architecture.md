# Kiến trúc tin cậy PKI-PQC

## 1. Phạm vi và giả định

Nguyên mẫu mô hình hóa môi trường ký số văn bản hành chính công. Đây là PoC cục bộ phục vụ giáo dục, không phải cổng thông tin hoàn chỉnh, CA production hay dịch vụ tin cậy đủ điều kiện. Chỉ sử dụng danh tính giả lập, tài liệu mẫu và khóa thử nghiệm.

Week 1 thiết lập nền tảng PKI: CA thử nghiệm, mô phỏng bước phê duyệt RA, OCSP, TSA và smoke test SoftHSM2 tùy chọn. Phần authorization và signing intent trong Week 2 là PoC cục bộ; chưa có IdP/OIDC thực, workflow engine độc lập hay dịch vụ ký từ xa production.

## 2. Các tác nhân

| Tác nhân | Vai trò / giả định | Hành động |
|---|---|---|
| Công dân / người nộp hồ sơ | Nguồn đầu vào không đáng tin cậy | Nộp tài liệu giả lập |
| Cán bộ xử lý | Có thể xem/cập nhật hồ sơ theo quyền | Xử lý hồ sơ |
| Người phê duyệt | Phê duyệt hồ sơ | Chuyển hồ sơ sang trạng thái approved |
| Người ký được ủy quyền | Chỉ ký trong phạm vi quyền và trạng thái hợp lệ | Tạo signing intent |
| Vận hành viên RA | Xác minh yêu cầu đăng ký trong lab | Phê duyệt/từ chối CSR giả lập |
| Vận hành viên CA | Bảo vệ khóa CA | Cấp phát/thu hồi chứng chỉ thử nghiệm |
| Dịch vụ TSA | Xác nhận thời gian theo chính sách lab | Đóng dấu thời gian lên message imprint |
| Lập trình viên / vận hành lab | Kiểm soát môi trường thử nghiệm | Chạy script, bảo vệ dữ liệu thử nghiệm |

## 3. Các thành phần logic

```mermaid
flowchart LR
  U[Người dùng giả lập] --> P[Ứng dụng PoC]
  P --> AUTH[Authorization policy JSON]
  P --> WF[Kiểm tra trạng thái workflow]
  P --> INT[Signing intent]
  INT --> HASH[SHA-256 tài liệu]
  INT --> NONCE[Nonce và thời hạn]
  P --> PKCS[PKCS#11 interface]
  PKCS --> TOKEN[SoftHSM2 software token]
  RA[RA mô phỏng] --> CA[OpenSSL CA thử nghiệm]
  CA --> CERT[X.509 certificate]
  CA --> OCSP[OCSP]
  CA --> TSA[TSA RFC 3161]
  CERT --> VERIFY[Verifier]
  OCSP --> VERIFY
  TSA --> VERIFY
```

Sơ đồ thể hiện các thành phần và ranh giới mục tiêu. Trong PoC hiện tại, script Python đọc file policy JSON, kiểm tra quyền theo vai trò/ủy quyền, kiểm tra trạng thái hồ sơ và tạo signing intent chứa hash tài liệu, nonce và thời hạn. Script SoftHSM tạo token và khóa RSA thử nghiệm riêng; chưa nối luồng ký từ xa đầu-cuối với signing intent.

## 4. Phân quyền và ủy quyền

Chính sách được lưu tại `config/authorization-policy.json`. Danh tính thử nghiệm được ánh xạ sang role; role chứa permission. Quyết định cấp quyền kiểm tra:
- Danh tính tồn tại và đang active.
- Permission được cấp trực tiếp qua role hoặc thông qua delegation còn hiệu lực.
- Delegation phải khớp người được ủy quyền, permission, case ID và khoảng thời gian.
- Với `document:sign`, workflow phải ở trạng thái `approved`, loại tài liệu phải nằm trong allow-list và phải có hash tài liệu.

Danh tính truyền qua CLI chỉ là đầu vào giả lập, không phải xác thực danh tính. Trong hệ thống thực tế, actor phải lấy từ token/identity provider đã được xác minh; không được tin username do client tự khai báo.

## 5. Signing intent

Signing intent là yêu cầu có cấu trúc mô tả ý định ký một phiên bản tài liệu cụ thể. PoC ghi nhận actor, case ID, loại tài liệu, SHA-256, trạng thái workflow, kết quả authorization, nonce, thời điểm phát hành/hết hạn và phiên bản policy.

Nonce và expiry mới chỉ được sinh và ghi vào JSON; PoC chưa có kho trạng thái dùng một lần để đánh dấu nonce đã tiêu thụ, chưa có xác minh chữ ký intent và chưa chống replay hoàn chỉnh. Không được xem JSON này là bằng chứng ký số có giá trị pháp lý.

## 6. Ranh giới tin cậy

| ID | Ranh giới | Mối đe dọa | Kiểm soát |
|---|---|---|---|
| TB-1 | Client → ứng dụng | Giả mạo actor, đầu vào độc hại | IdP/MFA và validation là yêu cầu tương lai; CLI hiện tại chỉ dùng dữ liệu giả lập |
| TB-2 | Ứng dụng → policy | Sai role, lạm dụng quyền | Deny-by-default, kiểm tra permission và delegation |
| TB-3 | Workflow → signing intent | Ký khi hồ sơ chưa duyệt | Chỉ chấp nhận trạng thái approved |
| TB-4 | Signing intent → token PKCS#11 | Ký sai tài liệu, trích xuất khóa | Hash tài liệu, nonce/expiry; SoftHSM là software token |
| TB-5 | RA → CA | Cấp phát trái phép | Phê duyệt cục bộ giả lập, CA profile giới hạn |
| TB-6 | CA/OCSP/TSA → verifier | Giả mạo trạng thái/thời gian | Xác minh chữ ký và chuỗi chứng chỉ |
| TB-7 | Lab → repository | Lộ bí mật | build/ bị ignore, không commit PIN/khóa |

## 7. Các bất biến bảo mật

- Authentication thành công không đồng nghĩa authorization thành công.
- Sở hữu khóa không đồng nghĩa có thẩm quyền ký.
- Không ký tài liệu nếu workflow chưa approved.
- Quyết định ký phải gắn với đúng hash tài liệu, case và policy version.
- Delegation phải giới hạn permission, đối tượng, phạm vi hồ sơ và thời gian.
- Không âm thầm hạ cấp thuật toán.
- Không sử dụng danh tính, dữ liệu hay khóa production trong lab.
