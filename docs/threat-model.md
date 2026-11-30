# Mô hình mối đe dọa PKI-PQC

## Phương pháp

Sử dụng STRIDE tinh gọn trên các ranh giới tin cậy trong `architecture.md`. Khả năng xảy ra và tác động mang tính định tính; cần đánh giá lại sau mỗi lần triển khai và kiểm thử.

| ID | Mối đe dọa / STRIDE | Tài sản | Ví dụ | Biện pháp kiểm soát hiện tại / kế hoạch | Rủi ro tồn dư |
|---|---|---|---|---|---|
| T-01 | Spoofing | Danh tính RA/CA/người dùng | CSR hoặc actor giả mạo | Danh tính giả lập; CA profile giới hạn | Chưa có IdP/MFA thực |
| T-02 | Tampering | Chứng chỉ/cấu hình | Sửa trường mở rộng chứng chỉ | CA ký chứng chỉ; kiểm tra chuỗi | Cần profile linting |
| T-03 | Repudiation | Hành động cấp phát/ký | Phủ nhận thao tác | CA DB và signing intent JSON | Chưa có audit log chống sửa đổi |
| T-04 | Information disclosure | Khóa CA/TSA/người ký, PIN | Commit khóa hoặc PIN | build/ bị ignore; quyền file cục bộ | Máy bị xâm nhập vẫn có thể lộ bí mật |
| T-05 | Denial of service | CA/OCSP/TSA | Làm cạn tài nguyên | Chạy lab cục bộ | Chưa có rate limit/HA |
| T-06 | Elevation of privilege | Quyền CA và quyền ký | CSR chưa duyệt vẫn được cấp | Phê duyệt RA mô phỏng; policy deny-by-default | Chưa có quy trình phê duyệt độc lập |
| T-07 | Key extraction | Khóa ký | Đọc khóa từ token | SoftHSM2 và kiểm tra PKCS#11 | SoftHSM không phải HSM phần cứng |
| T-08 | Tampering / Replay | Bằng chứng OCSP | Phát lại trạng thái cũ | OCSP response có chữ ký | Cần chính sách nonce/freshness |
| T-09 | Spoofing | Dấu thời gian | Token TSA giả | Xác minh RFC 3161 | CA/TSA chỉ là trust anchor thử nghiệm |
| T-10 | Replay | Signing intent | Tái sử dụng yêu cầu ký cũ | Sinh nonce và expiry trong intent | Chưa có nonce store/one-time consumption; replay chưa được ngăn chặn hoàn chỉnh |
| T-11 | Elevation of privilege | Quyền ký | Cán bộ không có quyền tự ký | Role-permission mapping và kiểm tra workflow | Actor CLI chưa được xác thực bởi IdP |
| T-12 | Tampering | Nội dung tài liệu | Thay tài liệu sau khi xin ký | Signing intent lưu SHA-256 tài liệu | Chưa có dịch vụ ký kiểm tra lại hash ở thời điểm ký |
| T-13 | Abuse of delegation | Quyền được ủy quyền | Dùng delegation ngoài hồ sơ hoặc hết hạn | Kiểm tra delegate, permission, case ID, thời gian | Chưa có quy trình thu hồi delegation tập trung |
| T-14 | Downgrade | Chính sách thuật toán | Chấp nhận thuật toán yếu | Yêu cầu allow-list có version | Negative test và quản lý policy cần mở rộng |
| T-15 | Repository tampering | Bằng chứng dài hạn | Sửa/xóa bằng chứng | Lưu trữ cục bộ, hash | Chưa có WORM/object lock |

