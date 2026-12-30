# Ánh xạ tiêu chuẩn PKI-PQC

Liệt kê tiêu chuẩn không đồng nghĩa repository đã triển khai đầy đủ hoặc được chứng nhận.

| Tài liệu | Chức năng | Phạm vi hiện tại |
|---|---|---|
| X.509 / RFC 5280 | Chứng chỉ, trust path | CA thử nghiệm cổ điển |
| RFC 6960 | OCSP | Lab OCSP |
| RFC 3161 | Timestamp | Lab TSA |
| RFC 5652 | CMS | CMS thử nghiệm |
| RFC 8017 | RSA | Khóa CA/TSA thử nghiệm |
| FIPS 203 | ML-KEM | Week 3: ML-KEM-768 encaps/decaps, tamper test |
| FIPS 204 | ML-DSA | Week 3: ML-DSA-65 sign/verify, context, negative tests |
| FIPS 205 | SLH-DSA | Week 3: SLH-DSA-SHA2-128s sign/verify, negative tests |
| FIPS 206 (đang phát triển) | FN-DSA | Chưa triển khai; không giả định chuẩn cuối/native support |
| HQC-KEM | KEM dựa trên mã | Chưa triển khai |
| RFC 9881 / RFC 9882 | ML-DSA trong X.509/CMS | Theo dõi; chưa phát hành PQ certificate/CMS |
| PKCS#11 | API token | SoftHSM smoke test; chưa tích hợp PQC |
| OAuth 2.0 / OIDC | Identity | Chưa triển khai |
| RBAC / delegation | Authorization | Policy JSON PoC |
| OpenSSL | Primitive implementation | PQC CLI lab yêu cầu build có hỗ trợ thuật toán |

## Phân biệt quan trọng
- ML-KEM thiết lập shared secret, không phải chữ ký và không tự xác thực peer.
- ML-DSA và SLH-DSA là chữ ký, không thay KEM để thiết lập session secret.
- Hybrid key establishment không tự động cung cấp PQ endpoint authentication.
- Raw FIPS object size khác PEM/DER/X.509 size.
- CLI pass không chứng minh FIPS validation, side-channel resistance, X.509/CMS interoperability hay production security.

## Chuẩn và tài liệu chính
- FIPS 203: https://doi.org/10.6028/NIST.FIPS.203
- FIPS 204: https://doi.org/10.6028/NIST.FIPS.204
- FIPS 205: https://doi.org/10.6028/NIST.FIPS.205
- NIST PQC: https://csrc.nist.gov/projects/post-quantum-cryptography
- OpenSSL pkeyutl: https://docs.openssl.org/3.5/man1/openssl-pkeyutl/
