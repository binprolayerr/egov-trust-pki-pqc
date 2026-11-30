# Ánh xạ tiêu chuẩn PKI-PQC

Bảng ánh xạ xác định các tiêu chuẩn liên quan và ranh giới triển khai trong PoC. Việc liệt kê một tiêu chuẩn không đồng nghĩa dự án đã triển khai hoặc đạt chứng nhận theo tiêu chuẩn đó.

| Tài liệu tham chiếu | Mức độ liên quan | Phạm vi trong repository |
|---|---|---|
| X.509 / RFC 5280 | Hồ sơ chứng chỉ và đường dẫn chứng thực | CA thử nghiệm và xác thực chuỗi |
| RFC 6960 | OCSP | Phản hồi trạng thái chứng chỉ được ký trong lab |
| RFC 3161 | Time-Stamp Protocol | TSA cấp token và máy khách xác minh |
| RFC 5652 (CMS) | Cryptographic Message Syntax | Chữ ký CMS tách rời làm đầu vào dấu thời gian |
| RFC 8017 | RSA | Khóa RSA thử nghiệm |
| RFC 8410 | Ed25519/Ed448 trong X.509 | Tham chiếu thuật toán cổ điển; chưa bắt buộc trong script |
| FIPS 204 | ML-DSA | Định hướng PQC; triển khai/đánh giá ở giai đoạn sau |
| FIPS 205 | SLH-DSA | Định hướng chữ ký dài hạn |
| RFC 9881 / RFC 9882 | ML-DSA trong X.509/CMS | Theo dõi khả năng tương thích; không giả định OpenSSL cài sẵn hỗ trợ |
| PKCS#11 | API truy cập token và thao tác mật mã | Smoke test SoftHSM2 và tạo khóa RSA trong token |
| OAuth 2.0 / OpenID Connect | Liên kết danh tính và cấp token | Chưa triển khai; actor trong CLI hiện là danh tính giả lập |
| RBAC | Phân quyền theo vai trò | Policy JSON ánh xạ identity → role → permission |
| Authorization delegation | Ủy quyền giới hạn quyền | PoC kiểm tra delegator/delegate, permission, case ID và thời hạn |
| Signing intent | Ràng buộc ý định ký với tài liệu | JSON ghi hash, actor, case, nonce, expiry và policy version; chưa có chuẩn giao thức riêng được khẳng định |
| OpenSSL documentation | Tham chiếu triển khai | Ghi nhận phiên bản OpenSSL thực tế khi chạy lab |

