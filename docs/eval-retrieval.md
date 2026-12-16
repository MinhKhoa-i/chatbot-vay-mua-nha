# Kết quả đo phần truy hồi

- Lần chạy: 16/12/2026 19:13. Nhãn: `docs/retrieval-gold.json`, gán trước khi chạy.
- Một câu tìm đúng khi ít nhất một đoạn trong k đoạn đầu thuộc tài liệu đã gán nhãn.
- Giới hạn: câu hỏi đánh giá và FAQ do cùng nhóm soạn nên cách diễn đạt gần nhau; kết quả với câu hỏi của người dùng thật có thể thấp hơn.

| Chỉ số | Số câu | Giá trị |
|---|---:|---:|
| Recall@1 | 26/30 | 86,7% |
| Recall@3 | 30/30 | 100,0% |
| Recall@5 | 30/30 | 100,0% |
| MRR | 30 câu | 0,928 |

| Câu | Tài liệu đúng | Thứ hạng tìm thấy | Nguồn của đoạn đầu tiên |
|---|---|---:|---|
| EVAL-01 | FAQ-02, FAQ-01 | 3 | Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam |
| EVAL-02 | FAQ-03 | 1 | Khoản 1, khoản 4 Điều 102 Luật 32/2024/QH15; Vietcombank; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 |
| EVAL-03 | FAQ-04 | 1 | Vietcombank - Câu hỏi thường gặp sản phẩm Vay mua nhà ở, đất ở |
| EVAL-04 | FAQ-51 | 1 | Vietcombank – Vay mua nhà ở, đất ở, mục thông tin sản phẩm và câu hỏi thường gặp; Điều 12 Thông tư 39/2016/TT-NHNN (86/VBHN-NHNN) |
| EVAL-05 | FAQ-26 | 1 | Khoản 7 Điều 102 Luật 32/2024/QH15; BIDV – Vay nhu cầu nhà ở; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 |
| EVAL-06 | FAQ-53, FAQ-21 | 1 | Techcombank – trang sản phẩm vay mua bất động sản có Giấy chứng nhận và vay mua nhà dự án (tỷ lệ tài trợ trên giá trị tài sản bảo đảm); ví dụ tính LTV do nhóm xây dựng |
| EVAL-07 | FAQ-07 | 1 | Điều 9 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN); BIDV, Vietcombank và Techcombank |
| EVAL-08 | FAQ-09 | 1 | Techcombank – Hướng dẫn thủ tục vay mua nhà; khoản 1 Điều 102 Luật 32/2024/QH15; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 |
| EVAL-09 | FAQ-09, FAQ-86 | 1 | Techcombank – Vay mua bất động sản có Giấy chứng nhận, phần câu hỏi thường gặp |
| EVAL-10 | FAQ-10 | 1 | Vietcombank & BIDV - Hồ sơ vay mua nhà |
| EVAL-11 | doc:quy-trinh-vay | 1 | Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam |
| EVAL-12 | FAQ-22 | 1 | BIDV – Vay nhu cầu nhà ở, mục thời gian xử lý |
| EVAL-13 | FAQ-11 | 1 | Khoản 5 Điều 13 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN); Techcombank – lãi suất thả nổi |
| EVAL-14 | FAQ-12 | 1 | Techcombank – Vay mua bất động sản có Giấy chứng nhận; Vietcombank – Nhà Mới Thành Đạt |
| EVAL-15 | FAQ-32 | 1 | Khoản 5 Điều 13 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) |
| EVAL-17 | FAQ-13 | 1 | Techcombank – Cách tính gốc/lãi vay; Điều 18 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) |
| EVAL-19 | FAQ-55 | 1 | Khoản 1 Điều 14 và khoản 2 Điều 18 Thông tư 39/2016/TT-NHNN (86/VBHN-NHNN) |
| EVAL-20 | FAQ-16 | 2 | Chi phí mua nhà và vay vốn ngân hàng tại Việt Nam |
| EVAL-21 | FAQ-17, FAQ-41 | 1 | Techcombank – Trang sản phẩm vay mua bất động sản có Giấy chứng nhận |
| EVAL-22 | FAQ-37, FAQ-56 | 1 | Khoản 1 Điều 14 và khoản 2 Điều 18 Thông tư 39/2016/TT-NHNN (86/VBHN-NHNN); số liệu giả định để minh họa |
| EVAL-23 | FAQ-38, FAQ-57, FAQ-58 | 2 | Techcombank – Vay mua bất động sản có Giấy chứng nhận, phần câu hỏi thường gặp |
| EVAL-24 | FAQ-23, doc:quy-trinh-vay | 1 | Techcombank - Câu hỏi thường gặp Vay mua bất động sản có Giấy chứng nhận |
| EVAL-25 | FAQ-18, FAQ-45 | 1 | Khoản 5 Điều 15 Luật Các tổ chức tín dụng 32/2024/QH15; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 |
| EVAL-26 | FAQ-19 | 1 | Khoản 5 Điều 15 Luật 32/2024/QH15; Techcombank – Bảo hiểm tài sản bảo đảm; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 |
| EVAL-27 | FAQ-46 | 1 | Techcombank – Hỏi đáp bảo hiểm tài sản bảo đảm |
| EVAL-28 | FAQ-47 | 1 | Techcombank – Hỏi đáp bảo hiểm tài sản bảo đảm |
| EVAL-29 | FAQ-59 | 1 | Mục 1 Phụ lục VII Nghị định 105/2025/NĐ-CP (Công báo số 719 + 720, trang 2); Điều 48 Luật Phòng cháy, chữa cháy và cứu nạn, cứu hộ (58/VBHN-VPQH); Nghị định 347/2026/NĐ-CP (điều khoản sửa đổi liên quan đến phạm vi bảo hiểm); khoản 5 Điều 15 Luật Các tổ chức tín dụng (100/VBHN-VPQH) |
| EVAL-30 | FAQ-18, FAQ-45, FAQ-50, FAQ-72 | 1 | NHNN Chi nhánh Khu vực 9 – trả lời ngày 21/05/2026, dẫn khoản 5 Điều 15 Luật Các tổ chức tín dụng 32/2024/QH15 |
| EVAL-32 | FAQ-31 | 1 | Khoản 1, khoản 2 Điều 13 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) |
| EVAL-33 | FAQ-16 | 2 | Chi phí mua nhà và vay vốn ngân hàng tại Việt Nam |
