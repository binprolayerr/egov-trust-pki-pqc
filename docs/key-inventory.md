# Danh mục khóa và thông tin bí mật

Các cấp độ bảo vệ là mức xử lý do dự án tự định nghĩa, không phải chứng nhận chính thức.

- **H0 — Công khai:** chứng chỉ, khóa công khai, chính sách đã công bố và bằng chứng đã làm sạch.
- **H1 — Nội bộ:** cấu hình không bí mật và metadata vận hành.
- **H2 — Mật:** khóa bí mật người ký/TSA/OCSP và PIN token.
- **H3 — Khóa gốc/hạt giống tối mật:** khóa CA root, seed/bản sao lưu PQC và KEK/DEK.

| Bí mật / đầu vào | Chủ sở hữu | Mục đích | Cấp độ | Lưu trữ lab | Vòng đời / ghi chú |
|---|---|---|---|---|---|
| Khóa bí mật CA thử nghiệm | Vận hành viên CA | Ký chứng chỉ thử nghiệm | H3 (chỉ thử nghiệm) | `build/pki/private/ca.key.pem` | Quyền 600; không commit |
| Khóa bí mật người ký thử nghiệm | Người ký | Ký CMS thử nghiệm | H2 | `build/pki/private/signer.key.pem` | Không commit; thay thế khi lộ |
| Khóa bí mật TSA thử nghiệm | TSA | Ký token RFC 3161 | H2 | `build/pki/private/tsa.key.pem` | Chỉ dùng cho timestamp |
| Khóa bí mật OCSP | OCSP responder | Ký phản hồi OCSP | H2 | `build/pki/private/ocsp.key.pem` | Chứng chỉ EKU OCSPSigning |
| PIN/SO PIN SoftHSM | Vận hành viên lab | Mở khóa/quản trị token | H2 | Biến môi trường cục bộ | Không commit; PIN mặc định chỉ là giá trị demo |
| Khóa RSA trong SoftHSM | Người ký thử nghiệm | Thử nghiệm PKCS#11 key generation | H2 | Token trong `build/softhsm/tokens/` | Software token; không phải HSM vật lý |
| Signing intent | Ứng dụng PoC | Ràng buộc actor, case và hash tài liệu | H1 (có thể chứa metadata nhạy cảm) | `build/signing-intent.json` | Không chứa private key; cần kiểm soát truy cập khi mở rộng |
| Khóa/hạt giống PQC tương lai | Dịch vụ ký | ML-DSA/SLH-DSA | H2/H3 tùy chính sách | Chưa tạo | Ghi nhận provider, khả năng export, backup và rotation |
| KEK/DEK tương lai | Dịch vụ lưu trữ | Mã hóa bằng chứng | H2/H3 | Chưa tạo | Định nghĩa envelope encryption và khôi phục sau |
| Chứng chỉ/khóa công khai | CA/dịch vụ | Xác minh | H0 | `build/pki/certs/` | Công bố cùng thông tin nguồn gốc |
| CA database/serial/CRL | Vận hành viên CA | Trạng thái cấp phát/thu hồi | H1 trọng yếu toàn vẹn | `build/pki/db/` | Sao lưu nhất quán, bảo vệ toàn vẹn |
