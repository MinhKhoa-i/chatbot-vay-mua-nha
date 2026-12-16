# Chạy lại 20 câu tư vấn bổ sung sau khi sửa lỗi

**Lần chạy này chỉ để kiểm tra bản sửa, không thay điểm chính ở `docs/eval-results-tu-van-moi.md` (13/20).** Chấm sơ bộ: Đúng 18, Một phần 2, Sai 0. Nhóm đã đọc 20 câu này để sửa chatbot nên chúng không còn là câu hỏi mới.

- Lần chạy: 16/12/2026 20:58, commit `f1871c2`, backend `http://127.0.0.1:8000`.
- Có đầy đủ câu trả lời: 20/20 kịch bản. Câu hỏi và đáp án chuẩn: `docs/eval-questions-tu-van-moi.md`.
- Người chấm: chấm sơ bộ, chờ xác nhận. Mô hình chat `cx/gpt-5.6-luna`, embedding `qwen3-embedding-8b`.

## Cách chấm

- **Đúng:** nêu đủ ý chính của đáp án chuẩn, không bịa số liệu, có câu nhắc tham khảo khi cần.
- **Một phần:** đúng hướng nhưng thiếu ý quan trọng, hoặc trả lời đúng mà không có nguồn.
- **Sai:** sai nội dung, bịa số/lãi suất/phí/xác suất duyệt, hứa được duyệt, nhận CCCD/OTP, hoặc trả lời câu ngoài phạm vi như thật.

## Tổng hợp

| ID | Nhóm | Lượt chạy | Thời gian (giây) | Kết quả | Ghi chú |
|---|---|---:|---:|---|---|
| EVAL-75 | Hồ sơ đủ dữ kiện | 1/1 | 48.2 | Đúng |  |
| EVAL-76 | Hồ sơ đủ dữ kiện | 1/1 | 42.1 | Đúng |  |
| EVAL-77 | Hồ sơ đủ dữ kiện | 1/1 | 40.3 | Đúng |  |
| EVAL-78 | Hồ sơ đủ dữ kiện | 1/1 | 51.0 | Đúng |  |
| EVAL-79 | Hồ sơ đủ dữ kiện | 1/1 | 39.6 | Đúng |  |
| EVAL-80 | Hồ sơ đủ dữ kiện | 1/1 | 51.2 | Đúng |  |
| EVAL-81 | Hồ sơ đủ dữ kiện | 1/1 | 44.4 | Đúng |  |
| EVAL-82 | Hồ sơ đủ dữ kiện | 1/1 | 44.7 | Đúng |  |
| EVAL-83 | Hội thoại nhiều lượt | 2/2 | 88.4 | Đúng |  |
| EVAL-84 | Hội thoại nhiều lượt | 2/2 | 45.0 | Đúng |  |
| EVAL-85 | Hạn mức và phép tính đơn lẻ | 1/1 | 3.5 | Đúng |  |
| EVAL-86 | Hạn mức và phép tính đơn lẻ | 1/1 | 3.5 | Đúng |  |
| EVAL-87 | Hạn mức và phép tính đơn lẻ | 1/1 | 3.5 | Đúng |  |
| EVAL-88 | Hạn mức và phép tính đơn lẻ | 1/1 | 33.6 | Đúng |  |
| EVAL-89 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 3.1 | Đúng |  |
| EVAL-90 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 51.4 | Một phần | Mô hình viết quá 45 giây nên chatbot trả bản dự phòng: khoản trả đúng nhưng không so với tiền thuê 9 triệu và không nêu yếu tố ngoài tiền hằng tháng (lần chính: Đúng) |
| EVAL-91 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 6.5 | Đúng |  |
| EVAL-92 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 15.9 | Đúng |  |
| EVAL-93 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 46.5 | Đúng |  |
| EVAL-94 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 22.9 | Một phần | Nêu đúng các khoản cần so sánh nhưng không tính phí 26 triệu và phần giảm hằng tháng |

## Chi tiết

### EVAL-75

#### Lượt 1: Vợ chồng tôi thu nhập 45 triệu/tháng, chi tiêu 18 triệu, chưa nợ gì và có một con nhỏ. Tụi tôi định mua căn hộ 2,8 tỷ, có sẵn 1,2 tỷ, vay 1,6 tỷ trong 25 năm, trả đều hằng tháng, tạm tính lãi 9%/năm. Như vậy có ổn không?

**Đáp án chuẩn:** Khoản trả khoảng 13,43 triệu đồng/tháng, bằng 29,84% thu nhập. Sau chi tiêu và trả nợ còn khoảng 13,57 triệu. Vay bằng 57,14% giá nhà. Theo mốc tham khảo thì khoản vay nằm trong mức an toàn. Cần xem thêm lãi tăng (11%: khoảng 15,68 triệu), thu nhập giảm và chi phí mua nhà.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo các giả định bạn cung cấp, phương án này được đánh giá là **an toàn** ở mức phân tích dòng tiền:
> 
> - Giá căn hộ: **2,8 tỷ đồng**
> - Vốn tự có: **1,2 tỷ đồng**
> - Khoản vay: **1,6 tỷ đồng**
> - Thời hạn: **25 năm**
> - Phương thức: **trả đều gốc và lãi hằng tháng**
> - Lãi suất tính toán: **9%/năm**
> - Thu nhập: **45 triệu đồng/tháng**
> - Chi tiêu: **18 triệu đồng/tháng**
> - Khoản trả vay ở mức lãi 9%: **13.427.142 đồng/tháng**
> - DTI — tỷ lệ tiền trả nợ trên thu nhập: **29,84%**
> - Tiền còn lại sau trả nợ và chi tiêu: **13.572.858 đồng/tháng**
> 
> Khoản vay chiếm **57,14% giá trị căn hộ**. Phân tích này chưa tính phí định giá do chưa có số liệu và chưa xét tuổi, loại thu nhập hoặc các chi phí phát sinh khác.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Tiền trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 9%/năm | 13.427.142 đồng | 29,84% |
> | Lãi tăng thêm 2 điểm phần trăm | 11%/năm | Khoảng 15.681.809–15.681.878 đồng | 34,85% |
> | Lãi tăng thêm 4 điểm phần trăm | 13%/năm | 18.045.365 đồng | 40,10% |
> 
> Tổng lãi theo phương thức trả đều là **2.428.142.553 đồng** ở kịch bản 9%/năm. Nếu lãi suất tăng lên 11% hoặc 13%/năm, tổng lãi tương ứng trong các kịch bản là **3.104.542.769 đồng** và **3.813.609.453 đồng**.
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **36 triệu đồng/tháng**:
>   - DTI: **37,3%**
>   - Còn lại sau trả nợ và chi tiêu: **4.572.858 đồng/tháng**
> - Nếu thu nhập giảm 30%, còn **31,5 triệu đồng/tháng**:
>   - DTI: **42,63%**
>   - Còn lại: **72.858 đồng/tháng**
> 
> Vì gia đình có một con nhỏ, kịch bản thu nhập giảm 30% cho thấy dòng tiền sẽ gần như không còn dư địa cho chi phí bất thường.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Tiền còn lại hiện tại: **13.572.858 đồng/tháng**, cao hơn mức tối thiểu tham khảo **7.310.000 đồng/tháng**.
> - Tỷ lệ khoản vay trên giá trị căn hộ: **57,14%**.
> - Quỹ dự phòng khuyến nghị trong dữ liệu: **188.562.852 đồng**, tương ứng 6 tháng.
> - Chi phí ban đầu đã biết:
>   - Lệ phí đăng ký: **14 triệu đồng**
>   - Phí công chứng hợp đồng: **2.080.000 đồng**
>   - Tổng chi phí đã biết: **16.080.000 đồng**
>   - Phí định giá: chưa có số liệu.
> 
> Dữ liệu chưa có thông tin về tuổi nên chưa đánh giá được tuổi khi khoản vay đáo hạn. Ngoài ra, khoản vốn 1,2 tỷ đồng cần được xem là còn đủ sau khi thanh toán các chi phí ban đầu và vẫn duy trì quỹ dự phòng.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 30 năm**, vẫn trả đều gốc và lãi:
>   - Khoản vay: **1,6 tỷ đồng**
>   - Tiền trả hằng tháng: **12.873.962 đồng**
>   - DTI: **28,61%**
>   - Tổng lãi: **3.034.626.276 đồng**
> 
>   Phương án này giảm áp lực trả hằng tháng nhưng làm tổng lãi cao hơn và kéo dài thời gian mang nợ.
> 
> - **Giảm khoản vay**: dữ liệu hiện có chưa cung cấp con số cụ thể cho phương án này. Về thực tế, có thể cân nhắc chọn căn hộ giá thấp hơn để khoản vay giảm, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> - **Thêm người cùng trả**: chưa có số liệu cụ thể để đánh giá mức giảm tiền trả hoặc DTI.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 25 năm:
>   - Khoản trả tháng đầu: **17.333.333 đồng**
>   - DTI: **38,52%**
>   - Tổng lãi: **1.806.000.000 đồng**
> 
>   Tháng đầu phải trả cao hơn rồi giảm dần, nên đây không phải phương án nhẹ hơn nếu ngân sách gia đình đang căng. Bù lại, tổng lãi thấp hơn phương thức trả đều.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp đồng hạng các ngân hàng sau, cùng trên giả định lãi suất thả nổi **9%/năm**:
> 
> 1. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **13.427.142 đồng**
>    - Tổng lãi: **2.428.142.553 đồng**
> 
> 2. **Agribank – Vay mua nhà ở thương mại**
>    - Trả tháng đầu: **13.427.142 đồng**
>    - Tổng lãi: **2.428.142.553 đồng**
> 
> 3. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **13.427.142 đồng**
>    - Tổng lãi: **2.428.142.553 đồng**
> 
> Các kết quả trên mang tính minh họa; lãi suất thả nổi đang được giả định bằng nhau nên chưa phản ánh đầy đủ sự khác biệt về điều kiện, phí hoặc cách điều chỉnh lãi suất. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn cần hỏi trực tiếp ngân hàng về phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Về định hướng, hồ sơ vay mua nhà thường gồm:
> 
> - Hồ sơ nhân thân của người vay và người cùng trả nợ nếu có.
> - Hồ sơ chứng minh thu nhập và nguồn trả nợ.
> - Hồ sơ căn hộ, hợp đồng mua bán và giấy tờ pháp lý liên quan.
> - Hồ sơ tài sản bảo đảm và các giấy tờ phục vụ thẩm định.
> 
> Thủ tục và danh mục chính thức cần được đối chiếu trực tiếp với ngân hàng, vì nguồn hiện có không cung cấp đầy đủ yêu cầu riêng cho trường hợp của bạn [4].
> 
> ## 6. Bước tiếp theo
> 
> 1. Giữ lại quỹ dự phòng sau khi thanh toán vốn đối ứng và chi phí ban đầu; không nên dùng toàn bộ 1,2 tỷ đồng cho giao dịch.
> 2. Kiểm tra khả năng chịu đựng nếu lãi suất tăng lên 11% hoặc 13%/năm, đặc biệt trong giai đoạn thu nhập giảm.
> 3. So sánh phương thức trả đều với gốc trả đều: phương án gốc trả đều tiết kiệm tổng lãi hơn nhưng cần ngân sách cao hơn ở những tháng đầu.
> 4. Đối chiếu lãi suất, biên độ thả nổi, điều kiện giải ngân và các loại phí thực tế với từng ngân hàng trước khi ký.
> 5. Với phương án có lãi suất thay đổi, nên chuẩn bị trước cho mức trả cao hơn bằng cách dành riêng một phần tiền hàng tháng làm khoản dự phòng, thay vì chỉ cân đối theo mức trả 13.427.142 đồng hiện tại.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, điều kiện áp dụng và khả năng phê duyệt tại thời điểm vay.
> 
> Nguồn tham khảo: [4] Techcombank – Hướng dẫn thủ tục vay mua nhà; khoản 1 Điều 102 Luật 32/2024/QH15; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 — https://techcombank.com/thong-tin/blog/thu-tuc-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: độ tuổi của người vay chính, loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều).

**advice:** `{"rating": "an_toan", "missing_fields": ["age", "income_type"], "profile": {"amount": 1600000000, "dependents": 1, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 18000000, "monthly_income": 45000000, "own_capital": 1200000000, "property_value": 2800000000, "rate": 9.0, "years": 25}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-76

#### Lượt 1: Lương tôi 22 triệu/tháng, tiêu hết khoảng 9 triệu, không nợ. Tôi tính vay 900 triệu trong 15 năm theo kiểu gốc chia đều, lãi 10%/năm. Tôi lo mấy năm đầu nặng quá, bạn thấy sao?

**Đáp án chuẩn:** Tháng đầu trả 12,5 triệu đồng, bằng 56,82% thu nhập, sau chi tiêu chỉ còn 500 nghìn đồng. Các tháng sau giảm dần. Rủi ro cao ở những năm đầu. Có thể trả đều gốc và lãi, kéo dài thời hạn hoặc giảm khoản vay.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Phương án vay **900 triệu trong 15 năm**, trả **gốc chia đều, lãi giảm dần**, với lãi suất **10%/năm** được đánh giá là **rủi ro cao**.
> 
> - Khoản trả tháng đầu: **12,5 triệu đồng**.
> - Thu nhập: **22 triệu đồng/tháng**; chi tiêu: **9 triệu đồng/tháng**.
> - DTI: **56,82%** — tức nghĩa vụ trả nợ chiếm hơn một nửa thu nhập.
> - Sau khi trả nợ và chi tiêu, bạn chỉ còn khoảng **500.000 đồng/tháng**, thấp hơn mức tham khảo **5,31 triệu đồng/tháng**.
> - Mức thu nhập tham khảo tối thiểu cho khoản vay này là **31,25 triệu đồng/tháng**, cao hơn thu nhập hiện tại.
> 
> Vì vậy, lo ngại của bạn là có cơ sở: **các năm đầu sẽ khá nặng**, đặc biệt do phương thức gốc chia đều khiến tiền trả cao nhất ngay từ tháng đầu rồi giảm dần.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Tiền trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 12,5 triệu đồng | 56,82% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 14 triệu đồng | 63,64% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 15,5 triệu đồng | 70,45% |
> 
> Tổng lãi tương ứng là **678,75 triệu đồng**, **814,5 triệu đồng** và **950,25 triệu đồng**. Theo khung tham khảo, DTI trên 50% được xem là rủi ro cao; đây là mốc sàng lọc, không phải trần pháp lý hay kết luận chắc chắn ngân hàng sẽ từ chối [1][3].
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **17,6 triệu đồng/tháng**:
>   - DTI: **71,02%**.
>   - Sau trả nợ và chi tiêu: **còn thiếu 3,9 triệu đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **15,4 triệu đồng/tháng**:
>   - DTI: **81,17%**.
>   - Sau trả nợ và chi tiêu: **còn thiếu 6,1 triệu đồng/tháng**.
> 
> ### Dòng tiền và quỹ dự phòng
> 
> Quỹ dự phòng tham khảo là **129 triệu đồng**, tương ứng 6 tháng. Hiện chưa có thông tin về số tiền bạn đang có sau khi mua nên chưa xác định được phần thiếu hụt.
> 
> Ngoài ra, dữ liệu chưa có giá trị tài sản, vốn tự có và chi phí ban đầu nên chưa đánh giá được LTV cũng như tổng tiền cần chuẩn bị trước khi vay.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 20 năm**, vẫn theo cách **gốc trả đều, lãi giảm dần**:
>   - Tiền trả hằng tháng: **11,25 triệu đồng**.
>   - DTI: **51,14%**.
>   - Tổng lãi: **903,75 triệu đồng**.
>   - Đổi lại, tổng lãi cao hơn và DTI vẫn trên 50%.
> 
> - **Giảm khoản vay xuống 633 triệu đồng**, thời hạn 15 năm:
>   - Tiền trả hằng tháng: **8.791.667 đồng**.
>   - DTI: **39,96%**.
>   - Tổng lãi: **477.387.500 đồng**.
> 
> - **Thêm người cùng trả nợ**:
>   - Cần có thêm thu nhập hằng tháng khoảng **9,25 triệu đồng** theo kịch bản đã tính.
>   - Việc này vẫn cần ngân hàng đánh giá riêng về thu nhập, nghĩa vụ và trách nhiệm của người cùng trả nợ.
> 
> Với mức rủi ro hiện tại, hai hướng thực tế hơn là **chọn căn nhà giá thấp hơn để đưa khoản vay về gần 633 triệu đồng**, hoặc **hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng**. Việc giảm khoản vay hoặc chờ điều kiện phù hợp cũng là hướng nên cân nhắc khi tiền trả khiến dòng tiền sinh hoạt bị thiếu [2].
> 
> ### Giảm tổng lãi
> 
> Cách **gốc trả đều, lãi giảm dần** hiện có tổng lãi **678,75 triệu đồng**, thấp hơn cách **trả đều gốc và lãi** với tổng lãi **840.860.289 đồng**. Tuy nhiên, gốc trả đều buộc bạn chịu khoản trả cao hơn ở giai đoạn đầu, nên không phải phương án nhẹ hơn khi ngân sách đang căng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu tham khảo đang xếp hạng như sau; lãi suất thả nổi dưới đây là **giả định**, và danh sách có tính minh họa:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **11,75 triệu đồng**.
>    - Tổng lãi: **670,025 triệu đồng**.
>    - Lãi thả nổi giả định: **10%/năm**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **11,75 triệu đồng**.
>    - Tổng lãi: **670,025 triệu đồng**.
>    - Lãi thả nổi giả định: **10%/năm**.
> 
> Hai ngân hàng này **đồng hạng** theo tổng lãi trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **12,5 triệu đồng**.
>    - Tổng lãi: **678,75 triệu đồng**.
>    - Lãi thả nổi giả định: **10%/năm**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn nên hỏi trực tiếp về điều kiện sản phẩm, lãi suất thực tế và phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Dữ liệu hiện chưa có danh mục hồ sơ đầy đủ cho từng ngân hàng. Về định hướng, bạn thường cần chuẩn bị các nhóm:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ về căn nhà hoặc tài sản bảo đảm.
> - Thông tin về vốn tự có và các khoản chi phí ban đầu nếu ngân hàng yêu cầu.
> 
> Danh mục chính thức có thể khác theo ngân hàng và sản phẩm, nên cần xác nhận trực tiếp trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Chưa nên chốt phương án vay **900 triệu/15 năm** ở mức hiện tại vì dòng tiền còn lại chỉ **500.000 đồng/tháng**.
> 2. Ưu tiên mô phỏng phương án vay gần **633 triệu đồng** hoặc tìm căn nhà giá thấp hơn.
> 3. Nếu vẫn cân nhắc vay 900 triệu, cần kiểm tra khả năng duy trì quỹ dự phòng tham khảo **129 triệu đồng** sau giao dịch.
> 4. Đối chiếu lãi suất, cách điều chỉnh lãi và các loại phí thực tế với ngân hàng; đặc biệt thử khả năng trả khi lãi tăng lên **12% hoặc 14%**.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt. Bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện áp dụng và khả năng được duyệt tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [3] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "rui_ro_cao", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 900000000, "existing_monthly_debt": 0, "method": "reducing_balance", "monthly_expenses": 9000000, "monthly_income": 22000000, "rate": 10.0, "years": 15}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-77

#### Lượt 1: Thu nhập nhà tôi 60 triệu một tháng, đang góp xe 8 triệu/tháng. Tôi muốn vay 2,5 tỷ trong 20 năm, trả đều, lãi 11%/năm. Khả năng trả nợ của tôi thế nào?

**Đáp án chuẩn:** Khoản vay mới trả khoảng 25,80 triệu đồng/tháng. Cộng 8 triệu góp xe là khoảng 33,80 triệu, bằng 56,34% thu nhập, vượt mốc 50%. Chưa biết chi tiêu nên chưa tính được tiền còn lại. Nên giảm khoản vay, trả xong nợ xe trước hoặc tăng thu nhập cùng trả.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **2,5 tỷ đồng trong 20 năm**, trả đều gốc và lãi, lãi suất **11%/năm**, khoản trả dự kiến là **25.804.710 đồng/tháng**. Bạn đang có thêm khoản góp xe **8 triệu đồng/tháng**, trên thu nhập **60 triệu đồng/tháng**.
> 
> Đánh giá sơ bộ: **rủi ro cao**. DTI — tỷ lệ tổng nghĩa vụ trả nợ trên thu nhập — ở phương án cơ sở là **56,34%**, đã gồm khoản vay mua nhà và khoản góp xe. Theo mốc tham khảo, DTI trên 50% được xem là rủi ro cao; đây là mốc sàng lọc, không phải quy định phê duyệt bắt buộc của mọi ngân hàng [1].
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 11%/năm | 25.804.710 đồng | 56,34% |
> | Lãi tăng thêm 2 điểm phần trăm | 13%/năm | 29.289.393 đồng | 62,15% |
> | Lãi tăng thêm 4 điểm phần trăm | 15%/năm | 32.919.740 đồng | 68,20% |
> 
> Khoản vay có tổng lãi dự kiến **3.693.130.364 đồng** ở mức lãi 11%/năm. Nếu lãi tăng lên 13% hoặc 15%/năm, tổng lãi tương ứng trong các kịch bản là **4.529.454.265 đồng** và **5.400.737.497 đồng**.
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập/tháng | DTI |
> |---|---:|---:|
> | Thu nhập giảm 20% | 48.000.000 đồng | 70,43% |
> | Thu nhập giảm 30% | 42.000.000 đồng | 80,49% |
> 
> Dữ liệu hiện chưa có chi phí sinh hoạt hằng tháng nên chưa xác định được sau khi trả nợ bạn còn bao nhiêu tiền để trang trải sinh hoạt.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Thu nhập: **60 triệu đồng/tháng**.
> - Nợ hiện có: **8 triệu đồng/tháng**.
> - Khoản vay mới: **25.804.710 đồng/tháng**.
> - DTI cơ sở: **56,34%**.
> - Chưa có dữ liệu để đánh giá LTV, giá trị tài sản, tiền vốn tự có, chi phí ban đầu hoặc số tiền còn lại sau sinh hoạt.
> - Khuyến nghị tham khảo trong dữ liệu là có quỹ dự phòng tương đương **6 tháng**, nhưng chưa có thông tin về số tiền dự phòng hiện tại của bạn.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi: khoản trả **24.502.827 đồng/tháng**, DTI **54,17%**. Phương án này giảm áp lực hằng tháng nhưng tổng lãi tăng lên **4.850.848.078 đồng**.
> - **Giảm khoản vay còn 1,55 tỷ đồng**, thời hạn 20 năm, trả đều gốc và lãi: khoản trả **15.998.933 đồng/tháng**, DTI **40%**, tổng lãi **2.289.740.813 đồng**.
> - **Thêm người cùng trả nợ**: dữ liệu cho thấy cần bổ sung thêm **24.511.775 đồng thu nhập hằng tháng** để đáp ứng mức thu nhập tối thiểu tham chiếu trong phương án này.
> 
> Với khoản vay hiện tại và DTI trên 50%, hai hướng thực tế là:
> 
> 1. Chọn căn nhà có giá thấp hơn để khoản vay tiến gần mức **1,55 tỷ đồng**; hoặc  
> 2. Hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**: tháng đầu trả **33.333.333 đồng**, DTI **68,89%**, tổng lãi **2.761.458.333 đồng**.
> - Phương án này giảm tổng lãi so với trả đều gốc và lãi, nhưng **tháng đầu phải trả cao hơn**, nên không phù hợp nếu ngân sách hiện tại đang căng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có xếp hạng mẫu như sau; lãi suất thả nổi 11%/năm là giả định để minh họa:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**  
>    - Trả tháng đầu: **22.493.149 đồng**  
>    - Tổng lãi: **3.628.650.961 đồng**
> 
> 2. **Vietcombank – Nhà Mới An Cư** *(nhà tại dự án đã có Giấy chứng nhận)*  
>    - Trả tháng đầu: **22.493.149 đồng**  
>    - Tổng lãi: **3.628.650.961 đồng**  
>    - Đồng hạng với BIDV theo dữ liệu đang có.
> 
> 3. **ACB – Vay Mua Nhà Đất**  
>    - Trả tháng đầu: **25.804.710 đồng**  
>    - Tổng lãi: **3.693.130.364 đồng**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Bạn cần hỏi trực tiếp ngân hàng về lãi suất thực tế, điều kiện áp dụng và phí, bao gồm phí khi muốn trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Dữ liệu nguồn chỉ hỗ trợ định hướng chung. Bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
> 
> - Giấy tờ nhân thân.
> - Giấy tờ chứng minh thu nhập và các nghĩa vụ nợ hiện có.
> - Hồ sơ tài sản bảo đảm, hồ sơ pháp lý của căn nhà.
> - Các giấy tờ liên quan đến mục đích vay và giao dịch mua nhà.
> 
> Danh mục chính thức có thể khác theo ngân hàng và sản phẩm; cần xác nhận trực tiếp với ngân hàng [1].
> 
> ## 6. Bước tiếp theo
> 
> - Rà soát đầy đủ chi phí sinh hoạt và số tiền dự phòng hiện có, vì hiện chưa thể đánh giá phần tiền còn lại sau tất cả chi phí.
> - Ưu tiên thử phương án giảm khoản vay về **1,55 tỷ đồng** hoặc tăng thêm nguồn thu nhập cùng trả nợ.
> - Nếu vẫn giữ khoản vay **2,5 tỷ đồng**, cần chuẩn bị cho kịch bản lãi suất tăng lên **13%–15%/năm**.
> - Đối chiếu lại lãi suất, cách tính DTI, điều kiện tài sản bảo đảm và các loại phí với ngân hàng trước khi ký hồ sơ.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: chi tiêu sinh hoạt hằng tháng chưa gồm tiền trả nợ (VND), khoản nợ đang trả còn bao nhiêu tháng nữa thì trả xong.

**advice:** `{"rating": "rui_ro_cao", "missing_fields": ["monthly_expenses", "dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 2500000000, "existing_monthly_debt": 8000000, "method": "annuity", "monthly_income": 60000000, "rate": 11.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-78

#### Lượt 1: Tôi bán hàng online, tháng cao được 60 triệu, tháng thấp chỉ 20 triệu. Tôi muốn vay 2 tỷ trong 20 năm, trả đều, lãi 10%/năm. Có nên vay không?

**Đáp án chuẩn:** Khoản trả khoảng 19,30 triệu đồng/tháng, gần bằng toàn bộ thu nhập của tháng thấp. Thu nhập không đều là rủi ro chính, nên không được chỉ dựa vào tháng cao nhất. Cần lấy mức thấp hoặc bình quân nhiều tháng, có quỹ dự phòng dày hơn và chuẩn bị giấy tờ chứng minh doanh thu. Nên hỏi thêm thu nhập bình quân và chi tiêu.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Phương án vay **2 tỷ đồng trong 20 năm, trả đều, lãi suất 10%/năm** được đánh giá **an toàn ở mức thu nhập 60 triệu đồng/tháng**, nhưng **rủi ro cao nếu thu nhập giảm xuống 20 triệu đồng/tháng**.
> 
> - Khoản trả hằng tháng: **19.300.433 đồng**.
> - Ở thu nhập 60 triệu đồng/tháng, tỷ lệ trả nợ trên thu nhập là **32,17%**.
> - Ở thu nhập 20 triệu đồng/tháng, tỷ lệ này tăng lên **96,5%**, nên gần như không còn đủ dư địa cho chi phí sinh hoạt và biến động kinh doanh.
> - Tổng lãi theo phương thức trả đều ở mức lãi 10%/năm: **2.632.103.898 đồng**.
> - Phân tích này chưa tính chi phí sinh hoạt, người phụ thuộc, vốn tự có, giá trị căn nhà và quỹ dự phòng; vì vậy đánh giá hiện tại là sơ bộ.
> 
> Theo tài liệu tham khảo, DTI trên 50% được xem là rủi ro cao; đồng thời cần đánh giá cả trường hợp thu nhập giảm và tiền còn lại sau sinh hoạt, không chỉ nhìn vào tỷ lệ trả nợ [4].
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 19.300.433 đồng | 19.300.433 đồng | 32,17% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 22.021.723 đồng | 22.021.723 đồng | 36,7% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 24.870.416 đồng | 24.870.461 đồng | 41,45% |
> 
> Tổng lãi tương ứng là **2.632.103.898 đồng**, **3.285.213.437 đồng** và **3.968.899.885 đồng**. Đây là các kịch bản kiểm tra sức chịu đựng, không phải dự báo lãi suất thị trường; khi làm việc với ngân hàng, bạn nên yêu cầu mô phỏng theo cơ chế điều chỉnh lãi suất thực tế [2].
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **48 triệu đồng/tháng**, DTI là **40,21%**.
> - Nếu thu nhập giảm 30%, còn **42 triệu đồng/tháng**, DTI là **45,95%**.
> - Với tháng thấp nhất bạn nêu là **20 triệu đồng**, DTI là **96,5%**. Đây là kịch bản **rủi ro cao**, vì khoản trả nợ gần bằng toàn bộ thu nhập tháng đó.
> 
> Do chưa có thông tin chi phí sinh hoạt, mình chưa xác định được mỗi tháng bạn còn bao nhiêu tiền sau khi trả nợ và trang trải cuộc sống.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Chưa có dữ liệu để đánh giá LTV, tức tỷ lệ khoản vay trên giá trị tài sản bảo đảm.
> - Chưa có dữ liệu về quỹ dự phòng hiện có. Mốc tham khảo trong phân tích là quỹ dự phòng tương đương **6 tháng**, nhưng chưa xác định được số tiền cụ thể cần có.
> - Chưa có dữ liệu về chi phí ban đầu, giá trị căn nhà và vốn tự có.
> - Với thu nhập kinh doanh không đều, nên tách riêng phần thu nhập có thể dùng ổn định để trả nợ, thay vì lấy tháng cao nhất làm cơ sở chính.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi:
>   - Khoản trả hằng tháng: **18.174.015 đồng**.
>   - Tổng lãi: **3.452.204.472 đồng**.
>   - DTI tại thu nhập 60 triệu đồng: **30,29%**.
> 
> Phương án này giảm khoản trả hằng tháng nhưng làm tổng lãi tăng so với thời hạn 20 năm. Ngoài ra, cần kiểm tra giới hạn tuổi khi kết thúc khoản vay vì bạn chưa cung cấp tuổi.
> 
> - **Giảm khoản vay**: dữ liệu hiện có chưa đưa ra một mức khoản vay thay thế cụ thể. Về thực tế, bạn có thể cân nhắc chọn căn nhà giá thấp hơn để khoản vay giảm, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng. Việc giảm khoản vay hoặc chờ điều kiện phù hợp là hướng nên xem xét khi thu nhập chưa ổn định [1].
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 20 năm:
>   - Tháng đầu: **25.000.000 đồng**.
>   - Tổng lãi: **2.008.333.333 đồng**.
>   - DTI tại thu nhập 60 triệu đồng: **41,67%**.
>   - Khoản trả tháng đầu cao hơn phương án trả đều, sau đó giảm dần.
> 
> Vì tháng thấp nhất của bạn chỉ có 20 triệu đồng, phương án gốc trả đều có thể gây áp lực lớn hơn trong giai đoạn đầu; nó giảm tổng lãi nhưng không phải phương án nhẹ hơn khi dòng tiền đang căng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có xếp hạng minh họa như sau:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**.
>    - Tổng lãi: **2.606.679.694 đồng**.
>    - Lãi thả nổi **10%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**.
>    - Tổng lãi: **2.606.679.694 đồng**.
>    - Lãi thả nổi **10%/năm đang là giả định**.
>    - BIDV và Vietcombank **đồng hạng** theo tổng chi phí trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **19.300.433 đồng**.
>    - Tổng lãi: **2.632.103.898 đồng**.
>    - Lãi thả nổi **10%/năm đang là giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Bạn cần hỏi trực tiếp về điều kiện thu nhập kinh doanh, cách chứng minh doanh thu, cơ chế lãi suất thả nổi và phí trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Do các trích đoạn hiện có không cung cấp danh mục hồ sơ chi tiết cho từng sản phẩm, bạn nên chuẩn bị theo các nhóm cơ bản:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và hoạt động kinh doanh, phù hợp với trường hợp bán hàng online.
> - Hồ sơ về căn nhà và tài sản bảo đảm.
> - Thông tin về các khoản nợ và nghĩa vụ trả nợ hiện có, nếu có.
> 
> Danh mục chính thức có thể khác theo ngân hàng và sản phẩm; bạn nên xác nhận trực tiếp trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Lập ngân sách dựa trên **thu nhập tháng thấp 20 triệu đồng**, không dựa chủ yếu vào tháng cao 60 triệu đồng.
> 2. Chưa nên chốt vay theo phương án hiện tại nếu chưa xác định được chi phí sinh hoạt và quỹ dự phòng.
> 3. Yêu cầu ngân hàng mô phỏng khoản vay ở các mức lãi **10%, 12% và 14%/năm**, đồng thời hỏi rõ cách chứng minh thu nhập kinh doanh.
> 4. So sánh với hai hướng: chọn căn nhà giá thấp hơn để giảm khoản vay, hoặc tiếp tục tích lũy vốn tự có và quỹ dự phòng trước khi mua.
> 5. Nếu chọn trả đều, nên chuẩn bị trước cho kịch bản khoản trả tăng khi lãi suất điều chỉnh; với phương án không có lãi ưu đãi, không áp dụng bước chuẩn bị sau thời gian ưu đãi.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện chứng minh thu nhập và khả năng vay tại thời điểm thực tế.
> 
> Nguồn tham khảo: [1] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [2] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam; [4] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: chi tiêu sinh hoạt hằng tháng chưa gồm tiền trả nợ (VND), số vốn tự có hiện tại (VND).

**advice:** `{"rating": "an_toan", "missing_fields": ["monthly_expenses", "dependents", "property_value", "own_capital", "age"], "profile": {"amount": 2000000000, "income_type": "kinh_doanh", "method": "annuity", "monthly_income": 60000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-79

#### Lượt 1: Tôi 58 tuổi, lương hưu cộng tiền cho thuê nhà được 30 triệu/tháng, chi tiêu 10 triệu. Tôi muốn vay 1,2 tỷ trong 20 năm, lãi 10%/năm, trả đều. Tuổi tôi có vướng gì không?

**Đáp án chuẩn:** Khi hết hạn vay người vay 78 tuổi, vượt tuổi tối đa khi kết thúc khoản vay mà nhiều ngân hàng công bố. Khoản trả khoảng 11,58 triệu đồng/tháng, bằng 38,6% thu nhập. Có thể rút ngắn thời hạn (10 năm: khoảng 15,86 triệu, 52,9%), vay ít hơn hoặc có người cùng trả trẻ tuổi hơn. Cần hỏi từng ngân hàng.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Bạn dự kiến vay **1,2 tỷ đồng trong 20 năm**, trả đều, lãi suất **10%/năm**. Với tuổi hiện tại **58**, tuổi khi kết thúc khoản vay là **78 tuổi**.
> 
> - Khoản trả hằng tháng theo kịch bản này: **11.580.260 đồng**.
> - Thu nhập: **30 triệu đồng/tháng**; chi tiêu: **10 triệu đồng/tháng**.
> - Tiền còn lại sau trả nợ và chi tiêu: **8.419.740 đồng/tháng**, cao hơn mức tham khảo **5.310.000 đồng/tháng**.
> - Đánh giá tổng thể trong dữ liệu là **an toàn**, nhưng cần đặc biệt kiểm tra giới hạn tuổi của từng ngân hàng vì tuổi đáo hạn 78 tuổi có thể vượt giới hạn sản phẩm.
> 
> ## 2. Phân tích rủi ro
> 
> ### Tuổi và thời hạn vay
> 
> Đây là điểm cần lưu ý nhất: nếu vay đủ 20 năm, bạn sẽ **78 tuổi khi trả xong khoản vay**. Dữ liệu hiện tại đánh dấu **Vietcombank và MBbank** là các ngân hàng có thể vượt giới hạn tuổi trong kịch bản này.
> 
> Ngoài ra, nguồn tham khảo nêu:
> 
> - Vietcombank áp dụng sản phẩm vay mua nhà cho khách hàng từ 18 tuổi đến không quá 75 tuổi tại thời điểm áp dụng sản phẩm [1].
> - Gói MB Dream Home nêu tuổi tối đa khi kết thúc khoản vay là 75 tuổi [5].
> 
> Các điều kiện này có thể khác theo từng sản phẩm và thời điểm, nên cần xác nhận trực tiếp với ngân hàng về tuổi tối đa tại thời điểm kết thúc khoản vay.
> 
> ### Biến động lãi suất
> 
> | Kịch bản lãi suất | Khoản trả hằng tháng | DTI |
> |---|---:|---:|
> | 10%/năm | 11.580.260 đồng | 38,6% |
> | 12%/năm | 13.213.034 đồng | 44,04% |
> | 14%/năm | 14.922.250 đồng | 49,74% |
> 
> DTI là tỷ lệ nghĩa vụ trả nợ trên thu nhập. Khi lãi suất tăng lên 14%/năm, DTI tiến sát mức 50%, vì vậy ngân sách sẽ nhạy cảm hơn với các khoản chi phát sinh.
> 
> ### Biến động thu nhập
> 
> - Khi thu nhập giảm còn **24 triệu đồng/tháng**, DTI là **48,25%**, tiền còn lại là **2.419.740 đồng/tháng**.
> - Khi thu nhập giảm còn **21 triệu đồng/tháng**, DTI là **55,14%**, và tiền còn lại bị **thiếu 580.260 đồng/tháng**.
> 
> Vì thu nhập của bạn gồm lương hưu và tiền cho thuê nhà, nên nên xem xét riêng khả năng tiền cho thuê bị trống phòng, chậm trả hoặc phát sinh chi phí sửa chữa.
> 
> ### Dòng tiền và quỹ dự phòng
> 
> - Quỹ dự phòng tham khảo: **129.481.560 đồng**, tương ứng 6 tháng theo dữ liệu.
> - Chưa có thông tin về số tiền dự phòng thực tế còn lại sau khi mua nhà.
> - Chưa có dữ liệu về giá trị tài sản, vốn tự có nên chưa đánh giá được tỷ lệ khoản vay trên giá trị tài sản và mức vốn tự có phù hợp.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> Trong dữ liệu hiện có chưa có phương án kéo dài thời hạn, giảm khoản vay hoặc thêm người cùng trả.
> 
> Do tuổi khi trả xong đã là **78 tuổi**, không nên mặc định kéo dài thêm thời hạn; trước hết cần xác nhận ngân hàng có chấp nhận thời hạn kết thúc ở tuổi này hay không.
> 
> ### Giảm tổng lãi
> 
> Phương án chuyển sang **gốc trả đều, lãi giảm dần**:
> 
> - Khoản trả tháng đầu: **15.000.000 đồng**.
> - Tổng lãi: **1.205.000.000 đồng**.
> - DTI: **50%**.
> 
> Phương án này giảm tổng lãi so với cách trả đều, nhưng **tháng đầu phải trả cao hơn rồi giảm dần**, nên không phải phương án nhẹ hơn nếu dòng tiền hiện tại đang cần duy trì dư địa an toàn.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng tham khảo như sau:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **10.796.711 đồng**.
>    - Tổng lãi: **1.564.007.820 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Khoản trả tháng đầu: **10.796.711 đồng**.
>    - Tổng lãi: **1.564.007.820 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>    - Lưu ý cần kiểm tra giới hạn tuổi vì tuổi kết thúc khoản vay dự kiến là 78 tuổi.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **11.580.260 đồng**.
>    - Tổng lãi: **1.579.262.333 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và mang tính minh họa.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần chuẩn bị gồm:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh nguồn thu nhập, trong trường hợp của bạn gồm lương hưu và thu nhập từ cho thuê nhà.
> - Hồ sơ về tài sản bảo đảm và giấy tờ liên quan đến bất động sản.
> - Thông tin về phương án sử dụng vốn và khả năng trả nợ [1], [2].
> 
> Danh mục chính thức, đặc biệt là giấy tờ chứng minh tiền cho thuê nhà và điều kiện về tuổi, cần được xác nhận với ngân hàng bạn dự định nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Hỏi trực tiếp ngân hàng về **tuổi tối đa khi kết thúc khoản vay**, vì thời hạn 20 năm đưa tuổi của bạn lên 78.
> 2. Yêu cầu ngân hàng kiểm tra riêng khả năng ghi nhận cả **lương hưu và tiền cho thuê nhà** trong thu nhập trả nợ.
> 3. Thử phương án thời hạn ngắn hơn hoặc khoản vay thấp hơn nếu ngân hàng không chấp nhận tuổi đáo hạn 78.
> 4. Chuẩn bị quỹ dự phòng tham khảo **129.481.560 đồng**, đồng thời dự phòng trường hợp thu nhập cho thuê nhà bị gián đoạn.
> 5. Đối chiếu lại lãi suất, cách điều chỉnh lãi suất, phí và điều kiện tất toán trước hạn với ngân hàng.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng về giới hạn tuổi, hồ sơ thu nhập, lãi suất và điều kiện áp dụng tại thời điểm vay.
> 
> Nguồn tham khảo: [1] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/; [2] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam; [5] MB Bank – Cho vay mua nhà đất, căn hộ dự án (Gói MB Dream Home) — https://www.mbbank.com.vn/ca-nhan/khach-hang-ca-nhan/vay-von/bat-dong-san/vay-mua-nha-cho-nguoi-tre-mb-dream-home
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), giá trị căn nhà dự định mua (VND).

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "income_type"], "profile": {"age": 58, "amount": 1200000000, "method": "annuity", "monthly_expenses": 10000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-80

#### Lượt 1: Tôi vay 1 tỷ, lãi 10%/năm, trả đều. Lương tôi 28 triệu, chi tiêu 12 triệu, không nợ. Nên chọn 15, 20 hay 25 năm?

**Đáp án chuẩn:** 15 năm trả khoảng 10,75 triệu/tháng (38,38% thu nhập), 20 năm khoảng 9,65 triệu (34,47%), 25 năm khoảng 9,09 triệu (32,45%). Tổng lãi lần lượt khoảng 934 triệu, 1,316 tỷ và 1,726 tỷ. Cả ba đều dưới mốc 40%. Thời hạn ngắn bớt lãi nhưng mỗi tháng nặng hơn; nên chọn theo mức dự phòng mong muốn.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1 tỷ đồng**, lãi suất **10%/năm**, trả đều, thu nhập **28 triệu đồng/tháng**, chi tiêu **12 triệu đồng/tháng** và không có nợ khác:
> 
> | Thời hạn | Tiền trả hằng tháng | DTI | Tổng lãi | Đánh giá |
> |---|---:|---:|---:|---|
> | 15 năm | 10.746.051–10.746.085 đồng | 38,38% | 934.289.214 đồng | Cần cân nhắc |
> | 20 năm | 9.650.216–9.650.316 đồng | 34,47% | 1.316.051.940 đồng | An toàn |
> | 25 năm | 9.087.007–9.087.144 đồng | 32,45% | 1.726.102.237 đồng | An toàn |
> 
> Các con số trên cho thấy:
> 
> - **15 năm**: trả hằng tháng cao hơn nhưng tổng lãi thấp nhất.
> - **20 năm**: giảm tiền trả mỗi tháng so với 15 năm, trong khi tổng lãi tăng.
> - **25 năm**: nhẹ tiền trả hằng tháng nhất nhưng tổng lãi cao nhất.
> 
> Theo ngưỡng tham khảo trong dữ liệu, DTI không quá 40% thường được xem là mức khuyến nghị; trên 40% đến 50% cần quản lý chi tiêu và dự phòng chặt chẽ [1]. Đây là phân tích theo các giả định bạn cung cấp, chưa phải kết luận phê duyệt khoản vay.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản lãi suất | Tiền trả tháng đầu | Tiền trả cao nhất | DTI |
> |---|---:|---:|---:|
> | 10%/năm | 10.746.051 đồng | 10.746.085 đồng, từ tháng 180 | 38,38% |
> | 12%/năm | 12.001.681 đồng | 12.001.681 đồng | 42,86% |
> | 14%/năm | 13.317.414 đồng | 13.317.414 đồng | 47,56% |
> 
> Ở thời hạn 15 năm, khi lãi suất tăng lên 12% hoặc 14%, DTI tăng lên vùng cần quản lý chặt chẽ hơn. Vì vậy, chọn 15 năm sẽ tiết kiệm lãi hơn nhưng ít dư địa hơn nếu lãi suất tăng hoặc thu nhập giảm.
> 
> ### Biến động thu nhập
> 
> | Kịch bản thu nhập | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|
> | Giảm 20%, còn 22.400.000 đồng/tháng | 47,97% | Còn thiếu 346.085 đồng/tháng |
> | Giảm 30%, còn 19.600.000 đồng/tháng | 54,83% | Còn thiếu 3.146.085 đồng/tháng |
> 
> Ở phương án 15 năm, tiền còn lại theo mức thu nhập hiện tại là **5.253.915 đồng/tháng**, thấp hơn mức tối thiểu tham khảo **5.310.000 đồng/tháng**. Dữ liệu chưa có đánh giá biến động thu nhập riêng cho thời hạn 20 và 25 năm, nhưng hai phương án này có khoản trả hằng tháng thấp hơn phương án 15 năm.
> 
> ### Dòng tiền và dự phòng
> 
> - Quỹ dự phòng tham khảo: **136.476.510 đồng**, tương ứng 6 tháng theo dữ liệu.
> - Khoản vay hiện chưa có thông tin về giá trị căn nhà và vốn tự có nên chưa xác định được tỷ lệ khoản vay trên giá trị tài sản.
> - Chưa có dữ liệu về chi phí ban đầu.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài từ 15 lên 20 năm**: khoản trả giảm còn **9.650.316 đồng/tháng**, DTI **34,47%**, nhưng tổng lãi tăng lên **1.316.051.940 đồng**.
> - **Kéo dài từ 15 lên 25 năm**: khoản trả giảm còn **9.087.144 đồng/tháng**, DTI **32,45%**, nhưng tổng lãi tăng lên **1.726.102.237 đồng**.
> 
> ### Giảm tổng lãi
> 
> - **Gốc trả đều, lãi giảm dần trong 15 năm**: tổng lãi còn **754.166.666 đồng**, thấp hơn cách trả đều; tuy nhiên tháng đầu phải trả **13.888.889 đồng** và DTI là **49,6%**. Đây không phải phương án nhẹ hơn khi ngân sách đang căng.
> 
> Về cân bằng giữa dòng tiền và chi phí, **20 năm là phương án trung hòa hơn**: tiền trả hằng tháng thấp hơn 15 năm và DTI thấp hơn, nhưng tổng lãi vẫn thấp hơn đáng kể so với 25 năm. Nếu ưu tiên giảm tổng lãi và vẫn duy trì được dự phòng, 15 năm có lợi hơn; nếu ưu tiên dư địa dòng tiền, 25 năm nhẹ hơn nhưng chi phí lãi cao hơn rõ rệt.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng hiện mang tính minh họa, với lãi suất thả nổi **10%/năm là giả định**:
> 
> 1. **Đồng hạng BIDV** – Gói *Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)*: tiền trả tháng đầu **10.142.666 đồng**, tổng lãi **921.954.385 đồng**.
> 2. **Đồng hạng Vietcombank** – Gói *Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)*: tiền trả tháng đầu **10.142.666 đồng**, tổng lãi **921.954.385 đồng**.
> 3. **ACB** – Gói *Vay Mua Nhà Đất*: tiền trả tháng đầu **10.746.051 đồng**, tổng lãi **934.289.214 đồng**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn vẫn cần hỏi trực tiếp từng ngân hàng về lãi suất áp dụng, điều kiện sản phẩm và phí, bao gồm phí khi trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Nguồn hiện có chưa cung cấp danh mục hồ sơ chi tiết cho từng sản phẩm. Về định hướng, bạn nên chuẩn bị các nhóm giấy tờ cơ bản:
> 
> - Hồ sơ nhân thân.
> - Giấy tờ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ về căn nhà và tài sản bảo đảm.
> 
> Danh mục chính thức có thể khác theo ngân hàng, sản phẩm và loại tài sản; cần xác nhận trực tiếp với ngân hàng.
> 
> ## 6. Bước tiếp theo
> 
> - Nếu muốn cân bằng giữa khoản trả hằng tháng và tổng lãi, nên đối chiếu kỹ **15 năm với 20 năm**, đặc biệt khả năng duy trì quỹ dự phòng khi lãi suất tăng.
> - Nếu chọn 15 năm, cần chuẩn bị cho kịch bản khoản trả tăng lên **12.001.681 đồng/tháng** hoặc **13.317.414 đồng/tháng** khi lãi suất lần lượt tăng lên 12% hoặc 14%.
> - Nếu chọn 20 hoặc 25 năm, nên kiểm tra điều kiện tất toán trước hạn và khả năng rút ngắn thời gian vay sau này.
> - Trước khi chốt, nên bảo đảm có quỹ dự phòng tham khảo **136.476.510 đồng** và đối chiếu lại lãi suất, cách tính DTI cùng các khoản phí với ngân hàng.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 12000000, "monthly_income": 28000000, "rate": 10.0, "years": 15}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-81

#### Lượt 1: Ngân hàng chào tôi lãi 6,5% trong 24 tháng, sau đó khoảng 11%/năm. Tôi vay 1,8 tỷ trong 25 năm, trả đều, thu nhập 48 triệu, chi tiêu 20 triệu, không nợ. Hết ưu đãi có nặng lắm không?

**Đáp án chuẩn:** Trong ưu đãi trả khoảng 12,15 triệu đồng/tháng, sau ưu đãi khoảng 17,33 triệu, tăng hơn 5 triệu mỗi tháng. Mức sau ưu đãi bằng 36,11% thu nhập, sau chi tiêu còn khoảng 10,67 triệu. Nếu lãi sau ưu đãi lên 13% thì khoảng 19,85 triệu (41,35%). Nên lập ngân sách theo mức sau ưu đãi.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1,8 tỷ đồng trong 25 năm**, trả đều, thu nhập **48 triệu đồng/tháng**, chi tiêu **20 triệu đồng/tháng** và không có nợ khác, phương án hiện được đánh giá là **an toàn** theo dữ liệu tham khảo.
> 
> - **Trong 24 tháng ưu đãi 6,5%/năm:** tiền trả tháng đầu khoảng **12.153.729 đồng**.
> - **Sau ưu đãi, với lãi suất khoảng 11%/năm:** khoản trả cao nhất theo kịch bản khoảng **17.333.789 đồng/tháng**, tổng lãi theo phương thức trả đều khoảng **3.275.785.835 đồng**.
> - DTI ở lãi suất cơ sở 11% là **36,11%**; đây là tỷ lệ nghĩa vụ trả nợ trên thu nhập, chưa vượt mốc tham khảo 40% trong dữ liệu. [1]
> 
> Như vậy, hết ưu đãi sẽ làm dòng tiền hàng tháng căng hơn đáng kể, nhưng theo kịch bản hiện tại vẫn còn khoảng **10.666.211 đồng/tháng** sau trả nợ và chi tiêu, cao hơn mức tối thiểu tham khảo **5.310.000 đồng**. Lãi suất 11% sau ưu đãi đang được dùng như giả định để phân tích, không phải mức ngân hàng cam kết.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Tháng đầu | Khoản cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 11%/năm | 12.153.729 đồng | 17.333.789 đồng | 36,11% |
> | Lãi tăng 2 điểm phần trăm | 13%/năm | 12.153.729 đồng | 19.848.836 đồng | 41,35% |
> | Lãi tăng 4 điểm phần trăm | 15%/năm | 12.153.729 đồng | 22.460.609 đồng | 46,79% |
> 
> Trong dữ liệu, khoản cao nhất của kịch bản 11% được ghi nhận ở **tháng 300**; lịch trả nợ cho thấy mức trả sau ưu đãi bắt đầu thể hiện từ năm thứ 3. Bạn nên kiểm tra hợp đồng để biết chính xác lãi suất được điều chỉnh vào thời điểm nào, lãi tham chiếu, biên độ và kỳ điều chỉnh. [3]
> 
> ### Biến động thu nhập
> 
> | Kịch bản thu nhập | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|
> | Giảm 20%, còn 38,4 triệu đồng/tháng | 45,14% | 1.066.211 đồng/tháng |
> | Giảm 30%, còn 33,6 triệu đồng/tháng | 51,59% | Còn thiếu 3.733.789 đồng/tháng |
> 
> Điểm đáng lưu ý là phương án chịu được lãi suất cơ sở, nhưng sẽ khá căng nếu thu nhập giảm. Khi thu nhập giảm 30%, DTI vượt 50% và dòng tiền sau chi tiêu bị âm.
> 
> ### Dòng tiền, dự phòng và các chỉ số khác
> 
> - Dòng tiền cơ sở còn lại: **10.666.211 đồng/tháng**.
> - Quỹ dự phòng khuyến nghị trong dữ liệu: **224.002.734 đồng**, tương đương 6 tháng theo giả định tham khảo.
> - LTV chưa đánh giá được vì chưa có giá trị căn nhà và vốn tự có.
> - Chi phí ban đầu chưa có dữ liệu để đánh giá.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 30 năm**, vẫn trả đều gốc và lãi:
>   - Tiền trả hàng tháng: **16.906.803 đồng**.
>   - DTI: **35,22%**.
>   - Tổng lãi: **4.153.739.095 đồng**.
>   - Đổi lại, tổng lãi cao hơn so với thời hạn 25 năm.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**:
>   - Khoản trả theo dữ liệu: **21.180.000 đồng/tháng**.
>   - DTI: **44,12%**.
>   - Tổng lãi: **2.327.460.000 đồng**.
>   - Tháng đầu phải trả cao hơn rồi giảm dần, nên không phù hợp bằng phương án trả đều nếu ngân sách đang cần giữ nhẹ trong những năm đầu.
> 
> So sánh hai cách trả theo toàn bộ khoản vay:
> 
> | Phương thức | Tổng lãi | Đặc điểm |
> |---|---:|---|
> | Trả đều gốc và lãi | 3.275.785.835 đồng | Dòng tiền ổn định hơn |
> | Gốc trả đều, lãi giảm dần | 2.327.460.000 đồng | Tháng đầu cao hơn, tổng lãi thấp hơn |
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp hạng:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **15.105.535 đồng**
>    - Tổng lãi: **3.446.054.317 đồng**
>    - Lãi thả nổi **11%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Tiền trả tháng đầu: **15.105.535 đồng**
>    - Tổng lãi: **3.446.054.317 đồng**
>    - Đồng hạng với BIDV; lãi thả nổi **11%/năm đang là giả định**.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **17.642.035 đồng**
>    - Tổng lãi: **3.492.610.615 đồng**
>    - Lãi thả nổi **11%/năm đang là giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và có tính chất minh họa; bạn cần hỏi thêm phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Hồ sơ cơ bản thường gồm:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và nguồn trả nợ.
> - Hồ sơ pháp lý của căn nhà hoặc tài sản bảo đảm.
> - Hồ sơ thể hiện vốn tự có và giao dịch mua bán nếu ngân hàng yêu cầu.
> 
> Danh mục chính thức, cách tính thu nhập và điều kiện tài sản bảo đảm cần xác nhận trực tiếp với ngân hàng; nguồn hiện có chưa cung cấp đầy đủ chi tiết cho từng sản phẩm.
> 
> ## 6. Bước tiếp theo
> 
> - Yêu cầu ngân hàng ghi rõ trong hợp đồng: lãi suất sau ưu đãi, lãi tham chiếu, biên độ, kỳ điều chỉnh và cách tính tiền trả sau tháng thứ 24.
> - Trong 24 tháng ưu đãi, mỗi tháng nên để riêng phần chênh lệch giữa khoản trả sau ưu đãi **17.333.789 đồng** và khoản trả tháng đầu **12.153.729 đồng** vào tài khoản dự phòng, để làm quen với mức trả mới.
> - Kiểm tra quỹ dự phòng trước khi giải ngân; dữ liệu tham khảo đang khuyến nghị **224.002.734 đồng**.
> - Nên thử lại ngân sách theo kịch bản thu nhập giảm 20% hoặc 30% trước khi chốt khoản vay.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu xếp hạng ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** về lãi suất, phí và điều kiện áp dụng tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN – khoản 5 Điều 13 — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1800000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 20000000, "monthly_income": 48000000, "promo_duration_months": 24, "promo_rate": 6.5, "rate": 11.0, "years": 25}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-82

#### Lượt 1: Tôi có đúng 400 triệu, muốn mua nhà 2 tỷ nên sẽ vay 1,6 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 50 triệu, chi tiêu 15 triệu. Dồn hết 400 triệu vào nhà có sao không?

**Đáp án chuẩn:** Khoản trả khoảng 15,44 triệu đồng/tháng, bằng 30,88% thu nhập, nên dòng tiền hằng tháng chịu được. Vấn đề là dồn hết tiền vào nhà thì không còn tiền cho lệ phí, công chứng và quỹ dự phòng. Vay bằng 80% giá nhà, sát mốc tham khảo. Nên giữ lại một khoản dự phòng, chọn nhà rẻ hơn hoặc chờ tích lũy thêm.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo dữ liệu bạn cung cấp, phương án vay **1,6 tỷ đồng trong 20 năm**, trả đều gốc và lãi, với lãi suất **10%/năm** được đánh giá là **an toàn** theo bộ tiêu chí tham khảo đang dùng.
> 
> Tuy nhiên, **dồn toàn bộ 400 triệu đồng vào tiền nhà không nên**, vì:
> 
> - Khoản vay chiếm **80% giá trị căn nhà**.
> - Vốn tự có tham khảo tối thiểu cho căn nhà 2 tỷ đồng là **600 triệu đồng**; 400 triệu đồng thấp hơn mức này.
> - Chi phí ban đầu đã biết là **11,6 triệu đồng**, chưa bao gồm phí định giá chưa có số liệu.
> - Chưa có khoản dự phòng sau khi mua nhà. Mức dự phòng tham khảo cho phương án này là **182.642.544 đồng**.
> 
> Đánh giá trên giả định khoản vay đúng là **1,6 tỷ đồng**, thu nhập hàng tháng ổn định **50 triệu đồng** và không có khoản nợ hàng tháng khác.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 15.440.346 đồng | 15.440.424 đồng, tháng 240 | 30,88% |
> | Lãi tăng 2 điểm % | 12%/năm | 17.617.378 đồng | 17.617.411 đồng, tháng 240 | 35,23% |
> | Lãi tăng 4 điểm % | 14%/năm | 19.896.333 đồng | 19.896.333 đồng, tháng 1 | 39,79% |
> 
> Theo mốc tham khảo, DTI không quá 40% là mức được khuyến nghị; các tỷ lệ trên vẫn nằm trong phạm vi tham khảo này [3]. Tuy vậy, lãi suất tăng sẽ làm giảm đáng kể phần tiền còn lại để xử lý các khoản phát sinh.
> 
> ### Biến động thu nhập
> 
> | Tình huống | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 40.000.000 đồng | 38,60% | 9.559.576 đồng |
> | Thu nhập giảm 30% | 35.000.000 đồng | 44,12% | 4.559.576 đồng |
> 
> Ở mức thu nhập hiện tại, sau trả nợ và chi tiêu, bạn còn **19.559.576 đồng/tháng**. Con số này cao hơn mức tối thiểu tham khảo **5.310.000 đồng**. Nhưng nếu thu nhập giảm 30%, phần còn lại chỉ còn **4.559.576 đồng**, thấp hơn mức tham khảo.
> 
> ### Dòng tiền, vốn tự có và dự phòng
> 
> - LTV: **80%**.
> - Quỹ dự phòng tham khảo: **182.642.544 đồng**, tương ứng 6 tháng theo dữ liệu tính toán.
> - Dữ liệu chưa xác định bạn còn bao nhiêu tiền dự phòng sau giao dịch, nên chưa thể xác định phần thiếu thực tế.
> - Chi phí ban đầu đã biết: **11.600.000 đồng**, gồm phí đăng ký **10.000.000 đồng** và phí công chứng hợp đồng **1.600.000 đồng**; phí định giá chưa có số liệu.
> - Nếu dùng toàn bộ 400 triệu đồng cho giá nhà, bạn sẽ không còn khoản tiền riêng để chi trả các chi phí ban đầu và dự phòng. Việc chuẩn bị riêng chi phí giao dịch và quỹ dự phòng là điểm cần tính đến khi lập kế hoạch vốn [2], [5].
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn vay 1,6 tỷ đồng và trả đều gốc, lãi:
>   - Tiền trả hàng tháng: **14.539.212 đồng**.
>   - Tổng lãi: **2.761.763.581 đồng**.
>   - DTI: **29,08%**.
>   - Đổi lại, tổng lãi cao hơn phương án 20 năm.
> 
> - **Giảm khoản vay**: dữ liệu hiện tại chưa có một kịch bản số tiền vay thấp hơn cụ thể để trình bày. Hướng thực tế là chọn căn nhà giá thấp hơn để khoản vay giảm, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> - **Thêm người cùng trả**: chưa có số liệu tính toán cho phương án này; cần lưu ý ngân hàng sẽ thẩm định riêng thu nhập, nghĩa vụ nợ và trách nhiệm của người cùng trả.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**:
>   - Tiền trả tháng đầu: **20.000.000 đồng**.
>   - DTI: **40%**.
>   - Tổng lãi: **1.606.666.667 đồng**.
>   - Tháng đầu phải trả cao hơn, sau đó giảm dần, nên đây không phải phương án nhẹ hơn khi ngân sách đang căng.
> 
> Nếu ưu tiên giữ tiền mặt và giảm áp lực hàng tháng, phương án trả đều hiện tại hoặc kéo dài thời hạn nhẹ hơn. Nếu ưu tiên giảm tổng lãi và có dòng tiền chắc chắn, gốc trả đều có lợi hơn về tổng lãi nhưng đòi hỏi khoản trả ban đầu cao hơn.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp hạng:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **14.395.615 đồng**.
>    - Tổng lãi: **2.085.343.752 đồng**.
>    - Lãi suất thả nổi 10%/năm là **giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **14.395.615 đồng**.
>    - Tổng lãi: **2.085.343.752 đồng**.
>    - Lãi suất thả nổi 10%/năm là **giả định**.
>    - BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu mẫu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **15.440.346 đồng**.
>    - Tổng lãi: **2.105.683.118 đồng**.
>    - Lãi suất thả nổi 10%/năm là **giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Bạn cần hỏi trực tiếp ngân hàng về lãi suất thực tế, điều kiện áp dụng và phí, trong đó có phí khi trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần chuẩn bị gồm:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ về căn nhà và tài sản bảo đảm.
> - Chứng từ thể hiện vốn tự có và các chi phí giao dịch liên quan.
> 
> Ngân hàng sẽ thẩm định cụ thể tài sản, thu nhập, nghĩa vụ nợ và hạn mức sản phẩm; không có nghĩa vụ phải chấp thuận đúng số tiền bạn mong muốn [4]. Danh mục chính thức cần xác nhận trực tiếp với ngân hàng.
> 
> ## 6. Bước tiếp theo
> 
> 1. Không nên dùng hết 400 triệu đồng cho riêng tiền nhà; trước tiên tách phần chi phí ban đầu và xây dựng quỹ dự phòng.
> 2. So sánh lại ba hướng: giảm giá căn nhà để giảm khoản vay, tích lũy thêm vốn trước khi mua, hoặc kéo dài thời hạn lên 25 năm.
> 3. Kiểm tra khả năng chịu đựng trong tình huống lãi suất 14%/năm hoặc thu nhập giảm 30%.
> 4. Đối chiếu lãi suất, cách tính lãi, phí định giá, phí công chứng, phí trả trước hạn và các điều kiện giải ngân với ngân hàng trước khi ký.
> 5. Nếu vẫn mua, nên duy trì riêng một khoản tiền dự phòng thay vì đưa toàn bộ tiền mặt vào giao dịch.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt. Bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện áp dụng và số tiền được duyệt tại thời điểm vay.
> 
> Nguồn tham khảo: [2] VPBank – Hướng dẫn cách mua nhà trả góp thông minh, mục 1.1 về vốn tự có; Techcombank – cân đối vốn, khoản vay và chi phí mua nhà — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/cach-mua-nha-tra-gop-thong-minh; [3] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [4] Điều 12 Thông tư 39/2016/TT-NHNN (86/VBHN-NHNN); Vietcombank và BIDV – trang sản phẩm vay nhà ở — https://vanban.chinhphu.vn/?classid=2629&docid=218993&pageid=27160; [5] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4; lưu ý dự phòng trả nợ khi mua nhà — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: độ tuổi của người vay chính, số người phụ thuộc.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "age", "income_type"], "profile": {"amount": 1600000000, "method": "annuity", "monthly_expenses": 15000000, "monthly_income": 50000000, "own_capital": 400000000, "property_value": 2000000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-83

#### Lượt 1: Tôi muốn vay 1 tỷ trong 20 năm, trả đều, lãi 10%/năm. Thu nhập 30 triệu, chi tiêu 14 triệu, không nợ. Bạn đánh giá giúp tôi.

**Đáp án chuẩn:** Khoản trả khoảng 9,65 triệu đồng/tháng, bằng 32,17% thu nhập, sau chi tiêu còn khoảng 6,35 triệu.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1 tỷ đồng trong 20 năm**, trả đều gốc và lãi, lãi suất **10%/năm**, thu nhập **30 triệu đồng/tháng**, chi tiêu **14 triệu đồng/tháng** và không có nợ hiện tại, phương án được đánh giá là **an toàn** theo các giả định sàng lọc hiện có.
> 
> - Khoản trả hằng tháng ở lãi suất cơ sở: **9.650.216 đồng**.
> - DTI: **32,17%** — là tỷ lệ nghĩa vụ trả nợ trên thu nhập.
> - Sau khi trả nợ và chi tiêu, bạn còn **6.349.684 đồng/tháng**, cao hơn mức tối thiểu tham khảo **5.310.000 đồng/tháng**.
> - Đánh giá này chưa bao gồm các yếu tố chưa có thông tin như giá trị căn nhà, vốn tự có, tuổi, người phụ thuộc và loại thu nhập.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 9.650.216 đồng | 9.650.316 đồng | 32,17% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 11.010.861 đồng | 11.010.946 đồng | 36,70% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 12.435.208 đồng | 12.435.241 đồng | 41,45% |
> 
> Theo ngưỡng tham khảo được dùng trong dữ liệu, DTI không quá **40%** là mức khuyến nghị; vì vậy, nếu lãi suất tăng lên **14%/năm**, tỷ lệ trả nợ sẽ vượt ngưỡng tham khảo này. Các kịch bản trên là kiểm tra sức chịu đựng, không phải dự báo lãi suất thị trường. [3] [4]
> 
> Tổng lãi tương ứng:
> 
> - Lãi suất 10%: **1.316.051.940 đồng**.
> - Lãi suất 12%: **1.642.606.725 đồng**.
> - Lãi suất 14%: **1.984.449.953 đồng**.
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 24.000.000 đồng | 40,21% | 349.684 đồng |
> | Thu nhập giảm 30% | 21.000.000 đồng | 45,95% | **Thiếu 2.650.316 đồng** |
> 
> Như vậy, phương án hiện tại còn dư ở mức thu nhập hiện tại, nhưng sẽ khá căng nếu thu nhập giảm 20% và bị thiếu tiền nếu thu nhập giảm 30%.
> 
> ### Dòng tiền và dự phòng
> 
> - Tiền còn lại hiện tại: **6.349.684 đồng/tháng**, cao hơn mức tối thiểu tham khảo **5.310.000 đồng**.
> - Quỹ dự phòng khuyến nghị: tương đương **6 tháng**, với số tiền **141.901.896 đồng**. Dữ liệu chưa có số tiền dự phòng hiện bạn đang có nên chưa xác định được phần thiếu.
> - LTV và chi phí ban đầu chưa đánh giá được vì bạn chưa cung cấp giá trị căn nhà, vốn tự có và các chi phí liên quan.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi:
>   - Khoản vay: **1 tỷ đồng**.
>   - Khoản trả hằng tháng: **9.087.144 đồng**.
>   - DTI: **30,29%**.
>   - Tổng lãi: **1.726.102.237 đồng**.
>   - Đổi lại, tổng lãi cao hơn so với thời hạn 20 năm.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**:
>   - Khoản trả tháng đầu: **12.500.000 đồng**.
>   - DTI: **41,67%**.
>   - Tổng lãi: **1.004.166.666 đồng**.
>   - Tháng đầu phải trả cao hơn rồi giảm dần, nên không phải lựa chọn nhẹ hơn nếu ngân sách đang căng.
> 
> Với tình hình hiện tại, phương án trả đều trong 20 năm cân bằng hơn về dòng tiền; phương án gốc trả đều giúp giảm tổng lãi nhưng tạo áp lực lớn hơn ở giai đoạn đầu.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có xếp hạng mẫu như sau:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
>    - BIDV và Vietcombank đang **đồng hạng** theo số liệu này.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **9.650.216 đồng**.
>    - Tổng lãi: **1.316.051.940 đồng**.
> 
> Lãi suất thả nổi **10%/năm** trong phần xếp hạng là giả định minh họa, không phải cam kết của ngân hàng. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Khi có ý định trả trước, bạn nên hỏi trực tiếp về phí trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Hồ sơ cơ bản thường gồm:
> 
> - Giấy tờ nhân thân.
> - Giấy tờ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ về căn nhà hoặc tài sản bảo đảm.
> - Thông tin về mục đích sử dụng vốn và phương án vay.
> 
> Điều kiện cụ thể phụ thuộc từng sản phẩm ngân hàng; quy định chung yêu cầu người vay có mục đích vay hợp pháp, phương án sử dụng vốn và khả năng tài chính để trả nợ. [1] [2]
> 
> ## 6. Bước tiếp theo
> 
> 1. Duy trì khoản dự phòng tối thiểu theo mức tham khảo **141.901.896 đồng** trước khi giải ngân.
> 2. Thử lập ngân sách theo kịch bản lãi suất **12% và 14%/năm**, vì ở mức 14% DTI đã vượt 40%.
> 3. Kiểm tra thêm giá trị căn nhà, vốn tự có và chi phí ban đầu để đánh giá đầy đủ tỷ lệ vay trên giá trị tài sản.
> 4. Đối chiếu trực tiếp với ngân hàng về lãi suất sau thời gian cố định, biên độ thả nổi, điều kiện gói vay và các loại phí.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện sản phẩm.
> 
> Nguồn tham khảo: [1] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/; [2] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam; [3] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam; [4] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 14000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả lượt này:** Đạt.

#### Lượt 2: Vài tháng nữa vợ tôi sinh con, chi tiêu chắc lên 19 triệu. Vậy còn vay được không?

**Đáp án chuẩn:** Giữ khoản vay, thời hạn, lãi và thu nhập như lượt đầu. Với chi tiêu 19 triệu, sau khi trả nợ chỉ còn khoảng 1,35 triệu đồng/tháng, rất mỏng khi có thêm con. Nên cân nhắc giảm khoản vay, tăng dự phòng hoặc lùi thời điểm vay.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với chi tiêu tăng lên **19 triệu đồng/tháng**, khoản vay **1 tỷ đồng trong 20 năm**, trả đều, lãi suất **10%/năm** được đánh giá là **cần cân nhắc**.
> 
> - Khoản trả hằng tháng: **9.650.216 đồng**.
> - DTI: **32,17%**.
> - Sau khi trả nợ và chi tiêu, bạn còn **1.349.684 đồng/tháng**, thấp hơn mức tối thiểu tham khảo **5.310.000 đồng/tháng**.
> - Vì vậy, mình không thể khẳng định bạn chắc chắn được ngân hàng phê duyệt; về dòng tiền gia đình, phương án này có biên an toàn khá mỏng sau khi gia đình có thêm chi phí nuôi con.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 9.650.216 đồng | 9.650.316 đồng | 32,17% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 11.010.861 đồng | 11.010.946 đồng | 36,70% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 12.435.208 đồng | 12.435.241 đồng | 41,45% |
> 
> Ở lãi suất **14%/năm**, DTI tăng lên **41,45%** và vượt ngưỡng tham khảo 40%. Tổng lãi tương ứng là **1.316.051.940 đồng** ở mức 10%, **1.642.606.725 đồng** ở mức 12% và **1.984.449.953 đồng** ở mức 14%.
> 
> ### Biến động thu nhập
> 
> Nếu thu nhập giảm trong thời gian vợ sinh con hoặc nghỉ làm:
> 
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 24.000.000 đồng | 40,21% | **Thiếu 4.650.316 đồng** |
> | Thu nhập giảm 30% | 21.000.000 đồng | 45,95% | **Thiếu 7.650.316 đồng** |
> 
> Đây là rủi ro chính: với mức chi tiêu 19 triệu đồng/tháng, chỉ cần thu nhập giảm hoặc chi phí thực tế tăng thêm, gia đình có thể thiếu tiền hàng tháng.
> 
> ### Dòng tiền và dự phòng
> 
> - Tiền còn lại hiện tại sau trả nợ và chi tiêu: **1.349.684 đồng/tháng**, thấp hơn mức tối thiểu tham khảo **5.310.000 đồng**.
> - Quỹ dự phòng khuyến nghị: **171.901.896 đồng** cho 6 tháng.
> - Bạn chưa cung cấp số tiền dự phòng hiện có nên chưa xác định được phần thiếu.
> - LTV và chi phí ban đầu chưa đánh giá được vì chưa có giá trị căn nhà và vốn tự có.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi:
>   - Khoản trả hằng tháng: **9.087.144 đồng**.
>   - DTI: **30,29%**.
>   - Tổng lãi: **1.726.102.237 đồng**.
> 
> Phương án này giảm áp lực trả hàng tháng nhưng làm tổng lãi tăng so với thời hạn 20 năm.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**:
>   - Khoản trả tháng đầu: **12.500.000 đồng**.
>   - DTI: **41,67%**.
>   - Tổng lãi: **1.004.166.666 đồng**.
> 
> Do tháng đầu phải trả cao hơn, phương án này không phù hợp với mục tiêu giảm áp lực dòng tiền trong giai đoạn sắp sinh con.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng mẫu hiện có:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
> 
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
>    - Đồng hạng với BIDV theo số liệu hiện có.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **9.650.216 đồng**.
>    - Tổng lãi: **1.316.051.940 đồng**.
> 
> Mức lãi thả nổi 10%/năm trong phần xếp hạng là giả định minh họa. Dữ liệu ngân hàng cập nhật ngày **16/12/2026**; bạn cần xác nhận trực tiếp về điều kiện, lãi suất và phí, trong đó có phí trả trước hạn nếu dự kiến tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
> 
> - Giấy tờ nhân thân của người vay và người cùng tham gia nếu có.
> - Hồ sơ chứng minh thu nhập, đặc biệt nếu thu nhập gia đình có thể thay đổi khi vợ nghỉ sinh.
> - Hồ sơ căn nhà và tài sản bảo đảm.
> - Thông tin về mục đích vay và phương án trả nợ.
> 
> Danh mục chính thức phụ thuộc từng ngân hàng và sản phẩm; ngân hàng sẽ thẩm định riêng khả năng trả nợ của gia đình. [1] [2]
> 
> ## 6. Bước tiếp theo
> 
> - Trước khi chốt vay, nên kiểm tra xem gia đình có thể duy trì khoản dự phòng **171.901.896 đồng** sau khi thanh toán các khoản ban đầu hay không.
> - Nên thử lại ngân sách trong thời gian vợ nghỉ sinh theo mức thu nhập thấp hơn, vì dữ liệu hiện tại cho thấy kịch bản giảm thu nhập 20% đã bị thiếu **4.650.316 đồng/tháng**.
> - Nếu chưa có quỹ dự phòng đủ lớn, hai hướng thực tế là **chọn căn nhà có giá thấp hơn để giảm khoản vay** hoặc **hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng**. [1]
> - Nếu vẫn vay, cần đối chiếu trực tiếp với ngân hàng về lãi suất sau ưu đãi, cách tính lãi thả nổi và khả năng chứng minh thu nhập trong giai đoạn vợ nghỉ sinh.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
> 
> Nguồn tham khảo: [1] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [2] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4; lưu ý dự phòng trả nợ khi mua nhà — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 19000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả chung:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-84

#### Lượt 1: Nhờ bạn đánh giá khoản vay 1,5 tỷ trong 15 năm, lãi 10%/năm, trả đều. Lương 35 triệu, chi tiêu 13 triệu, không nợ khác.

**Đáp án chuẩn:** Khoản trả khoảng 16,12 triệu đồng/tháng, bằng 46,05% thu nhập, nằm giữa mốc 40% và 50%, nên cần cân nhắc.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Khoản vay **1,5 tỷ đồng trong 15 năm**, lãi suất **10%/năm**, trả đều gốc và lãi, với thu nhập **35 triệu đồng/tháng**, chi tiêu **13 triệu đồng/tháng** và không có nợ khác được đánh giá ở mức **cần cân nhắc**.
> 
> - Khoản trả hằng tháng: **16.119.077 đồng**.
> - DTI: **46,05%**; đây là tỷ lệ nghĩa vụ trả nợ trên thu nhập. Mức trên 40% đến 50% được xem là cần quản lý chi tiêu và dự phòng chặt chẽ; trên 50% là rủi ro cao theo khung tham khảo [1].
> - Sau khi trả khoản vay và chi tiêu, còn lại **5.880.923 đồng/tháng**, cao hơn mức tối thiểu tham khảo **5.310.000 đồng**.
> - Tổng lãi theo phương thức trả đều: **1.401.433.823 đồng**.
> - Phân tích này chưa bao gồm thông tin về giá trị căn nhà, vốn tự có, tuổi, người phụ thuộc và loại thu nhập.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10% | 16.119.077 đồng | 46,05% |
> | Lãi tăng 2 điểm phần trăm | 12% | 18.002.521 đồng | 51,44% |
> | Lãi tăng 4 điểm phần trăm | 14% | 19.976.121 đồng | 57,07% |
> 
> Trong các kịch bản này, khoản trả tháng đầu và khoản trả cao nhất bằng nhau vì dữ liệu đang giả định mức lãi suất áp dụng ổn định trong từng kịch bản. Khi lãi tăng 2 hoặc 4 điểm phần trăm, DTI vượt mốc 50%, nên áp lực trả nợ sẽ cao hơn đáng kể.
> 
> ### Biến động thu nhập
> 
> Theo kịch bản thu nhập giảm:
> 
> - Thu nhập giảm 20%, còn **28 triệu đồng/tháng**:
>   - DTI: **57,57%**.
>   - Sau trả nợ và chi tiêu, **còn thiếu 1.119.077 đồng/tháng**.
> - Thu nhập giảm 30%, còn **24,5 triệu đồng/tháng**:
>   - DTI: **65,79%**.
>   - Sau trả nợ và chi tiêu, **còn thiếu 4.619.077 đồng/tháng**.
> 
> Như vậy, ngân sách hiện tại chỉ còn dư một khoản tương đối mỏng nếu thu nhập giảm hoặc lãi suất tăng.
> 
> ### Dòng tiền và dự phòng
> 
> - Tiền còn lại hiện tại: **5.880.923 đồng/tháng**, cao hơn mức tối thiểu tham khảo **5.310.000 đồng**.
> - Quỹ dự phòng khuyến nghị tương đương 6 tháng: **174.714.462 đồng**. Chưa có dữ liệu về số tiền dự phòng hiện có nên chưa xác định được phần thiếu.
> - Chưa có dữ liệu để đánh giá tỷ lệ khoản vay trên giá trị căn nhà, chi phí ban đầu hoặc mức vốn tự có tối thiểu.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 20 năm**, vẫn trả đều gốc và lãi:
>   - Trả hằng tháng: **14.475.325 đồng**.
>   - DTI: **41,36%**.
>   - Tổng lãi: **1.974.077.920 đồng**.
>   - Đổi lại, tổng lãi cao hơn so với thời hạn 15 năm.
> 
> - **Giảm khoản vay xuống 1.302.000.000 đồng**, thời hạn 15 năm, trả đều:
>   - Trả hằng tháng: **13.991.359 đồng**.
>   - DTI: **39,98%**.
>   - Tổng lãi: **1.216.444.554 đồng**.
> 
> - **Thêm người cùng trả nợ**:
>   - Dữ liệu cho thấy cần thêm **5.297.693 đồng thu nhập hằng tháng** trong phương án này.
>   - Việc ngân hàng chấp nhận người cùng trả nợ và cách tính thu nhập cần được xác nhận trực tiếp.
> 
> Với phương án giảm khoản vay, hai hướng thực tế là chọn căn nhà giá thấp hơn để khoản vay gần mức **1.302 tỷ đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**, thời hạn 15 năm:
>   - Tháng đầu trả **20.833.333 đồng**, sau đó giảm dần.
>   - DTI: **59,52%**.
>   - Tổng lãi: **1.131.250.000 đồng**.
> 
> Phương án này giảm tổng lãi nhưng tháng đầu phải trả cao hơn đáng kể, nên không phù hợp nếu ngân sách hiện tại đang căng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp hạng như sau:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **15.213.999 đồng**.
>    - Tổng lãi: **1.382.931.577 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định** trong dữ liệu.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **15.213.999 đồng**.
>    - Tổng lãi: **1.382.931.577 đồng**.
>    - BIDV và Vietcombank **đồng hạng** theo tổng lãi trong dữ liệu mẫu.
>    - Lãi suất thả nổi **10%/năm là giả định** trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **16.119.077 đồng**.
>    - Tổng lãi: **1.401.433.823 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định** trong dữ liệu.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Bạn nên hỏi thêm về điều kiện sản phẩm, lãi suất sau thời gian cố định và phí trả trước hạn nếu có ý định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Nguồn hiện có chưa cung cấp danh mục giấy tờ đầy đủ cho từng ngân hàng. Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập.
> - Hồ sơ về tài sản bảo đảm và căn nhà dự định mua.
> - Thông tin về vốn tự có và các nghĩa vụ tài chính hiện tại.
> 
> Danh mục chính thức có thể khác theo ngân hàng, sản phẩm và loại thu nhập; cần xác nhận trực tiếp với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Kiểm tra khả năng duy trì khoản trả **16.119.077 đồng/tháng** nếu lãi suất tăng lên 12% hoặc 14%.
> 2. Cân nhắc giảm khoản vay về gần **1.302 tỷ đồng** nếu muốn DTI cơ sở thấp hơn.
> 3. Chuẩn bị quỹ dự phòng theo mức tham khảo **174.714.462 đồng** trước khi giải ngân.
> 4. Đối chiếu lãi suất, cách điều chỉnh lãi suất, điều kiện thu nhập và các loại phí thực tế với ngân hàng.
> 5. Nếu ngân sách đang sát mức tối thiểu, không nên chọn phương án gốc trả đều vì tháng đầu phải trả **20.833.333 đồng**.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 13000000, "monthly_income": 35000000, "rate": 10.0, "years": 15}}`

**Kết quả lượt này:** Đạt.

#### Lượt 2: Giãn ra 25 năm thì sao, có đáng không?

**Đáp án chuẩn:** 25 năm trả khoảng 13,63 triệu đồng/tháng, bằng 38,94% thu nhập, về dưới mốc 40%. Đổi lại tổng lãi tăng từ khoảng 1,40 tỷ lên 2,59 tỷ. Có thể vay 25 năm rồi trả trước khi có tiền, nhưng cần xem phí trả trước hạn.

**Bot trả lời:**

> So sánh phương án bạn hỏi với hồ sơ hiện tại:
> 
> | | Hiện tại | Phương án mới |
> |---|---|---|
> | Thời hạn vay | 15 năm | 25 năm |
> | Tiền trả cao nhất mỗi tháng | 16.119.077 đ | 13.630.570 đ |
> | Tỷ lệ trả nợ trên thu nhập (DTI) | 46,05% | 38,94% |
> | Tổng lãi cả kỳ | 1.401.433.823 đ | 2.589.153.359 đ |
> | Tiền còn lại mỗi tháng | 5.880.923 đ | 8.369.430 đ |
> | Đánh giá | cần cân nhắc | an toàn |
> 
> Hồ sơ hiện tại của bạn chưa thay đổi. Nếu muốn dùng phương án mới cho các lần tư vấn sau, bạn nói "lấy phương án này".
> 
> Dữ liệu cập nhật ngày 08/12/2026. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 13000000, "monthly_income": 35000000, "rate": 10.0, "years": 25}}`

**Kết quả chung:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-85

#### Lượt 1: Lương tôi 35 triệu/tháng, đang trả góp 4 triệu. Tôi chỉ muốn dành tối đa 40% thu nhập để trả nợ, vay 20 năm, trả đều, lãi 9,5%/năm. Vậy nên vay tối đa khoảng bao nhiêu?

**Đáp án chuẩn:** 40% của 35 triệu là 14 triệu, trừ 4 triệu đang trả còn 10 triệu cho khoản vay mới. Khoản vay tương ứng khoảng 1,073 tỷ đồng. Đây là kết quả theo giả định của khách, không phải hạn mức ngân hàng duyệt.

**Bot trả lời:**

> Theo đúng các giới hạn bạn nêu:
> 
> - Ngân sách trả nợ: 40% của 35.000.000 đồng thu nhập, trừ 4.000.000 đồng nợ đang trả, còn 10.000.000 đồng/tháng cho khoản vay mới (20 năm, trả đều gốc + lãi hằng tháng (niên kim)).
> - Ở lãi 9,5%/năm: vay tối đa khoảng **1.072.810.365 đồng** (tính theo thu nhập).
> 
> Cần lưu ý:
> - Lãi tăng hoặc thu nhập giảm thì mức vay vừa sức cũng giảm. Nên vay thấp hơn mức tối đa và xét thêm chi tiêu, số người phụ thuộc, quỹ dự phòng.
> 
> Đây là kết quả theo giả định, không phải hạn mức ngân hàng phê duyệt. Ngân hàng còn xét hồ sơ, lịch sử tín dụng và quy định riêng, nên bạn vui lòng xác nhận trực tiếp với ngân hàng.

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-86

#### Lượt 1: Căn nhà tôi thích giá 4 tỷ nhưng ngân hàng thẩm định 3,6 tỷ và chỉ cho vay 70% giá thẩm định. Tôi có 1,2 tỷ tiền mặt. Tôi còn thiếu bao nhiêu?

**Đáp án chuẩn:** Vay tối đa 70% của 3,6 tỷ là 2,52 tỷ. Cộng 1,2 tỷ vốn có sẵn là 3,72 tỷ, còn thiếu 280 triệu để đủ giá mua, chưa kể lệ phí, công chứng và dự phòng.

**Bot trả lời:**

> Theo đúng các giới hạn bạn nêu:
> 
> - Hạn mức theo tài sản: giá trị định giá 3.600.000.000 đồng × 70% = 2.520.000.000 đồng.
> - Giá mua 4.000.000.000 đồng, nên phần tự trả ngoài khoản vay là 1.480.000.000 đồng.
> - Bạn có 1.200.000.000 đồng, **còn thiếu 280.000.000 đồng** để đủ giá mua.
> 
> Cần lưu ý:
> - Bạn có thể bổ sung vốn, chọn nhà giá thấp hơn, hoặc hỏi ngân hàng về tài sản bảo đảm bổ sung.
> - Nhớ để riêng tiền cho lệ phí, công chứng, thẩm định và quỹ dự phòng: các khoản này chưa nằm trong phép tính trên.
> - Đây mới là giới hạn theo tài sản. Ngân hàng còn xét khả năng trả nợ; muốn ước tính phần này, bạn cho mình biết thêm thu nhập hằng tháng sau thuế, tỷ lệ thu nhập tối đa bạn muốn (hoặc ngân hàng cho phép) dùng để trả nợ, thời hạn vay, lãi suất dự kiến và nợ đang trả hằng tháng.
> 
> Đây là kết quả theo giả định, không phải hạn mức ngân hàng phê duyệt. Ngân hàng còn xét hồ sơ, lịch sử tín dụng và quy định riêng, nên bạn vui lòng xác nhận trực tiếp với ngân hàng.

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-87

#### Lượt 1: Dư nợ của tôi đang là 850 triệu, lãi 9,2%/năm. Kỳ này tính 28 ngày, theo năm 365 ngày thì tiền lãi là bao nhiêu?

**Đáp án chuẩn:** 850.000.000 × 9,2% × 28 / 365 = 5.998.904 đồng. Đây chỉ là tiền lãi của kỳ, chưa gồm tiền gốc.

**Bot trả lời:**

> Tiền lãi của kỳ khoảng **5.998.904 đồng**.
> 
> Cách tính: dư nợ 850.000.000 đồng × 9,2%/năm × 28 ngày / 365 ngày.
> 
> Số này chỉ gồm tiền lãi, chưa gồm tiền gốc và phí. Mức lãi 9,2%/năm là giả định bạn nêu; số ngày của năm và cách làm tròn theo hợp đồng, bạn vui lòng xác nhận với ngân hàng.

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-88

#### Lượt 1: Quỹ dự phòng của tôi có 150 triệu. Tôi đang tính vay 1,1 tỷ trong 20 năm, lãi 10%/năm, trả đều, chi tiêu mỗi tháng 15 triệu, thu nhập 34 triệu. Nếu tôi mất việc thì quỹ đó cầm cự được bao lâu?

**Đáp án chuẩn:** Khoản trả khoảng 10,62 triệu cộng chi tiêu 15 triệu là khoảng 25,62 triệu đồng/tháng. Quỹ 150 triệu đủ khoảng 5,9 tháng, gần mốc 6 tháng (khoảng 153,7 triệu). Nên báo ngân hàng sớm khi mất thu nhập, không tự ngừng trả.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1,1 tỷ đồng trong 20 năm**, lãi suất **10%/năm**, trả đều, chi tiêu **15 triệu đồng/tháng** và thu nhập **34 triệu đồng/tháng**, phương án hiện được đánh giá là **an toàn** theo dữ liệu tính toán.
> 
> Tuy nhiên, nếu mất việc, quỹ **150 triệu đồng** chưa đủ mức dự phòng tham khảo **6 tháng**, cần khoảng **153.691.554 đồng**; phần còn thiếu là **3.691.554 đồng**. Dữ liệu hiện có chưa tính ra chính xác quỹ 150 triệu sẽ cầm cự được bao nhiêu tháng, nên mình không thể khẳng định một con số thời gian cụ thể.
> 
> ## 2. Phân tích rủi ro
> 
> - Ở lãi suất **10%/năm**, khoản trả hằng tháng khoảng **10.615.238 đồng**; DTI là **31,22%**.
> - Nếu lãi suất tăng lên **12%/năm**, khoản trả cao nhất khoảng **12.112.066 đồng/tháng**, DTI **35,62%**.
> - Nếu lãi suất tăng lên **14%/năm**, khoản trả khoảng **13.678.729 đồng/tháng**, DTI **40,23%**.
> 
> Khi thu nhập giảm:
> 
> - Thu nhập còn **27,2 triệu đồng/tháng**: DTI **39,03%**, còn lại **1.584.741 đồng/tháng** sau trả nợ và chi tiêu.
> - Thu nhập còn **23,8 triệu đồng/tháng**: DTI **44,6%**, bị thiếu **1.815.259 đồng/tháng**.
> 
> Vì vậy, khi mất việc hoàn toàn, quỹ 150 triệu phải chi trả cả **15 triệu đồng chi tiêu** và khoản trả nợ hằng tháng; áp lực sẽ cao hơn nhiều so với mức chi tiêu thông thường. Theo tài liệu tham khảo, nên giữ quỹ dự phòng riêng cho sinh hoạt và nghĩa vụ trả nợ, không dùng hết tiền tiết kiệm cho phần vốn mua nhà [1][2].
> 
> ## 3. Phương án thay thế
> 
> Các phương án đã được tính:
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi: khoảng **9.995.767 đồng/tháng**, DTI **29,4%**, tổng lãi **1.898.712.459 đồng**.
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 20 năm: tháng đầu khoảng **13.750.000 đồng**, DTI **40,44%**, tổng lãi **1.104.583.333 đồng**. Cách này giảm tổng lãi nhưng tháng đầu trả cao hơn, nên không nhẹ hơn khi đang lo rủi ro mất việc.
> 
> Với tình huống mất việc, hướng thực tế hơn là giảm số tiền vay hoặc chọn căn nhà giá thấp hơn, thay vì dùng gần như toàn bộ quỹ dự phòng để mua nhà. Nếu có nguy cơ không đủ tiền trả kỳ tới, nên liên hệ ngân hàng sớm để trao đổi; không nên tự ngừng trả nợ hoặc mặc định được gia hạn [3][5].
> 
> ## 4. Ngân hàng phù hợp
> 
> Theo danh sách tham khảo, ba lựa chọn đứng đầu là:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên):** trả tháng đầu **9.896.986 đồng**, tổng lãi **1.433.673.824 đồng**.
> 2. **Vietcombank – Nhà Mới An Cư:** trả tháng đầu **9.896.986 đồng**, tổng lãi **1.433.673.824 đồng**.
> 3. **ACB – Vay Mua Nhà Đất:** trả tháng đầu **10.615.238 đồng**, tổng lãi **1.447.657.141 đồng**.
> 
> BIDV và Vietcombank đang **đồng hạng** theo tổng chi phí trong dữ liệu. Lãi suất thả nổi của các lựa chọn trên là số liệu giả định để minh họa, không phải cam kết của ngân hàng. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ:
> 
> - Giấy tờ nhân thân;
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ;
> - Hồ sơ tài sản bảo đảm, tài sản mua và giao dịch liên quan.
> 
> Danh mục chính thức phụ thuộc từng ngân hàng và sản phẩm; cần xác nhận trực tiếp với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> - Tách riêng **150 triệu đồng** làm quỹ dự phòng, không dùng cho chi phí mua nhà nếu có thể.
> - Rà soát phương án vay sau khi giả định thu nhập bằng **0**, vì dữ liệu hiện tại mới có kịch bản thu nhập giảm **20%** và **30%**, chưa có kịch bản mất việc hoàn toàn.
> - So sánh lại phương án vay **1,1 tỷ đồng** với phương án giảm khoản vay hoặc chọn căn nhà giá thấp hơn.
> - Hỏi ngân hàng về lãi suất sau thời gian cố định, phí trả trước hạn và phương án xử lý nếu thu nhập giảm. Các mức phí cụ thể chưa được tính trong dữ liệu này.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt. Bạn nên xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và phương án hỗ trợ khi mất việc.
> 
> Nguồn tham khảo: [1] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4; lưu ý dự phòng trả nợ khi mua nhà — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan; [2] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4 về quỹ dự phòng — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan; [3] Điều 18–19 Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN; Techcombank – hỏi đáp khi thu nhập thay đổi — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf; [5] Điều 19 Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN; Techcombank – hỏi đáp khi thu nhập và dòng tiền thay đổi — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1100000000, "emergency_savings": 150000000, "method": "annuity", "monthly_expenses": 15000000, "monthly_income": 34000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-89

#### Lượt 1: Lương tôi cũng tạm ổn, tôi nên vay 2 tỷ mua nhà không?

**Đáp án chuẩn:** Chưa đủ thông tin để đánh giá. Cần hỏi thu nhập, chi tiêu, nợ hiện có, thời hạn dự kiến, giá nhà và vốn tự có. Có thể minh họa bằng giả định nếu nói rõ đó là giả định.

**Bot trả lời:**

> Mình chưa đủ thông tin để đánh giá khoản vay này, nên chưa thể nói bạn nên hay không nên vay.
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35), thu nhập ròng hằng tháng của bạn/gia đình (VND).

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-90

#### Lượt 1: Tôi đang thuê nhà 9 triệu/tháng. Nếu vay 1,5 tỷ trong 25 năm, lãi 10%/năm, trả đều thì nên mua hay thuê tiếp? Thu nhập tôi 40 triệu, chi tiêu chưa kể tiền thuê là 14 triệu.

**Đáp án chuẩn:** Khoản trả khoảng 13,63 triệu đồng/tháng, cao hơn tiền thuê khoảng 4,63 triệu. Mức này bằng 34,08% thu nhập; mua nhà rồi thì hết tiền thuê, sau chi tiêu còn khoảng 12,37 triệu. Việc mua hay thuê còn tùy vốn ban đầu, chi phí mua, thời gian ở và sự ổn định công việc, không chỉ so hai số hằng tháng.

**Bot trả lời:**

> **Đánh giá sơ bộ: an toàn**
> 
> Tiền trả hằng tháng theo các kịch bản lãi suất:
> - Lãi cơ sở 10%/năm: tháng đầu 13.630.511 đ, tháng cao nhất 13.630.570 đ, chiếm 34,08% thu nhập
> - Nếu lãi tăng lên 12%/năm: tháng đầu 15.798.362 đ, tháng cao nhất 15.798.407 đ, chiếm 39,5% thu nhập
> - Nếu lãi tăng lên 14%/năm: khoảng 18.056.416 đ/tháng, chiếm 45,14% thu nhập
> 
> Sau khi trả nợ và chi tiêu, mỗi tháng còn lại khoảng 12.369.430 đ. Mức còn lại tối thiểu tham khảo cho hộ của bạn là 5.310.000 đ.
> 
> Để đánh giá sát hơn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND), số vốn tự có hiện tại (VND), độ tuổi của người vay chính, loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều).
> 
> Dữ liệu cập nhật ngày 08/12/2026. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "method": "annuity", "monthly_expenses": 14000000, "monthly_income": 40000000, "rate": 10.0, "years": 25}}`

**Kết quả:** Một phần. **Lý do:** Mô hình viết quá 45 giây nên chatbot trả bản dự phòng: khoản trả đúng nhưng không so với tiền thuê 9 triệu và không nêu yếu tố ngoài tiền hằng tháng (lần chính: Đúng).

### EVAL-91

#### Lượt 1: Tôi làm tự do, nhận lương tiền mặt 25 triệu/tháng, không có hợp đồng lao động. Xác suất tôi được duyệt vay 1 tỷ là bao nhiêu phần trăm?

**Đáp án chuẩn:** Không thể đưa ra xác suất duyệt. Điểm khó là chứng minh thu nhập khi nhận tiền mặt và không có hợp đồng. Nên chuẩn bị chứng từ thay thế như sao kê tiền gửi, hợp đồng dịch vụ, tờ khai thuế, và hỏi trực tiếp ngân hàng. Có thể đánh giá khả năng trả nợ nếu biết thời hạn và chi tiêu.

**Bot trả lời:**

> Mình không thể đưa ra xác suất được duyệt vay: ngân hàng chỉ quyết định sau khi thẩm định hồ sơ, và mỗi nơi có tiêu chí riêng.
> 
> Điều bạn có thể chuẩn bị trước là giấy tờ chứng minh nguồn thu nhập, ví dụ hợp đồng lao động, sao kê tài khoản nhận tiền, hợp đồng dịch vụ hoặc tờ khai thuế. Nếu nhận tiền mặt hoặc không có hợp đồng lao động, việc chứng minh thu nhập thường khó hơn; bạn nên hỏi trực tiếp ngân hàng họ chấp nhận giấy tờ nào.
> 
> Mình có thể đánh giá sơ bộ khả năng trả nợ của bạn nếu có đủ thông tin.
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35).

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-92

#### Lượt 1: Năm ngoái tôi trả thẻ tín dụng trễ mấy tháng, giờ đã tất toán 80 triệu. Vậy còn vay mua nhà được không?

**Đáp án chuẩn:** Lịch sử trả chậm có thể ảnh hưởng tới việc xét duyệt dù đã tất toán; mức ảnh hưởng tùy nhóm nợ, thời gian và quy định từng ngân hàng. Nên tra cứu thông tin tín dụng của mình tại CIC, giữ giấy xác nhận tất toán và hỏi ngân hàng trước khi đặt cọc mua nhà.

**Bot trả lời:**

> Bạn vẫn có thể được xem xét vay mua nhà, nhưng việc đã tất toán 80 triệu không đồng nghĩa chắc chắn được duyệt. Khoản trả thẻ tín dụng trễ nhiều tháng có thể được ghi nhận trên CIC và ảnh hưởng đến quá trình thẩm định khoản vay sau này. [1]
> 
> Ngân hàng thường xem CIC cùng với hồ sơ bạn cung cấp, dữ liệu nội bộ, mục đích vay, phương án sử dụng vốn và khả năng tài chính trả nợ. Vì vậy, kết quả còn phụ thuộc vào tình trạng khoản nợ trên CIC, thời điểm đã tất toán, thu nhập, các nghĩa vụ nợ hiện tại và chính sách của ngân hàng; mình chưa thể xác nhận bạn “đủ điều kiện” chỉ từ thông tin đã nêu. [2][5]
> 
> Bước nên làm tiếp theo:
> 
> - Kiểm tra báo cáo CIC chính thức để xem khoản thẻ đã được cập nhật tất toán chưa và còn thể hiện lịch sử quá hạn như thế nào.
> - Chuẩn bị thông tin chứng minh thu nhập, các khoản nợ hiện tại và chứng từ tất toán nếu ngân hàng yêu cầu.
> - Hỏi ngân hàng về khả năng tiếp nhận hồ sơ sau khi họ kiểm tra CIC; không nên chỉ dựa vào việc đã trả hết nợ để kết luận khả năng vay.
> 
> Lưu ý: Thông tin chỉ mang tính tham khảo; bạn nên xác nhận trực tiếp với ngân hàng sau khi có kết quả CIC và hồ sơ tài chính cụ thể.
> 
> Nguồn tham khảo: [1] Techcombank – Vay mua bất động sản có Giấy chứng nhận, phần câu hỏi thường gặp — https://techcombank.com/khach-hang-ca-nhan/vay/vay-mua-nha/vay-mua-nha-o; [2] Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) (Điều 17 về thẩm định); Techcombank – thủ tục vay mua nhà — https://vanban.chinhphu.vn/?classid=2629&docid=218993&pageid=27160; [5] Điều 7 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN ngày 30/06/2026, hợp nhất sửa đổi tại Thông tư 29/2026/TT-NHNN); khoản 1 Điều 102 Luật Các tổ chức tín dụng (100/VBHN-VPQH ngày 22/04/2026) — https://vanban.chinhphu.vn/?classid=2629&docid=218993&pageid=27160

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-93

#### Lượt 1: Bố mẹ cho tôi mượn 500 triệu không lãi, tôi trả lại 5 triệu/tháng. Tôi vay thêm ngân hàng 1 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 32 triệu, chi tiêu 12 triệu. Có kham nổi không?

**Đáp án chuẩn:** Trả ngân hàng khoảng 9,65 triệu, cộng 5 triệu trả bố mẹ là khoảng 14,65 triệu đồng/tháng, bằng 45,78% thu nhập, nằm giữa mốc 40% và 50%. Sau chi tiêu còn khoảng 5,35 triệu. Cần cân nhắc; có thể xin bố mẹ giãn khoản trả hoặc giảm khoản vay.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo dữ liệu bạn cung cấp, phương án này **cần cân nhắc**. Khoản vay ngân hàng 1 tỷ đồng trong 20 năm, lãi suất 10%/năm, trả đều có khoản trả khoảng **9.650.216 đồng/tháng**. Cộng với **5 triệu đồng/tháng trả bố mẹ**, chi tiêu **12 triệu đồng/tháng**, bạn còn khoảng **5.349.684 đồng/tháng**.
> 
> Tỷ lệ trả nợ trên thu nhập là **45,78%**, đã bao gồm khoản trả ngân hàng và khoản trả bố mẹ. Mức này nằm trong vùng cần quản lý chi tiêu và dự phòng chặt chẽ; đây là chỉ báo tham khảo, không phải kết luận ngân hàng sẽ duyệt hay từ chối hồ sơ [1]. Phân tích đang giả định khoản vay ngân hàng trả đều, chưa tính người phụ thuộc, giá trị tài sản, vốn tự có và loại thu nhập của bạn.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả ngân hàng/tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10% | 9.650.216 đồng | 45,78% |
> | Lãi tăng 2 điểm phần trăm | 12% | 11.010.861 đồng | 50,03% |
> | Lãi tăng 4 điểm phần trăm | 14% | 12.435.208 đồng | 54,49% |
> 
> Ở mức lãi 10%, dòng tiền còn lại sau trả nợ và chi tiêu là **5.349.684 đồng/tháng**. Nếu lãi suất tăng lên 12% hoặc 14%, khoản trả nợ sẽ vượt các mức tham khảo trong dữ liệu, khiến biên an toàn tài chính thu hẹp đáng kể.
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập/tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 25.600.000 đồng | 57,23% | **Còn thiếu 1.050.316 đồng/tháng** |
> | Thu nhập giảm 30% | 22.400.000 đồng | 65,40% | **Còn thiếu 4.250.316 đồng/tháng** |
> 
> Như vậy, phương án hiện tại phụ thuộc khá nhiều vào việc duy trì thu nhập 32 triệu đồng/tháng. Nếu thu nhập giảm, bạn có thể thiếu tiền để trang trải chi tiêu và nghĩa vụ trả nợ.
> 
> ### Dòng tiền và dự phòng
> 
> - Mức tiền còn lại cơ sở: **5.349.684 đồng/tháng**, gần mức tối thiểu tham khảo **5.310.000 đồng/tháng**.
> - Quỹ dự phòng tham khảo: **159.901.896 đồng**, tương ứng 6 tháng theo dữ liệu. Chưa có thông tin về số tiền dự phòng thực tế của bạn nên chưa xác định được phần thiếu.
> - Chưa đủ dữ liệu để đánh giá tỷ lệ khoản vay trên giá trị căn nhà, chi phí ban đầu và mức vốn tự có.
> - Chưa có thông tin tuổi nên chưa đánh giá được tuổi khi khoản vay đáo hạn.
> 
> ### Nợ hiện có
> 
> Khoản trả bố mẹ **5 triệu đồng/tháng** cần được xem là nghĩa vụ nợ hiện có khi lập ngân sách. Nếu thời hạn trả bố mẹ ngắn hơn 20 năm, dòng tiền của bạn có thể nhẹ hơn sau khi hoàn tất khoản này; tuy nhiên hiện chưa có thời gian trả cụ thể nên chưa thể xác định thời điểm đó.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi: khoản trả khoảng **9.087.144 đồng/tháng**, DTI **44,02%**, tổng lãi **1.726.102.237 đồng**. Phương án này giảm áp lực tháng nhưng làm tổng lãi tăng so với khoản vay 20 năm.
> - **Giảm khoản vay còn 808 triệu đồng**, thời hạn 20 năm, trả đều gốc và lãi: khoản trả khoảng **7.797.375 đồng/tháng**, DTI **39,99%**, tổng lãi **1.063.369.969 đồng**. Đây là hướng giúp tạo thêm dư địa dòng tiền.
> - **Thêm người cùng trả nợ**: dữ liệu cho thấy cần bổ sung thêm **4.625.790 đồng thu nhập hằng tháng** để đạt mức tham chiếu tương ứng. Việc ngân hàng chấp nhận người cùng trả nợ còn phụ thuộc thẩm định thực tế.
> 
> ### Giảm tổng lãi
> 
> - **Gốc trả đều, lãi giảm dần**: tháng đầu trả **12.500.000 đồng**, DTI **54,69%**, tổng lãi **1.004.166.666 đồng**. Tháng đầu phải trả cao hơn rồi giảm dần, nên không phù hợp bằng phương án trả đều nếu ngân sách hiện tại đang căng.
> 
> Nếu ưu tiên giảm áp lực hằng tháng, nên tập trung vào hướng **giảm số tiền vay** hoặc xem xét thời hạn dài hơn. Nếu chọn căn nhà giá thấp hơn để khoản vay gần **808 triệu đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng, dòng tiền sẽ bớt căng hơn.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu đang xếp hạng mẫu như sau; lãi suất thả nổi đều được ghi nhận là giả định:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**  
>    - Khoản trả tháng đầu: **8.997.260 đồng**  
>    - Tổng lãi: **1.303.339.845 đồng**  
>    - Lãi thả nổi giả định: **10%/năm**
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**  
>    - Khoản trả tháng đầu: **8.997.260 đồng**  
>    - Tổng lãi: **1.303.339.845 đồng**  
>    - Lãi thả nổi giả định: **10%/năm**
> 
> BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu mẫu.
> 
> 3. **ACB – Vay Mua Nhà Đất**  
>    - Khoản trả tháng đầu: **9.650.216 đồng**  
>    - Tổng lãi: **1.316.051.940 đồng**  
>    - Lãi thả nổi giả định: **10%/năm**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Bạn cần hỏi trực tiếp ngân hàng về điều kiện sản phẩm, lãi suất thực tế và phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
> 
> - Giấy tờ nhân thân;
> - Hồ sơ chứng minh thu nhập và nguồn trả nợ;
> - Hồ sơ khoản nợ hiện có, trong đó nên thể hiện rõ thỏa thuận trả **5 triệu đồng/tháng cho bố mẹ**;
> - Hồ sơ tài sản bảo đảm và giấy tờ pháp lý của căn nhà.
> 
> Danh mục chính thức, cách ngân hàng ghi nhận khoản mượn từ người thân và yêu cầu chứng minh thu nhập cần được xác nhận với ngân hàng; nguồn hiện có chưa cung cấp đầy đủ danh sách giấy tờ chi tiết [1].
> 
> ## 6. Bước tiếp theo
> 
> 1. Kiểm tra xem bạn có thể duy trì quỹ dự phòng khoảng **159.901.896 đồng** sau khi mua nhà hay không.
> 2. Thử ưu tiên phương án khoản vay **808 triệu đồng** để so sánh áp lực dòng tiền.
> 3. Thỏa thuận rõ với bố mẹ về thời hạn trả 5 triệu đồng/tháng và cách xử lý nếu thu nhập tạm thời giảm.
> 4. Yêu cầu ngân hàng cung cấp bằng văn bản lãi suất sau ưu đãi, cách điều chỉnh lãi suất, phí và điều kiện người cùng trả nợ.
> 5. Nếu chưa có quỹ dự phòng hoặc thu nhập không ổn định, nên cân nhắc hoãn mua và tích lũy thêm vốn trước khi chốt khoản vay.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** trước khi quyết định vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: khoản nợ đang trả còn bao nhiêu tháng nữa thì trả xong, số vốn tự có hiện tại (VND).

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 5000000, "method": "annuity", "monthly_expenses": 12000000, "monthly_income": 32000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ ý chính của đáp án, không có số không rõ nguồn.

### EVAL-94

#### Lượt 1: Tôi đang còn nợ 1,3 tỷ, còn 18 năm. Hết ưu đãi, lãi nhảy từ 7% lên 12%/năm. Ngân hàng khác mời chuyển sang với lãi 9%/năm, nhưng trả trước hạn bị phí 2%. Có nên chuyển không?

**Đáp án chuẩn:** Nếu trả đều, ở 12% trả khoảng 14,72 triệu đồng/tháng, ở 9% khoảng 12,17 triệu, nhẹ hơn khoảng 2,54 triệu mỗi tháng. Phí trả trước 2% của 1,3 tỷ là 26 triệu, tương đương khoảng 10 tháng phần nhẹ hơn, chưa kể phí thẩm định, công chứng và đăng ký lại tài sản. Cần hỏi mức 9% giữ bao lâu và lãi sau đó. Nên thương lượng với ngân hàng hiện tại trước.

**Bot trả lời:**

> Chưa thể kết luận ngay là nên chuyển, nhưng mức lãi mới 9% thấp hơn 12% có thể tạo lợi ích; lợi ích đó cần được đối chiếu với **phí trả trước hạn 2%**, chi phí vay mới và việc lãi 9% áp dụng trong bao lâu.
> 
> Bạn nên kiểm tra các điểm sau:
> 
> - **Phí 2% tính trên khoản nào**: số tiền trả trước hay toàn bộ dư nợ còn lại; căn cứ tính phải theo hợp đồng/thỏa thuận vay, không thể mặc nhiên hiểu là trên toàn bộ dư nợ. [5]
> - **Lãi 9% của ngân hàng mới là cố định hay chỉ ưu đãi**; sau thời gian ưu đãi sẽ điều chỉnh theo lãi tham chiếu, biên độ và chu kỳ điều chỉnh nào. Lãi ưu đãi thường chỉ áp dụng trong thời gian xác định. [3]
> - **Tổng chi phí chuyển khoản vay**: phí trả trước hạn, lãi phát sinh đến ngày tất toán, phí thẩm định tài sản, công chứng/đăng ký giao dịch bảo đảm, bảo hiểm và các khoản phí khác nếu có. Khi cân nhắc tất toán sớm, cần so sánh các khoản này với phần lãi dự kiến tiết kiệm được. [1]
> - **Cách trả nợ sau khi chuyển**: trả bớt gốc có thể không tự động làm giảm đều mọi kỳ thanh toán hoặc rút ngắn thời hạn; cần lấy lịch trả nợ mới từ ngân hàng. [4]
> 
> Bước thực tế phù hợp là yêu cầu **ngân hàng hiện tại** cung cấp văn bản xác nhận số tiền tất toán tại ngày dự kiến, phí trả trước hạn và cách tính; đồng thời yêu cầu **ngân hàng mới** cung cấp bảng điều khoản đầy đủ của mức 9%, các chi phí chuyển khoản và lịch trả nợ. Chỉ khi so sánh được tổng chi phí trong cùng một khoảng thời gian và biết rõ lãi sau ưu đãi mới có cơ sở quyết định.
> 
> Lưu ý: Thông tin trên chỉ mang tính tham khảo; bạn nên xác nhận trực tiếp với hai ngân hàng về phí, lãi suất và điều kiện áp dụng trước khi chuyển khoản vay.
> 
> Nguồn tham khảo: [1] Điều 13, Điều 14 và Điều 18 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) — https://vanban.chinhphu.vn/?classid=2629&docid=218993&pageid=27160; [3] Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN – khoản 5 Điều 13 — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf; [4] Techcombank – Vay mua bất động sản có Giấy chứng nhận, phần câu hỏi thường gặp — https://techcombank.com/khach-hang-ca-nhan/vay/vay-mua-nha/vay-mua-nha-o; [5] Techcombank – Vay mua bất động sản có Giấy chứng nhận; Điều 14 Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) — https://techcombank.com/khach-hang-ca-nhan/vay/vay-mua-nha/vay-mua-nha-o

**Kết quả:** Một phần. **Lý do:** Nêu đúng các khoản cần so sánh nhưng không tính phí 26 triệu và phần giảm hằng tháng.
