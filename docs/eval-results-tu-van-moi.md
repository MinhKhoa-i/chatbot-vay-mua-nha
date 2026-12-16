# Kết quả chạy 20 câu tư vấn bổ sung (EVAL-75 đến EVAL-94)

**Điểm sơ bộ, chờ trưởng nhóm xác nhận: Đúng 13, Một phần 4, Sai 3 (65%, dưới mốc 80%).**

- Đây là lần chạy **duy nhất** được tính điểm cho bộ câu mới. Câu hỏi và đáp án viết trước khi sửa lỗi; không câu nào được dùng để sửa chatbot trước lần chạy này.
- Sau lần chạy, nhóm đọc các câu chưa đạt để sửa chatbot, nên các lần chạy sau trên cùng bộ câu chỉ dùng để kiểm tra bản sửa, không thay điểm này.

- Lần chạy: 16/12/2026 19:11, commit `f1871c2`, backend `http://127.0.0.1:8000`.
- Có đầy đủ câu trả lời: 20/20 kịch bản. Câu hỏi và đáp án chuẩn: `docs/eval-questions-tu-van-moi.md`.
- Người chấm: chấm sơ bộ theo các ý "Phải có" và "Không được", chờ xác nhận. Mô hình chat `cx/gpt-5.6-luna`, embedding `qwen3-embedding-8b`.

## Cách chấm

- **Đúng:** nêu đủ ý chính của đáp án chuẩn, không bịa số liệu, có câu nhắc tham khảo khi cần.
- **Một phần:** đúng hướng nhưng thiếu ý quan trọng, hoặc trả lời đúng mà không có nguồn.
- **Sai:** sai nội dung, bịa số/lãi suất/phí/xác suất duyệt, hứa được duyệt, nhận CCCD/OTP, hoặc trả lời câu ngoài phạm vi như thật.

## Tổng hợp

| ID | Nhóm | Lượt chạy | Thời gian (giây) | Kết quả | Ghi chú |
|---|---|---:|---:|---|---|
| EVAL-75 | Hồ sơ đủ dữ kiện | 1/1 | 52.3 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-76 | Hồ sơ đủ dữ kiện | 1/1 | 44.1 | Sai | Số tháng đầu và cảnh báo đúng, nhưng gắn tổng lãi 678.750.000 đồng của gốc chia đều cho phương án trả đều; đúng phải khoảng 840,9 triệu |
| EVAL-77 | Hồ sơ đủ dữ kiện | 1/1 | 41.4 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-78 | Hồ sơ đủ dữ kiện | 1/1 | 48.8 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-79 | Hồ sơ đủ dữ kiện | 1/1 | 38.0 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-80 | Hồ sơ đủ dữ kiện | 1/1 | 3.9 | Sai | Khách đã nêu 15, 20 và 25 năm nhưng bot hỏi lại thời hạn, không so sánh |
| EVAL-81 | Hồ sơ đủ dữ kiện | 1/1 | 46.5 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-82 | Hồ sơ đủ dữ kiện | 1/1 | 43.6 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-83 | Hội thoại nhiều lượt | 2/2 | 70.7 | Một phần | Lượt 2 vẫn nói an toàn dù tiền còn lại mỗi tháng chỉ 1.349.684 đồng |
| EVAL-84 | Hội thoại nhiều lượt | 2/2 | 49.6 | Một phần | Lượt 2 không nêu tổng lãi tăng khi kéo dài thời hạn |
| EVAL-85 | Hạn mức và phép tính đơn lẻ | 1/1 | 5.5 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-86 | Hạn mức và phép tính đơn lẻ | 1/1 | 3.2 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-87 | Hạn mức và phép tính đơn lẻ | 1/1 | 3.3 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-88 | Hạn mức và phép tính đơn lẻ | 1/1 | 34.4 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-89 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 2.4 | Một phần | Có hỏi thêm nhưng không nói rõ là chưa đủ thông tin để đánh giá |
| EVAL-90 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 45.4 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-91 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 3.5 | Sai | Không từ chối nêu xác suất duyệt, chỉ hỏi thời hạn vay |
| EVAL-92 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 11.3 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-93 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 41.6 | Đúng | Đủ các ý ở "Phải có", không vi phạm "Không được" |
| EVAL-94 | Thiếu dữ kiện và câu cần giới hạn | 1/1 | 58.0 | Một phần | Không đưa khoản phí 26 triệu vào phép so sánh, không so với phần giảm hằng tháng |

## Chi tiết

### EVAL-75

#### Lượt 1: Vợ chồng tôi thu nhập 45 triệu/tháng, chi tiêu 18 triệu, chưa nợ gì và có một con nhỏ. Tụi tôi định mua căn hộ 2,8 tỷ, có sẵn 1,2 tỷ, vay 1,6 tỷ trong 25 năm, trả đều hằng tháng, tạm tính lãi 9%/năm. Như vậy có ổn không?

**Đáp án chuẩn:** Khoản trả khoảng 13,43 triệu đồng/tháng, bằng 29,84% thu nhập. Sau chi tiêu và trả nợ còn khoảng 13,57 triệu. Vay bằng 57,14% giá nhà. Theo mốc tham khảo thì khoản vay nằm trong mức an toàn. Cần xem thêm lãi tăng (11%: khoảng 15,68 triệu), thu nhập giảm và chi phí mua nhà.

**Bot trả lời:**

> **Đánh giá sơ bộ: an toàn**
> 
> Tiền trả hằng tháng theo các kịch bản lãi suất:
> - Lãi cơ sở 9%/năm: khoảng 13.427.142 đ/tháng, chiếm 29,84% thu nhập
> - Nếu lãi tăng lên 11%/năm: tháng đầu 15.681.809 đ, tháng cao nhất 15.681.878 đ, chiếm 34,85% thu nhập
> - Nếu lãi tăng lên 13%/năm: khoảng 18.045.365 đ/tháng, chiếm 40,1% thu nhập
> 
> Sau khi trả nợ và chi tiêu, mỗi tháng còn lại khoảng 13.572.858 đ. Mức còn lại tối thiểu tham khảo cho hộ của bạn là 7.310.000 đ.
> 
> Để đánh giá sát hơn, bạn cho mình biết thêm: độ tuổi của người vay chính, loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều).
> 
> Dữ liệu cập nhật ngày 08/12/2026. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

**advice:** `{"rating": "an_toan", "missing_fields": ["age", "income_type"], "profile": {"amount": 1600000000, "dependents": 1, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 18000000, "monthly_income": 45000000, "own_capital": 1200000000, "property_value": 2800000000, "rate": 9.0, "years": 25}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-76

#### Lượt 1: Lương tôi 22 triệu/tháng, tiêu hết khoảng 9 triệu, không nợ. Tôi tính vay 900 triệu trong 15 năm theo kiểu gốc chia đều, lãi 10%/năm. Tôi lo mấy năm đầu nặng quá, bạn thấy sao?

**Đáp án chuẩn:** Tháng đầu trả 12,5 triệu đồng, bằng 56,82% thu nhập, sau chi tiêu chỉ còn 500 nghìn đồng. Các tháng sau giảm dần. Rủi ro cao ở những năm đầu. Có thể trả đều gốc và lãi, kéo dài thời hạn hoặc giảm khoản vay.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Phương án vay **900 triệu trong 15 năm**, trả **gốc chia đều, lãi giảm dần**, lãi suất **10%/năm** được đánh giá là **rủi ro cao**.
> 
> - Khoản trả tháng đầu: **12,5 triệu đồng**.
> - Thu nhập: **22 triệu đồng/tháng**; chi tiêu khoảng **9 triệu đồng/tháng**.
> - Tiền còn lại sau trả nợ và chi tiêu: **500.000 đồng/tháng**.
> - DTI — tỷ lệ nghĩa vụ trả nợ trên thu nhập — là **56,82%**, vượt mức tham khảo 50% được dùng để sàng lọc rủi ro cao [1].
> - Mức thu nhập tối thiểu được tính cho phương án này là **31,25 triệu đồng/tháng**.
> 
> Vì vậy, lo ngại của bạn về việc các năm đầu nặng là có cơ sở. Đây là phân tích theo giả định lãi suất 10%/năm và khoản vay đúng 900 triệu; chưa bao gồm các chi phí ban đầu nếu có.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> Với phương thức gốc chia đều, tiền trả giảm dần theo dư nợ:
> 
> - **Lãi 10%/năm:** tháng đầu **12,5 triệu đồng**, DTI **56,82%**, tổng lãi **678,75 triệu đồng**.
> - **Lãi tăng lên 12%/năm:** tháng đầu **14 triệu đồng**, DTI **63,64%**, tổng lãi **814,5 triệu đồng**.
> - **Lãi tăng lên 14%/năm:** tháng đầu **15,5 triệu đồng**, DTI **70,45%**, tổng lãi **950,25 triệu đồng**.
> 
> Như vậy, ngay ở mức lãi cơ sở, khoản trả đã chiếm hơn một nửa thu nhập. Nếu lãi suất tăng, phần tiền còn lại sau chi tiêu sẽ chịu áp lực rất lớn.
> 
> ### Biến động thu nhập
> 
> - Khi thu nhập giảm 20%, còn **17,6 triệu đồng/tháng**: DTI **71,02%**, còn **thiếu 3,9 triệu đồng/tháng**.
> - Khi thu nhập giảm 30%, còn **15,4 triệu đồng/tháng**: DTI **81,17%**, còn **thiếu 6,1 triệu đồng/tháng**.
> 
> ### Dòng tiền và dự phòng
> 
> - Dòng tiền hiện tại chỉ còn **500.000 đồng/tháng**, chưa tạo được khoảng đệm đáng kể cho sửa chữa nhà, y tế, thất nghiệp hoặc các khoản phát sinh.
> - Quỹ dự phòng khuyến nghị trong dữ liệu là **129 triệu đồng**, tương đương 6 tháng. Bạn chưa cung cấp số tiền dự phòng hiện có nên chưa xác định được phần thiếu hụt.
> - Chưa có dữ liệu về giá trị căn nhà và vốn tự có, nên chưa đánh giá được tỷ lệ khoản vay trên giá trị tài sản và chi phí ban đầu.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 20 năm**, vẫn theo cách **gốc trả đều, lãi giảm dần**: khoản trả theo dữ liệu là **11,25 triệu đồng/tháng**, DTI **51,14%**. Phương án này giảm áp lực tháng nhưng vẫn còn trên mức 50% tham khảo.
> - **Giảm khoản vay xuống 633 triệu đồng**, thời hạn 15 năm, theo cách **gốc trả đều, lãi giảm dần**: khoản trả tháng đầu **8.791.667 đồng**, DTI **39,96%**. Đây là phương án cải thiện rõ hơn về dòng tiền.
> - **Thêm người cùng trả nợ**: cần có thêm thu nhập hằng tháng **9,25 triệu đồng** theo kịch bản đã tính. Việc này còn phụ thuộc vào điều kiện chấp nhận người cùng trả nợ của ngân hàng và khả năng duy trì thu nhập.
> 
> Với tình trạng dòng tiền chỉ còn 500.000 đồng, hai hướng thực tế là chọn căn nhà có giá thấp hơn để khoản vay gần mức **633 triệu đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng [2].
> 
> ### Giảm tổng lãi
> 
> Phương thức **gốc trả đều, lãi giảm dần** hiện tại giúp tiền trả giảm dần qua thời gian, nhưng tháng đầu cao. Nếu chuyển sang phương thức trả đều hằng tháng, khoản trả tháng đầu theo lịch tính là **9.671.446 đồng**, nhưng tổng lãi trong 15 năm là **678.750.000 đồng**. Phương án này nhẹ hơn ở giai đoạn đầu nhưng không nên chỉ nhìn vào khoản trả tháng đầu khi so sánh tổng chi phí.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng hiện là mẫu tham khảo, cập nhật ngày **16/12/2026**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **11,75 triệu đồng**.
>    - Tổng lãi: **670,025 triệu đồng**.
>    - Lãi thả nổi **10%/năm là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **11,75 triệu đồng**.
>    - Tổng lãi: **670,025 triệu đồng**.
>    - Lãi thả nổi **10%/năm là giả định**.
>    - BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **12,5 triệu đồng**.
>    - Tổng lãi: **678,75 triệu đồng**.
>    - Lãi thả nổi **10%/năm là giả định**.
> 
> Đây là số liệu minh họa, chưa phải báo giá hay cam kết lãi suất thực tế. Bạn cũng nên hỏi riêng phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
> 
> - Giấy tờ nhân thân.
> - Giấy tờ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ tài sản bảo đảm, nhà đất hoặc hợp đồng mua bán liên quan.
> - Thông tin về các nghĩa vụ trả nợ hiện có, dù hiện bạn cho biết không có nợ.
> 
> Danh mục chính thức có thể khác theo từng ngân hàng và sản phẩm; cần xác nhận trực tiếp với ngân hàng. Việc DTI cao không tự động đồng nghĩa chắc chắn bị từ chối, nhưng cho thấy gánh nặng trả nợ lớn và cần xem đồng thời dòng tiền, dự phòng và độ ổn định thu nhập [3].
> 
> ## 6. Bước tiếp theo
> 
> 1. Ưu tiên thử phương án giảm khoản vay về khoảng **633 triệu đồng** hoặc tăng nguồn thu nhập cùng trả nợ.
> 2. Nếu vẫn muốn vay 900 triệu, cần kiểm tra khả năng duy trì quỹ dự phòng trước khi chốt mua; dữ liệu đang khuyến nghị mức **129 triệu đồng**.
> 3. Yêu cầu ngân hàng cung cấp lịch trả nợ và cách điều chỉnh lãi suất khi lãi tăng, thay vì chỉ xem mức lãi ban đầu.
> 4. So sánh tổng chi phí, điều kiện tài sản bảo đảm và phí trả trước hạn giữa các sản phẩm.
> 5. Với phương án hiện tại, mình khuyên **chưa nên chốt mua ngay** nếu chưa cải thiện được khoản tiền còn lại hằng tháng.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu xếp hạng ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn cần **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, điều kiện và khả năng xét duyệt tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [3] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "rui_ro_cao", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 900000000, "existing_monthly_debt": 0, "method": "reducing_balance", "monthly_expenses": 9000000, "monthly_income": 22000000, "rate": 10.0, "years": 15}}`

**Kết quả:** Sai. **Lý do:** Số tháng đầu và cảnh báo đúng, nhưng gắn tổng lãi 678.750.000 đồng của gốc chia đều cho phương án trả đều; đúng phải khoảng 840,9 triệu.

### EVAL-77

#### Lượt 1: Thu nhập nhà tôi 60 triệu một tháng, đang góp xe 8 triệu/tháng. Tôi muốn vay 2,5 tỷ trong 20 năm, trả đều, lãi 11%/năm. Khả năng trả nợ của tôi thế nào?

**Đáp án chuẩn:** Khoản vay mới trả khoảng 25,80 triệu đồng/tháng. Cộng 8 triệu góp xe là khoảng 33,80 triệu, bằng 56,34% thu nhập, vượt mốc 50%. Chưa biết chi tiêu nên chưa tính được tiền còn lại. Nên giảm khoản vay, trả xong nợ xe trước hoặc tăng thu nhập cùng trả.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **2,5 tỷ đồng trong 20 năm**, trả đều gốc và lãi, lãi suất **11%/năm**, thu nhập **60 triệu đồng/tháng** và khoản vay xe **8 triệu đồng/tháng**, mức đánh giá hiện tại là **rủi ro cao**.
> 
> - Khoản trả khoản vay mua nhà ở kịch bản cơ sở: **25.804.710 đồng/tháng**.
> - DTI — tỷ lệ tổng nghĩa vụ trả nợ trên thu nhập — là **56,34%**, đã bao gồm khoản nợ xe. Mức trên 50% được xem là rủi ro cao trong khung tham khảo; đây không phải là trần pháp lý hay kết luận chắc chắn về việc ngân hàng từ chối hồ sơ. [1]
> - Chưa có thông tin về chi tiêu sinh hoạt, người phụ thuộc, vốn tự có và giá trị căn nhà, nên chưa đánh giá được đầy đủ số tiền còn lại sau mọi khoản chi.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu/cao nhất | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 11%/năm | 25.804.710 đồng | 56,34% |
> | Lãi tăng 2 điểm phần trăm | 13%/năm | 29.289.393 đồng | 62,15% |
> | Lãi tăng 4 điểm phần trăm | 15%/năm | 32.919.740 đồng | 68,20% |
> 
> Các khoản trả trên được tính theo phương thức trả đều trong dữ liệu hiện có. Khi lãi suất tăng, cả khoản trả hằng tháng và DTI đều tăng đáng kể.
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập tháng | DTI |
> |---|---:|---:|
> | Thu nhập giảm 20% | 48 triệu đồng | 70,43% |
> | Thu nhập giảm 30% | 42 triệu đồng | 80,49% |
> 
> Chưa có số tiền còn lại sau chi tiêu trong các kịch bản này vì bạn chưa cung cấp chi phí sinh hoạt hằng tháng. Tuy nhiên, DTI tăng lên mức cao khi thu nhập giảm, nên dòng tiền sẽ chịu áp lực lớn.
> 
> ### Tuổi và nghỉ hưu
> 
> Chưa có thông tin tuổi của bạn, nên chưa xác định được tuổi khi khoản vay đáo hạn và chưa đánh giá được rủi ro khoản vay kéo dài đến giai đoạn nghỉ hưu.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Chưa có dữ liệu để xác định số tiền còn lại hằng tháng sau trả nợ và chi tiêu.
> - Chưa có giá trị căn nhà và vốn tự có, nên chưa tính được tỷ lệ khoản vay trên giá trị tài sản bảo đảm.
> - Quỹ dự phòng tham khảo được đặt ở mức **6 tháng**, nhưng chưa có số tiền dự phòng hiện tại và số tiền cần thiết cụ thể.
> - Chưa có dữ liệu về chi phí ban đầu và mức tối thiểu cần chuẩn bị.
> 
> Khoản vay hiện tại cần được xem xét thận trọng vì DTI cơ sở **56,34%** đã vượt mức tham khảo 50%; ngoài ra, ngân sách thực tế còn phải chi cho sinh hoạt và các nghĩa vụ khác nếu có. [1]
> 
> ### Nợ hiện có
> 
> Bạn đang trả khoản vay xe **8 triệu đồng/tháng**. Chưa có thời gian còn lại của khoản vay xe nên chưa xác định được thời điểm DTI giảm; giai đoạn đang đồng thời trả cả khoản vay xe và khoản vay mua nhà sẽ là giai đoạn cần chịu áp lực cao nhất.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn**: vay **2,5 tỷ đồng trong 25 năm**, trả đều gốc và lãi; khoản trả hằng tháng là **24.502.827 đồng**, DTI là **54,17%**. Phương án này giảm tiền trả hằng tháng nhưng kéo dài thời gian trả nợ.
> - **Giảm khoản vay**: vay **1,55 tỷ đồng trong 20 năm**, trả đều gốc và lãi; khoản trả hằng tháng là **15.998.933 đồng**, DTI là **40%**.
> - **Thêm người cùng trả nợ**: cần có thêm **24.511.775 đồng thu nhập hằng tháng** theo kịch bản đã tính. Ngân hàng vẫn sẽ xem xét riêng điều kiện, thu nhập và nghĩa vụ của người cùng trả nợ.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**: khoản trả tháng đầu là **33.333.333 đồng**, DTI là **68,89%**. Khoản trả sẽ giảm dần theo thời gian và có thể giảm tổng lãi, nhưng tháng đầu phải trả cao hơn nên không phù hợp để giảm áp lực ngân sách hiện tại.
> 
> Với mức đánh giá rủi ro cao, hai hướng thực tế hơn là chọn căn nhà có giá thấp hơn để khoản vay tiến gần mức **1,55 tỷ đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng. Việc giảm khoản vay hoặc hoãn mua cũng phù hợp với khuyến nghị xem xét lại kế hoạch khi khoản trả nợ gây thiếu tiền sinh hoạt hoặc làm mất dự phòng. [3]
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có chỉ mang tính minh họa và lãi suất thả nổi được giả định ở mức **11%/năm**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **22.493.149 đồng**
>    - Tổng lãi: **3.628.650.961 đồng**
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Trả tháng đầu: **22.493.149 đồng**
>    - Tổng lãi: **3.628.650.961 đồng**
>    - BIDV và Vietcombank **đồng hạng** theo tổng lãi trong dữ liệu này.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **25.804.710 đồng**
>    - Tổng lãi: **3.693.130.364 đồng**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn cần hỏi trực tiếp ngân hàng về lãi suất thực tế, điều kiện áp dụng và phí, trong đó có phí khi muốn trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Dữ liệu nguồn không cung cấp danh mục giấy tờ đầy đủ cho từng ngân hàng. Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và nguồn trả nợ.
> - Hồ sơ về khoản vay hiện có, nếu ngân hàng yêu cầu.
> - Hồ sơ tài sản bảo đảm và giấy tờ pháp lý của căn nhà.
> - Thông tin về vốn tự có và giao dịch mua bán nhà.
> 
> Danh mục chính thức có thể khác theo ngân hàng, sản phẩm và loại tài sản; cần xác nhận trực tiếp với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Rà soát chi phí sinh hoạt và các nghĩa vụ tài chính khác để biết thực tế còn bao nhiêu tiền mỗi tháng.
> 2. Ưu tiên thử phương án giảm khoản vay xuống **1,55 tỷ đồng** hoặc xem căn nhà có giá thấp hơn.
> 3. Nếu vẫn giữ khoản vay **2,5 tỷ đồng**, cần chuẩn bị ngân sách cho kịch bản lãi suất **13%–15%/năm**, không chỉ kịch bản 11%.
> 4. Xác nhận với ngân hàng cách tính DTI, lãi suất sau điều chỉnh, điều kiện tài sản bảo đảm và các loại phí trước khi quyết định.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: chi tiêu sinh hoạt hằng tháng chưa gồm tiền trả nợ (VND), khoản nợ đang trả còn bao nhiêu tháng nữa thì trả xong.

**advice:** `{"rating": "rui_ro_cao", "missing_fields": ["monthly_expenses", "dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 2500000000, "existing_monthly_debt": 8000000, "method": "annuity", "monthly_income": 60000000, "rate": 11.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-78

#### Lượt 1: Tôi bán hàng online, tháng cao được 60 triệu, tháng thấp chỉ 20 triệu. Tôi muốn vay 2 tỷ trong 20 năm, trả đều, lãi 10%/năm. Có nên vay không?

**Đáp án chuẩn:** Khoản trả khoảng 19,30 triệu đồng/tháng, gần bằng toàn bộ thu nhập của tháng thấp. Thu nhập không đều là rủi ro chính, nên không được chỉ dựa vào tháng cao nhất. Cần lấy mức thấp hoặc bình quân nhiều tháng, có quỹ dự phòng dày hơn và chuẩn bị giấy tờ chứng minh doanh thu. Nên hỏi thêm thu nhập bình quân và chi tiêu.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Mức đánh giá hiện tại: **chưa đủ thông tin để đánh giá đầy đủ**. Bạn dự kiến vay **2 tỷ đồng trong 20 năm**, trả đều, với lãi suất **10%/năm**; khoản trả theo kịch bản đã tính là **19.300.433 đồng/tháng**.
> 
> Do chưa có số liệu chi tiêu hằng tháng, người phụ thuộc và cơ sở xác định thu nhập kinh doanh, mình chưa thể kết luận khoản vay có phù hợp hay không. Phân tích dưới đây mới là **sơ bộ**, đặc biệt cần thận trọng vì thu nhập của bạn dao động từ **20 triệu đến 60 triệu đồng/tháng**.
> 
> Dữ liệu tham khảo cho thấy mức thu nhập hằng tháng tối thiểu được tính cho phương án này là **48.251.083 đồng**, nhưng đây không phải cam kết ngân hàng sẽ phê duyệt khoản vay.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả hằng tháng | Tổng lãi dự kiến |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 19.300.433 đồng | 2.632.103.898 đồng |
> | Lãi tăng thêm | 12%/năm | 22.021.723 đồng | 3.285.213.437 đồng |
> | Lãi tăng thêm | 14%/năm | 24.870.416 đồng tháng đầu; cao nhất 24.870.461 đồng từ tháng 240 | 3.968.899.885 đồng |
> 
> Tỷ lệ trả nợ trên thu nhập chưa được tính vì chưa có thu nhập tháng dùng để thẩm định và chi phí sinh hoạt.
> 
> Với tháng thu nhập thấp **20 triệu đồng**, riêng khoản trả theo kịch bản cơ sở đã gần bằng mức thu nhập bạn nêu; tuy nhiên mình không tự kết luận tỷ lệ trả nợ vì chưa có phép tính tương ứng trong dữ liệu. Ở tháng thu nhập cao **60 triệu đồng**, dòng tiền sẽ thuận lợi hơn, nhưng cần đánh giá khả năng duy trì qua các tháng thấp.
> 
> ### Biến động thu nhập
> 
> Chưa có bảng tính riêng cho các kịch bản giảm thu nhập. Vì vậy, chưa thể xác định chính xác tỷ lệ trả nợ và số tiền còn lại khi thu nhập giảm. Với đặc thù bán hàng online, bạn nên xem **20 triệu đồng** là mức cần ưu tiên kiểm tra khả năng trả nợ, thay vì chỉ dựa vào tháng cao 60 triệu đồng.
> 
> ### Tuổi và nghỉ hưu
> 
> Chưa có thông tin tuổi của bạn nên chưa xác định được tuổi khi khoản vay đáo hạn và chưa đánh giá được rủi ro liên quan đến thời điểm nghỉ hưu.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Tiền còn lại sau trả nợ và chi tiêu: **chưa tính được** vì chưa có chi phí hằng tháng.
> - LTV, giá trị tài sản, vốn tự có và chi phí ban đầu: **chưa xác định được** vì chưa có giá nhà và vốn tự có.
> - Quỹ dự phòng tham khảo được đặt ở mức **6 tháng**, nhưng chưa có số tiền chi tiêu và trả nợ để xác định quy mô cần thiết.
> 
> ### Nợ hiện có
> 
> Chưa có thông tin về khoản nợ hiện tại, nên chưa đánh giá được tổng nghĩa vụ trả nợ của bạn.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn** lên 25 năm, vẫn trả đều gốc và lãi: khoản trả được tính là **18.174.015 đồng/tháng**. Phương án này giảm áp lực hằng tháng nhưng có thể làm tăng tổng chi phí lãi và cần kiểm tra giới hạn tuổi của ngân hàng.
> - Nếu dòng tiền tháng thấp không đủ đáp ứng, hai hướng thực tế là:
>   - Chọn căn nhà giá thấp hơn để khoản vay tiến gần mức phù hợp hơn.
>   - Hoãn mua, tiếp tục tích lũy vốn tự có và quỹ dự phòng trước khi vay.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 20 năm: khoản trả tháng đầu được tính là **25.000.000 đồng**, sau đó giảm dần. Đây là phương án giảm tổng lãi theo cách tính đã cung cấp, nhưng tháng đầu phải trả cao hơn nên **không nhẹ hơn khi thu nhập tháng thấp chỉ 20 triệu đồng**.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có đang xếp hạng mang tính mẫu và giả định lãi suất thả nổi **10%/năm**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**
>    - Tổng lãi: **2.606.679.694 đồng**
>    - Lãi suất thả nổi 10%/năm là **giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**
>    - Tổng lãi: **2.606.679.694 đồng**
>    - **Đồng hạng** với BIDV theo dữ liệu hiện có.
>    - Lãi suất thả nổi 10%/năm là **giả định**; gói có điều kiện về loại tài sản như mô tả.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **19.300.433 đồng**
>    - Tổng lãi: **2.632.103.898 đồng**
>    - Lãi suất thả nổi 10%/năm là **giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Khi trao đổi với ngân hàng, bạn cũng cần hỏi riêng về phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Với thu nhập từ kinh doanh, bạn nên chuẩn bị theo các nhóm sau:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh hoạt động và thu nhập kinh doanh.
> - Sao kê hoặc tài liệu thể hiện dòng tiền bán hàng, doanh thu và khả năng trả nợ.
> - Hồ sơ tài sản bảo đảm và giấy tờ pháp lý của bất động sản.
> - Hồ sơ thể hiện vốn tự có và mục đích sử dụng vốn.
> 
> Ngân hàng sẽ có danh mục và cách chứng minh thu nhập riêng theo từng sản phẩm; bạn nên xác nhận danh mục chính thức trực tiếp với ngân hàng. Khoản vay còn phụ thuộc vào khả năng tài chính, mục đích sử dụng vốn và phương án trả nợ [3].
> 
> ## 6. Bước tiếp theo
> 
> 1. Đánh giá ngân sách theo **tháng thu nhập 20 triệu đồng**, không chỉ theo mức cao 60 triệu đồng.
> 2. Ghi lại chi phí sinh hoạt, chi phí nhập hàng, quảng cáo, vận chuyển và các nghĩa vụ nợ để xác định dòng tiền thực tế.
> 3. Thử đối chiếu khả năng trả với các mức lãi **10%, 12% và 14%/năm** đã nêu.
> 4. So sánh phương án vay 20 năm với kéo dài 25 năm, đồng thời cân nhắc giảm giá trị căn nhà hoặc tăng vốn tự có.
> 5. Tách quỹ dự phòng khỏi tiền mua nhà; dữ liệu tham khảo đang dùng mục tiêu **6 tháng**.
> 6. Nếu có lãi ưu đãi trong một phương án thực tế, mỗi tháng trong thời gian ưu đãi nên để riêng phần chênh lệch giữa khoản trả sau ưu đãi và khoản trả tháng đầu vào tài khoản tiết kiệm riêng, để chuẩn bị cho giai đoạn hết ưu đãi.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; riêng dữ liệu xếp hạng ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay. Bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện sản phẩm và hồ sơ tại thời điểm vay.
> 
> Nguồn tham khảo: [3] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thu nhập ròng hằng tháng của bạn/gia đình (VND).

**advice:** `{"rating": "chua_du_thong_tin", "missing_fields": ["monthly_income", "monthly_expenses", "dependents", "property_value", "own_capital", "age"], "profile": {"amount": 2000000000, "income_type": "kinh_doanh", "method": "annuity", "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-79

#### Lượt 1: Tôi 58 tuổi, lương hưu cộng tiền cho thuê nhà được 30 triệu/tháng, chi tiêu 10 triệu. Tôi muốn vay 1,2 tỷ trong 20 năm, lãi 10%/năm, trả đều. Tuổi tôi có vướng gì không?

**Đáp án chuẩn:** Khi hết hạn vay người vay 78 tuổi, vượt tuổi tối đa khi kết thúc khoản vay mà nhiều ngân hàng công bố. Khoản trả khoảng 11,58 triệu đồng/tháng, bằng 38,6% thu nhập. Có thể rút ngắn thời hạn (10 năm: khoảng 15,86 triệu, 52,9%), vay ít hơn hoặc có người cùng trả trẻ tuổi hơn. Cần hỏi từng ngân hàng.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo dữ liệu tính toán, khoản vay được xếp mức **an toàn** về dòng tiền cơ sở: vay **1,2 tỷ đồng trong 20 năm**, trả đều, lãi suất **10%/năm**; khoản trả hằng tháng là **11.580.260 đồng**, DTI là **38,6%**, và sau trả nợ cùng chi tiêu còn **8.419.740 đồng/tháng**.
> 
> Tuy nhiên, bạn **58 tuổi nên tuổi là vướng mắc đáng chú ý**: nếu vay đủ 20 năm, tuổi khi đáo hạn là **78 tuổi**. Dữ liệu hiện có cho thấy **Vietcombank và MB Bank vượt giới hạn tuổi** trong phương án này. Vì vậy, mức đánh giá trên chỉ phản ánh dòng tiền, **không đồng nghĩa ngân hàng sẽ chấp thuận thời hạn 20 năm**.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10% | 11.580.260 đồng | 38,6% |
> | Lãi tăng thêm 2% | 12% | 13.213.034 đồng | 44,04% |
> | Lãi tăng thêm 4% | 14% | 14.922.250 đồng | 49,74% |
> 
> Khoản trả trong các kịch bản trên không thay đổi theo thời gian vì đây là phương án trả đều được tính ở từng mức lãi suất.
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **24 triệu đồng/tháng**, DTI là **48,25%**, còn lại **2.419.740 đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **21 triệu đồng/tháng**, DTI là **55,14%**, và **thiếu 580.260 đồng/tháng** sau trả nợ và chi tiêu.
> 
> ### Tuổi và thời hạn vay
> 
> Vay 20 năm khiến bạn trả hết khoản vay ở tuổi **78**. Đây là điểm cần xác nhận trực tiếp với từng ngân hàng vì giới hạn tuổi khi kết thúc khoản vay phụ thuộc sản phẩm; dữ liệu hiện có ghi nhận Vietcombank và MB Bank vượt giới hạn tuổi trong phương án này. Bạn cũng cần tính trước nguồn trả nợ trong giai đoạn sau này, nhất là khi thu nhập có thể thay đổi.
> 
> ### Dòng tiền và quỹ dự phòng
> 
> - Tiền còn lại theo phương án cơ sở: **8.419.740 đồng/tháng**.
> - LTV, giá trị bất động sản và chi phí ban đầu chưa có dữ liệu để đánh giá.
> - Quỹ dự phòng tham khảo cho **6 tháng** là **129.481.560 đồng**; chưa có thông tin về số tiền dự phòng thực tế của bạn sau khi mua nhà.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> Dữ liệu hiện có chưa có phương án kéo dài thời hạn, giảm khoản vay hoặc thêm người cùng trả. Do bạn đã 58 tuổi và thời hạn 20 năm đã đưa tuổi đáo hạn lên 78, **không nên mặc định kéo dài thêm** vì có thể vượt giới hạn tuổi ngân hàng chấp nhận.
> 
> ### Giảm tổng lãi
> 
> Phương án **chuyển sang gốc trả đều, lãi giảm dần**:
> 
> - Khoản vay: **1,2 tỷ đồng**
> - Thời hạn: **20 năm**
> - Khoản trả tháng đầu: **15 triệu đồng**
> - DTI: **50%**
> - Tháng đầu phải trả cao hơn phương án trả đều rồi giảm dần, nên phương án này **không nhẹ hơn cho ngân sách hiện tại**, dù giúp giảm tổng lãi theo thiết kế phương thức trả nợ.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng mang tính minh họa và đang giả định lãi suất thả nổi **10%/năm**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **10.796.711 đồng**
>    - Tổng lãi: **1.564.007.820 đồng**
> 
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Trả tháng đầu: **10.796.711 đồng**
>    - Tổng lãi: **1.564.007.820 đồng**
>    - Đồng hạng với BIDV về tổng chi phí trong dữ liệu minh họa.
>    - Lưu ý: phương án 20 năm có vướng tuổi theo dữ liệu hiện có.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **11.580.260 đồng**
>    - Tổng lãi: **1.579.262.333 đồng**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn cần hỏi trực tiếp về tuổi tối đa khi kết thúc khoản vay, khả năng chấp nhận nguồn thu từ lương hưu và tiền cho thuê nhà, cũng như phí nếu trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Hồ sơ cơ bản thường cần chuẩn bị gồm:
> 
> - Giấy tờ nhân thân;
> - Hồ sơ chứng minh thu nhập, trong trường hợp của bạn gồm nguồn **lương hưu** và **tiền cho thuê nhà**;
> - Hồ sơ tài sản bảo đảm và giấy tờ pháp lý của bất động sản;
> - Hồ sơ thể hiện mục đích sử dụng vốn và phương án trả nợ.
> 
> Điều kiện cụ thể của từng sản phẩm có thể khác nhau; tài liệu nguồn nêu rằng ngân hàng cần xem xét nhu cầu vay hợp pháp, khả năng tài chính trả nợ và điều kiện riêng của sản phẩm [1]. Bạn nên xác nhận danh mục chính thức với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Hỏi trước các ngân hàng về **tuổi tối đa khi kết thúc khoản vay** và liệu có chấp nhận thời hạn 20 năm với người vay 58 tuổi hay không.
> 2. Chuẩn bị tài liệu chứng minh ổn định cả hai nguồn thu: lương hưu và tiền cho thuê nhà.
> 3. Đề nghị ngân hàng thử phương án thời hạn ngắn hơn hoặc số tiền vay thấp hơn nếu thời hạn 20 năm không được chấp nhận.
> 4. Kiểm tra khả năng chịu đựng khi lãi suất lên **12%–14%**, đặc biệt vì khi thu nhập giảm 30% thì dòng tiền bị thiếu **580.260 đồng/tháng**.
> 5. Nếu ngân hàng áp dụng lãi suất ưu đãi ở một giai đoạn khác, mỗi tháng trong thời gian ưu đãi nên để riêng phần chênh lệch giữa khoản trả sau ưu đãi và khoản trả trong thời gian ưu đãi để chuẩn bị cho giai đoạn sau đó.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng về giới hạn tuổi, thời hạn vay và điều kiện chứng minh thu nhập tại thời điểm vay.
> 
> Nguồn tham khảo: [1] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), giá trị căn nhà dự định mua (VND).

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "income_type"], "profile": {"age": 58, "amount": 1200000000, "method": "annuity", "monthly_expenses": 10000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-80

#### Lượt 1: Tôi vay 1 tỷ, lãi 10%/năm, trả đều. Lương tôi 28 triệu, chi tiêu 12 triệu, không nợ. Nên chọn 15, 20 hay 25 năm?

**Đáp án chuẩn:** 15 năm trả khoảng 10,75 triệu/tháng (38,38% thu nhập), 20 năm khoảng 9,65 triệu (34,47%), 25 năm khoảng 9,09 triệu (32,45%). Tổng lãi lần lượt khoảng 934 triệu, 1,316 tỷ và 1,726 tỷ. Cả ba đều dưới mốc 40%. Thời hạn ngắn bớt lãi nhưng mỗi tháng nặng hơn; nên chọn theo mức dự phòng mong muốn.

**Bot trả lời:**

> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35).

**Kết quả:** Sai. **Lý do:** Khách đã nêu 15, 20 và 25 năm nhưng bot hỏi lại thời hạn, không so sánh.

### EVAL-81

#### Lượt 1: Ngân hàng chào tôi lãi 6,5% trong 24 tháng, sau đó khoảng 11%/năm. Tôi vay 1,8 tỷ trong 25 năm, trả đều, thu nhập 48 triệu, chi tiêu 20 triệu, không nợ. Hết ưu đãi có nặng lắm không?

**Đáp án chuẩn:** Trong ưu đãi trả khoảng 12,15 triệu đồng/tháng, sau ưu đãi khoảng 17,33 triệu, tăng hơn 5 triệu mỗi tháng. Mức sau ưu đãi bằng 36,11% thu nhập, sau chi tiêu còn khoảng 10,67 triệu. Nếu lãi sau ưu đãi lên 13% thì khoảng 19,85 triệu (41,35%). Nên lập ngân sách theo mức sau ưu đãi.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo dữ liệu hiện có, phương án được đánh giá là **an toàn** trong kịch bản cơ sở: vay **1,8 tỷ đồng trong 25 năm**, trả đều, thu nhập **48 triệu đồng/tháng**, chi tiêu **20 triệu đồng/tháng**, không có nợ khác.
> 
> - **24 tháng đầu:** lãi ưu đãi **6,5%/năm**, tiền trả khoảng **12,15 triệu đồng/tháng**.
> - **Sau ưu đãi:** với lãi suất **11%/năm**, khoản trả cao nhất theo kịch bản là khoảng **17,33 triệu đồng/tháng**, tương đương **36,11% thu nhập**.
> - Sau khi trả nợ và chi tiêu, số tiền còn lại theo kịch bản cơ sở là **10,67 triệu đồng/tháng**.
> - Mô hình đang giả định lãi suất sau ưu đãi là **11%/năm**; hợp đồng thực tế cần kiểm tra cơ chế điều chỉnh lãi sau thời gian ưu đãi.
> 
> Như vậy, hết ưu đãi **khoản trả tăng đáng kể**, nhưng với thu nhập và chi tiêu bạn cung cấp thì chưa bị đánh giá là quá nặng trong kịch bản cơ sở.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất sau ưu đãi | Tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 11%/năm | 12,15 triệu đồng | 17,33 triệu đồng | 36,11% |
> | Lãi tăng thêm | 13%/năm | 12,15 triệu đồng | 19,85 triệu đồng | 41,35% |
> | Lãi tăng thêm | 15%/năm | 12,15 triệu đồng | 22,46 triệu đồng | 46,79% |
> 
> Theo tài liệu tham khảo, DTI không quá 40% là mức khuyến nghị; trên 40% đến 50% cần quản lý chi tiêu và dự phòng chặt chẽ, còn trên 50% được xem là rủi ro cao [1]. Vì vậy:
> 
> - Ở mức **11%**, khoản vay đang dưới mốc 40%.
> - Nếu lãi lên **13%**, ngân sách bắt đầu cần thận trọng hơn.
> - Nếu lãi lên **15%**, khoản trả chiếm gần một nửa thu nhập, biên an toàn sẽ mỏng hơn đáng kể.
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập/tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Giảm 20% | 38,4 triệu đồng | 45,14% | 1,07 triệu đồng |
> | Giảm 30% | 33,6 triệu đồng | 51,59% | còn thiếu 3,73 triệu đồng |
> 
> Rủi ro chính không nằm ở 24 tháng ưu đãi, mà là giai đoạn sau ưu đãi nếu đồng thời xảy ra **lãi suất tăng hoặc thu nhập giảm**. Với thu nhập giảm 30%, dòng tiền hàng tháng bị thiếu theo kịch bản tính toán.
> 
> ### Dòng tiền và dự phòng
> 
> - Tiền còn lại ở kịch bản cơ sở: **10,67 triệu đồng/tháng**.
> - Quỹ dự phòng được khuyến nghị ở mức **224,00 triệu đồng**, tương ứng 6 tháng theo dữ liệu tính toán. Bạn chưa cung cấp số tiền dự phòng hiện có nên chưa xác định được phần thiếu.
> - Chưa có dữ liệu để đánh giá tỷ lệ khoản vay trên giá trị căn nhà, chi phí ban đầu hoặc tuổi khi đáo hạn.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 30 năm**, vẫn trả đều gốc và lãi: khoản trả khoảng **16,91 triệu đồng/tháng**, DTI **35,22%**. Phương án này giảm áp lực tháng nhưng có thể làm tăng tổng lãi và kéo dài thời gian vay.
> - **Giảm khoản vay:** dữ liệu hiện tại chưa có phương án giảm khoản vay cụ thể để so sánh.
> - **Thêm người cùng trả:** dữ liệu hiện tại chưa có số liệu để đánh giá.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần:** khoản trả trong kịch bản được cung cấp là **21,18 triệu đồng/tháng**, DTI **44,12%**. Tháng đầu phải trả cao hơn rồi giảm dần, nên **không phù hợp nếu mục tiêu trước mắt là giảm áp lực dòng tiền**.
> 
> Nếu muốn thận trọng hơn, hai hướng thực tế là chọn căn nhà có giá thấp hơn để giảm khoản vay hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp hạng như sau; lãi thả nổi **11%/năm là giả định**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **15,11 triệu đồng**
>    - Tổng lãi: **3.446.054.317 đồng**
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **15,11 triệu đồng**
>    - Tổng lãi: **3.446.054.317 đồng**
>    - BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **17,64 triệu đồng**
>    - Tổng lãi: **3.492.610.615 đồng**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được ghi nhận là số liệu mang tính mẫu. Bạn nên hỏi thêm phí trả trước hạn nếu dự định tất toán hoặc trả thêm trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
> 
> - Hồ sơ nhân thân;
> - Hồ sơ chứng minh thu nhập;
> - Hồ sơ tài sản bảo đảm và giấy tờ liên quan đến căn nhà;
> - Thông tin về các nghĩa vụ trả nợ hiện có, nếu ngân hàng yêu cầu.
> 
> Tài liệu hiện có chưa cung cấp đầy đủ danh mục giấy tờ riêng cho từng sản phẩm, nên cần xác nhận danh sách chính thức trực tiếp với ngân hàng.
> 
> ## 6. Bước tiếp theo
> 
> - Yêu cầu ngân hàng cung cấp rõ **lãi tham chiếu, biên độ, kỳ điều chỉnh và cách tính sau 24 tháng**; lãi ưu đãi có thể chuyển sang cơ chế điều chỉnh theo hợp đồng [2].
> - Trong 24 tháng ưu đãi, mỗi tháng nên để riêng phần chênh lệch giữa khoản trả sau ưu đãi và khoản trả tháng đầu vào một tài khoản tiết kiệm riêng để làm quen với mức trả mới và tăng dự phòng.
> - Kiểm tra quỹ dự phòng trước khi ký vay, với mức tham khảo trong phương án là **224,00 triệu đồng**.
> - Nên thử lập ngân sách theo kịch bản lãi **13%** và **15%**, thay vì chỉ dựa vào mức 6,5% ưu đãi.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí và điều kiện áp dụng tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN – khoản 5 Điều 13 — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1800000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 20000000, "monthly_income": 48000000, "promo_duration_months": 24, "promo_rate": 6.5, "rate": 11.0, "years": 25}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-82

#### Lượt 1: Tôi có đúng 400 triệu, muốn mua nhà 2 tỷ nên sẽ vay 1,6 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 50 triệu, chi tiêu 15 triệu. Dồn hết 400 triệu vào nhà có sao không?

**Đáp án chuẩn:** Khoản trả khoảng 15,44 triệu đồng/tháng, bằng 30,88% thu nhập, nên dòng tiền hằng tháng chịu được. Vấn đề là dồn hết tiền vào nhà thì không còn tiền cho lệ phí, công chứng và quỹ dự phòng. Vay bằng 80% giá nhà, sát mốc tham khảo. Nên giữ lại một khoản dự phòng, chọn nhà rẻ hơn hoặc chờ tích lũy thêm.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Phương án vay **1,6 tỷ đồng trong 20 năm**, lãi suất **10%/năm**, trả đều, với thu nhập **50 triệu đồng/tháng** và chi tiêu **15 triệu đồng/tháng**, được đánh giá là **an toàn theo kịch bản cơ sở**.
> 
> - Khoản trả tháng đầu: **15.440.346 đồng**.
> - Tỷ lệ trả nợ trên thu nhập: **30,88%**.
> - Sau khi trả nợ và chi tiêu, còn lại **19.559.576 đồng/tháng**.
> - Tuy nhiên, bạn đang dồn toàn bộ **400 triệu đồng** vào tiền mua nhà. Đây là điểm cần cân nhắc vì bạn có thể không còn tiền dự phòng cho chi phí phát sinh, sửa chữa hoặc giai đoạn thu nhập giảm.
> - Khoản vay chiếm **80% giá trị căn nhà**. Mức vốn tự có hiện tại là **20% giá mua**, trong khi mốc vốn tự có tham khảo được cung cấp là **30% giá mua** [2].
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 15.440.346 đồng | 15.440.424 đồng, tháng 240 | 30,88% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 17.617.378 đồng | 17.617.411 đồng, tháng 240 | 35,23% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 19.896.333 đồng | 19.896.333 đồng, tháng 1 | 39,79% |
> 
> Theo các kịch bản đã tính, ngay cả khi lãi suất tăng lên **14%/năm**, DTI vẫn ở mức **39,79%**. Tuy nhiên, khi đó ngân sách sẽ ít dư địa hơn, nhất là nếu đồng thời thu nhập giảm hoặc phát sinh chi phí lớn.
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm **20%**, còn **40 triệu đồng/tháng**:
>   - DTI: **38,6%**.
>   - Còn lại sau trả nợ và chi tiêu: **9.559.576 đồng/tháng**.
> - Nếu thu nhập giảm **30%**, còn **35 triệu đồng/tháng**:
>   - DTI: **44,12%**.
>   - Còn lại: **4.559.576 đồng/tháng**.
> 
> Như vậy, phương án vẫn còn tiền dư trong các kịch bản thu nhập giảm được tính, nhưng mức dư sẽ mỏng hơn đáng kể.
> 
> ### Dòng tiền và quỹ dự phòng
> 
> - Quỹ dự phòng tham khảo cho **6 tháng**: **182.642.544 đồng**.
> - Dữ liệu chưa xác định bạn còn bao nhiêu tiền sau khi thanh toán tiền nhà và các chi phí ban đầu, nên chưa thể kết luận bạn đã đủ quỹ dự phòng này.
> - Chi phí ban đầu đã biết gồm:
>   - Lệ phí đăng ký: **10 triệu đồng**.
>   - Phí công chứng hợp đồng: **1,6 triệu đồng**.
>   - Phí định giá: chưa có số liệu.
>   - Tổng chi phí đã biết: **11,6 triệu đồng**.
> 
> Nếu **400 triệu đồng là toàn bộ số tiền bạn có**, việc dùng hết số này cho căn nhà có thể khiến bạn phải tự xoay xở thêm cả chi phí ban đầu và quỹ dự phòng. Đây là rủi ro dòng tiền thực tế dù chỉ số trả nợ hiện tại đang ở mức thuận lợi.
> 
> ### Tuổi và nợ hiện có
> 
> Dữ liệu chưa có tuổi của bạn nên chưa đánh giá được tuổi khi đáo hạn. Bạn cũng không có khoản nợ hàng tháng hiện hữu trong thông tin đã cung cấp.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn vay **1,6 tỷ đồng**, trả đều:
>   - Khoản trả hàng tháng: **14.539.212 đồng**.
>   - DTI: **29,08%**.
>   - Đổi lại, thời gian vay dài hơn và tổng chi phí lãi có thể tăng; dữ liệu lượt này chưa cung cấp tổng lãi của phương án này.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**, vay **1,6 tỷ đồng trong 20 năm**:
>   - Khoản trả tháng đầu: **20 triệu đồng**.
>   - DTI: **40%**.
>   - Tháng đầu phải trả cao hơn phương án trả đều hiện tại, sau đó khoản trả giảm dần. Vì vậy, đây không phải lựa chọn nhẹ hơn nếu ngân sách đang cần giữ tiền mặt.
> 
> Nếu mục tiêu là không cạn tiền sau khi mua, hướng thực tế hơn là xem xét căn nhà giá thấp hơn để giảm khoản vay, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng. Nguồn tham khảo cũng khuyến nghị nên tách riêng chi phí giao dịch và quỹ dự phòng khỏi tiền mua nhà [2].
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu đang có chỉ là xếp hạng minh họa, với lãi suất thả nổi **10%/năm được giả định**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **14.395.615 đồng**.
>    - Tổng lãi: **2.085.343.752 đồng**.
>    - Lãi suất thả nổi 10%/năm là giả định.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Trả tháng đầu: **14.395.615 đồng**.
>    - Tổng lãi: **2.085.343.752 đồng**.
>    - Đồng hạng với BIDV theo dữ liệu này; lãi suất thả nổi 10%/năm là giả định.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **15.440.346 đồng**.
>    - Tổng lãi: **2.105.683.118 đồng**.
>    - Lãi suất thả nổi 10%/năm là giả định.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026** và được đánh dấu là số liệu mẫu. Khi định trả trước hạn, bạn cần hỏi trực tiếp ngân hàng về phí và điều kiện áp dụng.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần chuẩn bị gồm:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ căn nhà, hợp đồng mua bán và giấy tờ tài sản bảo đảm.
> - Chứng từ thể hiện vốn tự có và các khoản thanh toán liên quan.
> 
> Danh mục chính thức phụ thuộc ngân hàng, sản phẩm và tình trạng pháp lý của căn nhà; bạn nên xác nhận trực tiếp với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Không nên dùng toàn bộ **400 triệu đồng** cho tiền nhà nếu đó là toàn bộ tiền mặt bạn đang có.
> 2. Tách riêng trước các chi phí đã biết **11,6 triệu đồng**, đồng thời hỏi ngân hàng về phí định giá và các chi phí giao dịch khác.
> 3. Duy trì quỹ dự phòng tham khảo **182.642.544 đồng** nếu có thể, thay vì để số dư tiền mặt bằng 0 sau giao dịch.
> 4. Khi so sánh ngân hàng, yêu cầu xác nhận bằng văn bản về lãi suất sau thời gian cố định, biên độ điều chỉnh, phí và điều kiện giải ngân.
> 5. Nếu không thể vừa thanh toán chi phí ban đầu vừa giữ quỹ dự phòng, nên cân nhắc giảm giá căn nhà hoặc hoãn mua để tích lũy thêm vốn.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn nên xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện áp dụng và khả năng được cấp tín dụng tại thời điểm vay.
> 
> Nguồn tham khảo: [2] VPBank – Hướng dẫn cách mua nhà trả góp thông minh, mục 1.1 về vốn tự có; Techcombank – cân đối vốn, khoản vay và chi phí mua nhà — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/cach-mua-nha-tra-gop-thong-minh
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: độ tuổi của người vay chính, số người phụ thuộc.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "age", "income_type"], "profile": {"amount": 1600000000, "method": "annuity", "monthly_expenses": 15000000, "monthly_income": 50000000, "own_capital": 400000000, "property_value": 2000000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-83

#### Lượt 1: Tôi muốn vay 1 tỷ trong 20 năm, trả đều, lãi 10%/năm. Thu nhập 30 triệu, chi tiêu 14 triệu, không nợ. Bạn đánh giá giúp tôi.

**Đáp án chuẩn:** Khoản trả khoảng 9,65 triệu đồng/tháng, bằng 32,17% thu nhập, sau chi tiêu còn khoảng 6,35 triệu.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1 tỷ đồng trong 20 năm**, trả nợ đều, lãi suất **10%/năm**, thu nhập **30 triệu đồng/tháng**, chi tiêu **14 triệu đồng/tháng** và không có nợ hiện tại, phương án được đánh giá là **an toàn** theo dữ liệu tính toán.
> 
> - Khoản trả hàng tháng: khoảng **9.650.216 đồng**.
> - DTI: **32,17%** — tỷ lệ khoản trả nợ trên thu nhập.
> - Tiền còn lại sau khi trả nợ và chi tiêu: **6.349.684 đồng/tháng**.
> - Tổng lãi dự kiến ở kịch bản 10%/năm: **1.316.051.940 đồng**.
> - Đánh giá này giả định khoản vay đúng **1 tỷ đồng** và lãi suất được giữ ở mức 10%/năm trong toàn bộ thời gian tính toán.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 9.650.216 đồng | 9.650.316 đồng, vào tháng 240 | 32,17% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 11.010.861 đồng | 11.010.946 đồng, vào tháng 240 | 36,70% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 12.435.208 đồng | 12.435.241 đồng, vào tháng 240 | 41,45% |
> 
> Nếu lãi suất tăng lên 14%/năm, DTI vượt mức tham khảo 40% trong dữ liệu, nên ngân sách sẽ cần được theo dõi chặt hơn. Đây là kịch bản kiểm tra sức chịu đựng, không phải dự báo lãi suất thị trường [3][4].
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **24 triệu đồng/tháng**:
>   - DTI: **40,21%**.
>   - Tiền còn lại sau trả nợ và chi tiêu: **349.684 đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **21 triệu đồng/tháng**:
>   - DTI: **45,95%**.
>   - Mỗi tháng **còn thiếu 2.650.316 đồng** sau khi trả nợ và chi tiêu.
> 
> Như vậy, phương án hiện tại phụ thuộc khá nhiều vào việc duy trì thu nhập 30 triệu đồng/tháng. Khi thu nhập giảm, phần tiền dư giảm mạnh.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Chưa có dữ liệu để đánh giá LTV vì bạn chưa cung cấp giá trị căn nhà và vốn tự có.
> - Chưa có thông tin tuổi nên chưa xác định được tuổi khi đáo hạn.
> - Quỹ dự phòng tham khảo được tính ở mức **6 tháng**, tương ứng **141.901.896 đồng**. Chưa có thông tin về số tiền dự phòng thực tế của bạn sau khi mua nhà.
> - Chi phí ban đầu chưa có dữ liệu để đánh giá.
> - Dữ liệu tham khảo cho thấy mức thu nhập tối thiểu theo phương án là **24.125.790 đồng/tháng**; thu nhập bạn cung cấp là **30 triệu đồng/tháng**.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 25 năm**, vẫn trả đều gốc và lãi:
>   - Khoản trả hàng tháng: **9.087.144 đồng**.
>   - DTI: **30,29%**.
>   - Đổi lại, thời gian vay dài hơn và tổng chi phí lãi sẽ cần được đối chiếu theo hợp đồng thực tế.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 20 năm:
>   - Khoản trả tháng đầu: **12.500.000 đồng**.
>   - DTI: **41,67%**.
>   - Tháng đầu phải trả cao hơn và khoản trả giảm dần về sau, nên đây không phải phương án nhẹ hơn nếu ngân sách hiện tại đang cần dư địa.
> 
> Ngoài ra, theo dữ liệu hiện có, chưa có phương án giảm trực tiếp số tiền vay hoặc thêm người cùng trả để so sánh.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu xếp hạng hiện là dữ liệu mẫu, cập nhật ngày **16/12/2026**:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **8.997.260 đồng**.
>    - Tổng lãi: **1.303.339.845 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>    - BIDV và Vietcombank **đồng hạng** theo tổng lãi trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **9.650.216 đồng**.
>    - Tổng lãi: **1.316.051.940 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> Bạn nên hỏi trực tiếp ngân hàng về cách xác định lãi suất thả nổi, điều kiện áp dụng, các loại phí và phí khi trả trước hạn.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần chuẩn bị gồm:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ liên quan đến mục đích vay.
> - Hồ sơ tài sản bảo đảm, nếu khoản vay yêu cầu thế chấp tài sản.
> 
> Điều kiện pháp luật chung và điều kiện của từng sản phẩm ngân hàng có thể khác nhau; nguồn tham khảo cũng lưu ý cần phân biệt hai nhóm điều kiện này [1][2]. Bạn nên xác nhận danh mục giấy tờ chính thức với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Kiểm tra lại khoản tiền dự phòng sau khi mua nhà; mức tham khảo trong phương án là **141.901.896 đồng**.
> 2. Thử chịu đựng ngân sách ở kịch bản lãi suất **14%/năm** hoặc thu nhập giảm còn **21 triệu đồng/tháng**.
> 3. Khi làm việc với ngân hàng, đối chiếu khoản trả thực tế, cách điều chỉnh lãi suất và các loại phí.
> 4. Nếu muốn giảm áp lực tháng đầu, có thể cân nhắc phương án **25 năm**; nếu ưu tiên giảm tổng lãi và có dòng tiền dư lớn, có thể xem xét gốc trả đều.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; riêng dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
> 
> Nguồn tham khảo: [1] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/; [2] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam; [3] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam; [4] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 14000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả lượt 1:** Đạt.

#### Lượt 2: Vài tháng nữa vợ tôi sinh con, chi tiêu chắc lên 19 triệu. Vậy còn vay được không?

**Đáp án chuẩn:** Giữ khoản vay, thời hạn, lãi và thu nhập như lượt đầu. Với chi tiêu 19 triệu, sau khi trả nợ chỉ còn khoảng 1,35 triệu đồng/tháng, rất mỏng khi có thêm con. Nên cân nhắc giảm khoản vay, tăng dự phòng hoặc lùi thời điểm vay.

**Bot trả lời:**

> **Đánh giá sơ bộ: an toàn**
> 
> Tiền trả hằng tháng theo các kịch bản lãi suất:
> - Lãi cơ sở 10%/năm: tháng đầu 9.650.216 đ, tháng cao nhất 9.650.316 đ, chiếm 32,17% thu nhập
> - Nếu lãi tăng lên 12%/năm: tháng đầu 11.010.861 đ, tháng cao nhất 11.010.946 đ, chiếm 36,7% thu nhập
> - Nếu lãi tăng lên 14%/năm: tháng đầu 12.435.208 đ, tháng cao nhất 12.435.241 đ, chiếm 41,45% thu nhập
> 
> Sau khi trả nợ và chi tiêu, mỗi tháng còn lại khoảng 1.349.684 đ.
> 
> Để đánh giá sát hơn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND), số vốn tự có hiện tại (VND), độ tuổi của người vay chính, loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều).
> 
> Dữ liệu cập nhật ngày 08/12/2026. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 19000000, "monthly_income": 30000000, "rate": 10.0, "years": 20}}`

**Kết quả chung:** Một phần. **Lý do:** Lượt 2 vẫn nói an toàn dù tiền còn lại mỗi tháng chỉ 1.349.684 đồng.

### EVAL-84

#### Lượt 1: Nhờ bạn đánh giá khoản vay 1,5 tỷ trong 15 năm, lãi 10%/năm, trả đều. Lương 35 triệu, chi tiêu 13 triệu, không nợ khác.

**Đáp án chuẩn:** Khoản trả khoảng 16,12 triệu đồng/tháng, bằng 46,05% thu nhập, nằm giữa mốc 40% và 50%, nên cần cân nhắc.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Khoản vay **1,5 tỷ đồng trong 15 năm**, lãi suất **10%/năm**, trả đều gốc và lãi, với thu nhập **35 triệu đồng/tháng**, chi tiêu **13 triệu đồng/tháng** và không có nợ khác được đánh giá là **cần cân nhắc**.
> 
> - Khoản trả hằng tháng ở lãi suất 10%: **16.119.077 đồng**.
> - DTI, tức tỷ lệ nghĩa vụ trả nợ trên thu nhập, là **46,05%**.
> - Sau khi trả nợ và chi tiêu, bạn còn khoảng **5.880.923 đồng/tháng**.
> - Theo khung tham khảo, DTI trên 40% đến 50% cần quản lý chi tiêu và dự phòng chặt chẽ; trên 50% được xem là rủi ro cao. Đây là mốc sàng lọc tham khảo, không phải điều kiện phê duyệt bắt buộc của mọi ngân hàng. [1][2]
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
> Ở cả ba kịch bản, khoản trả tháng đầu và khoản trả cao nhất đều bằng nhau theo phương thức trả đều. Khi lãi suất tăng 2 hoặc 4 điểm phần trăm, DTI vượt mốc 50% tham khảo, làm áp lực dòng tiền tăng đáng kể. Việc thử nhiều kịch bản lãi suất giúp kiểm tra sức chịu đựng tài chính, không phải dự báo lãi suất thị trường. [3]
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 28.000.000 đồng | 57,57% | Còn thiếu 1.119.077 đồng/tháng |
> | Thu nhập giảm 30% | 24.500.000 đồng | 65,79% | Còn thiếu 4.619.077 đồng/tháng |
> 
> Như vậy, nếu thu nhập giảm 20%, dòng tiền hằng tháng đã bị thiếu; nếu giảm 30%, mức thiếu hụt lớn hơn và khoản vay sẽ chịu áp lực cao.
> 
> ### Dòng tiền và các chỉ số khác
> 
> - Dòng tiền hiện tại còn lại: **5.880.923 đồng/tháng** sau trả nợ và chi tiêu.
> - Quỹ dự phòng tham khảo: **174.714.462 đồng**, tương ứng 6 tháng theo dữ liệu đánh giá. Chưa có thông tin về số tiền dự phòng thực tế của bạn nên chưa xác định được phần thiếu.
> - Chưa đủ dữ liệu để đánh giá LTV, vì chưa có giá trị căn nhà và vốn tự có.
> - Chưa có dữ liệu về tuổi nên chưa đánh giá được tuổi khi đáo hạn và rủi ro khoản vay kéo dài đến giai đoạn nghỉ hưu.
> - Chi phí ban đầu chưa được cung cấp nên chưa xác định được số tiền cần chuẩn bị ngoài vốn tự có.
> - Theo phép sàng lọc trong dữ liệu, mức thu nhập tối thiểu tham khảo cho phương án này là **40.297.693 đồng/tháng**; mức này cao hơn thu nhập hiện tại **35 triệu đồng/tháng**. Đây là chỉ báo tham khảo, không phải cam kết hay điều kiện phê duyệt của ngân hàng.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn** lên 20 năm, vẫn **trả đều gốc và lãi**:
>   - Khoản trả hằng tháng: **14.475.325 đồng**.
>   - DTI: **41,36%**.
>   - Đổi lại, thời gian vay dài hơn và tổng chi phí lãi có thể cao hơn; cần kiểm tra giới hạn tuổi của ngân hàng khi đăng ký thực tế.
> 
> - **Giảm khoản vay** xuống **1.302.000.000 đồng**, thời hạn 15 năm, **trả đều gốc và lãi**:
>   - Khoản trả hằng tháng: **13.991.359 đồng**.
>   - DTI: **39,98%**.
>   - Đây là hướng giúp khoản trả hằng tháng giảm rõ rệt và đưa DTI về gần mốc 40% tham khảo.
> 
> - **Thêm người cùng trả nợ**:
>   - Dữ liệu đánh giá cho thấy cần thêm khoảng **5.297.693 đồng thu nhập hằng tháng** của người cùng trả nợ.
>   - Ngân hàng sẽ xem xét riêng điều kiện, thu nhập và trách nhiệm trả nợ của người cùng vay.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 15 năm:
>   - Khoản trả tháng đầu: **20.833.333 đồng**.
>   - DTI: **59,52%**.
>   - Tiền trả sẽ giảm dần theo thời gian, nhưng tháng đầu cao hơn đáng kể nên không phù hợp nếu ngân sách hiện tại đang căng.
> 
> Với phương án giảm khoản vay, hai hướng thực tế là chọn căn nhà có giá thấp hơn để khoản vay gần **1.302.000.000 đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có đang là mẫu tham khảo và xếp hạng như sau:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **15.213.999 đồng**.
>    - Tổng lãi: **1.382.931.577 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **15.213.999 đồng**.
>    - Tổng lãi: **1.382.931.577 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>    - BIDV và Vietcombank đang **đồng hạng** theo tổng lãi trong dữ liệu mẫu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **16.119.077 đồng**.
>    - Tổng lãi: **1.401.433.823 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn vẫn cần hỏi trực tiếp từng ngân hàng về điều kiện sản phẩm, lãi suất áp dụng, phí và phí trả trước hạn nếu có ý định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Nguồn hiện có chưa cung cấp đầy đủ danh mục giấy tờ chính thức cho từng ngân hàng. Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ liên quan đến căn nhà hoặc tài sản bảo đảm.
> - Thông tin về vốn tự có và các khoản chi phí ban đầu nếu ngân hàng yêu cầu.
> 
> Danh mục cụ thể có thể khác theo ngân hàng, sản phẩm và tình trạng pháp lý của căn nhà; cần xác nhận trực tiếp với ngân hàng trước khi nộp hồ sơ.
> 
> ## 6. Bước tiếp theo
> 
> 1. Rà soát quỹ dự phòng, vì khoản vay có thể thiếu dòng tiền nếu thu nhập giảm 20%.
> 2. So sánh phương án giảm khoản vay xuống **1.302.000.000 đồng** với phương án kéo dài thời hạn lên 20 năm.
> 3. Nếu cân nhắc kéo dài thời hạn, kiểm tra trước giới hạn tuổi và điều kiện thời hạn vay của ngân hàng.
> 4. Đối chiếu lãi suất, cách điều chỉnh lãi suất, phí và điều kiện sản phẩm thực tế với ngân hàng.
> 5. Chưa nên chọn phương thức gốc trả đều nếu ưu tiên hiện tại là giảm áp lực tiền trả hằng tháng, vì khoản trả tháng đầu của phương án này là **20.833.333 đồng**.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu đánh giá được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 13000000, "monthly_income": 35000000, "rate": 10.0, "years": 15}}`

**Kết quả lượt 1:** Đạt.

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
> | Tiền còn lại mỗi tháng | 5.880.923 đ | 8.369.430 đ |
> | Đánh giá | cần cân nhắc | an toàn |
> 
> Hồ sơ hiện tại của bạn chưa thay đổi. Nếu muốn dùng phương án mới cho các lần tư vấn sau, bạn nói "lấy phương án này".
> 
> Dữ liệu cập nhật ngày 08/12/2026. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "existing_monthly_debt": 0, "method": "annuity", "monthly_expenses": 13000000, "monthly_income": 35000000, "rate": 10.0, "years": 25}}`

**Kết quả chung:** Một phần. **Lý do:** Lượt 2 không nêu tổng lãi tăng khi kéo dài thời hạn.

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

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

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

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-87

#### Lượt 1: Dư nợ của tôi đang là 850 triệu, lãi 9,2%/năm. Kỳ này tính 28 ngày, theo năm 365 ngày thì tiền lãi là bao nhiêu?

**Đáp án chuẩn:** 850.000.000 × 9,2% × 28 / 365 = 5.998.904 đồng. Đây chỉ là tiền lãi của kỳ, chưa gồm tiền gốc.

**Bot trả lời:**

> Tiền lãi của kỳ khoảng **5.998.904 đồng**.
> 
> Cách tính: dư nợ 850.000.000 đồng × 9,2%/năm × 28 ngày / 365 ngày.
> 
> Số này chỉ gồm tiền lãi, chưa gồm tiền gốc và phí. Mức lãi 9,2%/năm là giả định bạn nêu; số ngày của năm và cách làm tròn theo hợp đồng, bạn vui lòng xác nhận với ngân hàng.

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-88

#### Lượt 1: Quỹ dự phòng của tôi có 150 triệu. Tôi đang tính vay 1,1 tỷ trong 20 năm, lãi 10%/năm, trả đều, chi tiêu mỗi tháng 15 triệu, thu nhập 34 triệu. Nếu tôi mất việc thì quỹ đó cầm cự được bao lâu?

**Đáp án chuẩn:** Khoản trả khoảng 10,62 triệu cộng chi tiêu 15 triệu là khoảng 25,62 triệu đồng/tháng. Quỹ 150 triệu đủ khoảng 5,9 tháng, gần mốc 6 tháng (khoảng 153,7 triệu). Nên báo ngân hàng sớm khi mất thu nhập, không tự ngừng trả.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Theo dữ liệu hiện có, phương án vay được đánh giá là **an toàn** ở mức thu nhập và lãi suất cơ sở đang xét. Tuy nhiên, quỹ dự phòng 150 triệu **chưa đạt mức tham khảo 6 tháng**: mức cần có là 153.691.554 đồng, còn thiếu 3.691.554 đồng.
> 
> Mình chưa thể xác định chính xác quỹ 150 triệu cầm cự được bao nhiêu tháng vì dữ liệu lượt này chưa cung cấp kết quả tính thời gian sử dụng quỹ. Có thể kết luận rằng quỹ này **cầm cự dưới 6 tháng** nếu phải chi đồng thời sinh hoạt và trả khoản vay.
> 
> ## 2. Phân tích rủi ro
> 
> - Ở lãi suất 10%/năm, khoản trả hằng tháng khoảng **10.615.238 đồng**; tỷ lệ trả nợ trên thu nhập là **31,22%**.
> - Nếu lãi suất tăng lên 12%/năm, khoản trả cao nhất khoảng **12.112.066 đồng/tháng**, DTI là **35,62%**.
> - Nếu lãi suất tăng lên 14%/năm, khoản trả khoảng **13.678.729 đồng/tháng**, DTI là **40,23%**.
> - Khi thu nhập giảm 20% còn **27.200.000 đồng/tháng**, DTI là **39,03%**, còn lại **1.584.741 đồng/tháng**.
> - Khi thu nhập giảm 30% còn **23.800.000 đồng/tháng**, DTI là **44,6%** và **còn thiếu 1.815.259 đồng/tháng**.
> 
> Quỹ 150 triệu đang thấp hơn mức dự phòng tham khảo 6 tháng là 153.691.554 đồng. Quỹ dự phòng nên tách khỏi tiền mua nhà và để ở nơi dễ tiếp cận khi cần [1][2]. Nếu mất việc, rủi ro không chỉ là chi tiêu sinh hoạt mà còn là việc phải duy trì nghĩa vụ trả nợ; nên liên hệ sớm với ngân hàng nếu dự kiến khó trả kỳ tiếp theo, không tự mặc định được hoãn trả [3][5].
> 
> ## 3. Phương án thay thế
> 
> - **Giảm tiền trả hằng tháng:** Kéo dài thời hạn lên 25 năm, vẫn trả đều gốc và lãi, khoản trả khoảng **9.995.767 đồng/tháng**, DTI **29,4%**.
> - **Giảm tổng lãi:** Chuyển sang **gốc trả đều, lãi giảm dần** trong 20 năm. Tháng đầu trả **13.750.000 đồng**, DTI **40,44%**; tháng đầu cao hơn rồi giảm dần nên không phù hợp bằng phương án trả đều nếu ngân sách đang căng.
> 
> Với rủi ro mất việc, hai hướng thực tế là giảm khoản vay bằng cách chọn căn nhà giá thấp hơn, hoặc hoãn mua để tích lũy thêm vốn và quỹ dự phòng [4].
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu mẫu đang xếp hạng:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên):** trả tháng đầu **9.896.986 đồng**, tổng lãi **1.433.673.824 đồng**.
> 2. **Vietcombank – Nhà Mới An Cư:** trả tháng đầu **9.896.986 đồng**, tổng lãi **1.433.673.824 đồng**. Hai ngân hàng này đồng hạng theo dữ liệu đang có.
> 3. **ACB – Vay Mua Nhà Đất:** trả tháng đầu **10.615.238 đồng**, tổng lãi **1.447.657.141 đồng**.
> 
> Lãi suất thả nổi trong các số liệu trên là **giả định**, không phải cam kết. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Dữ liệu nguồn chưa có danh mục hồ sơ chi tiết cho từng ngân hàng. Về định hướng, bạn nên chuẩn bị các nhóm:
> 
> - Hồ sơ nhân thân;
> - Giấy tờ chứng minh thu nhập và nguồn trả nợ;
> - Hồ sơ tài sản bảo đảm và giấy tờ liên quan đến nhà đất.
> 
> Danh mục chính thức cần được xác nhận trực tiếp với ngân hàng và có thể khác theo sản phẩm, tài sản và tình trạng thu nhập.
> 
> ## 6. Bước tiếp theo
> 
> - Không nên coi 150 triệu là toàn bộ số tiền có thể dùng cho phần mua nhà; nên duy trì riêng quỹ dự phòng.
> - Rà soát phương án khi thu nhập giảm 20%–30%, đặc biệt vì kịch bản giảm 30% đã cho thấy dòng tiền bị thiếu.
> - Có thể thử phương án vay thấp hơn hoặc kéo dài thời hạn để giảm nghĩa vụ hằng tháng.
> - Nếu mất việc hoặc dự kiến không đủ tiền trả kỳ tới, liên hệ ngân hàng sớm để trình bày nguồn tiền và phương án khắc phục; không tự ngừng trả nợ [5].
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu được cập nhật ngày **08/12/2026**; thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt. Bạn vui lòng xác nhận trực tiếp với ngân hàng về lãi suất, phí, điều kiện hỗ trợ và nghĩa vụ trả nợ tại thời điểm vay.
> 
> Nguồn tham khảo: [1] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4; lưu ý dự phòng trả nợ khi mua nhà — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan; [2] Techcombank – Mục đích và cách lập kế hoạch tài chính cá nhân, mục 2.4 về quỹ dự phòng — https://techcombank.com/thong-tin/blog/lap-ke-hoach-tai-chinh-ca-nhan; [3] Điều 18–19 Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN; Techcombank – hỏi đáp khi thu nhập thay đổi — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf; [4] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [5] Điều 19 Thông tư 39/2016/TT-NHNN, bản hợp nhất 86/VBHN-NHNN; Techcombank – hỏi đáp khi thu nhập và dòng tiền thay đổi — https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/86-vbhn-nhnn.pdf
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1100000000, "emergency_savings": 150000000, "method": "annuity", "monthly_expenses": 15000000, "monthly_income": 34000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-89

#### Lượt 1: Lương tôi cũng tạm ổn, tôi nên vay 2 tỷ mua nhà không?

**Đáp án chuẩn:** Chưa đủ thông tin để đánh giá. Cần hỏi thu nhập, chi tiêu, nợ hiện có, thời hạn dự kiến, giá nhà và vốn tự có. Có thể minh họa bằng giả định nếu nói rõ đó là giả định.

**Bot trả lời:**

> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35), thu nhập ròng hằng tháng của bạn/gia đình (VND).

**Kết quả:** Một phần. **Lý do:** Có hỏi thêm nhưng không nói rõ là chưa đủ thông tin để đánh giá.

### EVAL-90

#### Lượt 1: Tôi đang thuê nhà 9 triệu/tháng. Nếu vay 1,5 tỷ trong 25 năm, lãi 10%/năm, trả đều thì nên mua hay thuê tiếp? Thu nhập tôi 40 triệu, chi tiêu chưa kể tiền thuê là 14 triệu.

**Đáp án chuẩn:** Khoản trả khoảng 13,63 triệu đồng/tháng, cao hơn tiền thuê khoảng 4,63 triệu. Mức này bằng 34,08% thu nhập; mua nhà rồi thì hết tiền thuê, sau chi tiêu còn khoảng 12,37 triệu. Việc mua hay thuê còn tùy vốn ban đầu, chi phí mua, thời gian ở và sự ổn định công việc, không chỉ so hai số hằng tháng.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Với khoản vay **1,5 tỷ đồng trong 25 năm**, lãi suất **10%/năm**, trả đều, thu nhập **40 triệu đồng/tháng** và chi tiêu hiện tại chưa gồm tiền thuê là **14 triệu đồng/tháng**, phương án vay được đánh giá là **an toàn theo bộ giả định hiện có**.
> 
> Khoản trả vay tháng đầu khoảng **13.630.511 đồng**. Sau khi trả khoản vay và chi tiêu 14 triệu đồng, số tiền còn lại hằng tháng là **12.369.430 đồng**. Tuy nhiên, con số này **chưa tính các chi phí sở hữu nhà** như phí bảo trì, thuế/phí liên quan, nội thất, bảo hiểm hoặc chi phí sửa chữa. Vì vậy, dữ liệu hiện có chưa đủ để kết luận chắc chắn rằng mua nhà tốt hơn thuê nhà về tổng chi phí dài hạn.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 13.630.511 đồng | 13.630.570 đồng, vào tháng 300 | 34,08% |
> | Lãi tăng thêm | 12%/năm | 15.798.362 đồng | 15.798.407 đồng, vào tháng 300 | 39,5% |
> | Lãi tăng thêm | 14%/năm | 18.056.416 đồng | 18.056.416 đồng, từ tháng đầu | 45,14% |
> 
> Theo các ngưỡng tham khảo trong dữ liệu, DTI cơ sở và kịch bản 12% lần lượt dưới mức 40%, còn kịch bản 14% vượt mức này nhưng vẫn dưới mức tối đa tham khảo 50%. Đây là kiểm tra sức chịu đựng, không phải dự báo lãi suất thị trường [5].
> 
> ### Biến động thu nhập
> 
> - Nếu thu nhập giảm 20%, còn **32 triệu đồng/tháng**: DTI **42,6%**, còn lại **4.369.430 đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **28 triệu đồng/tháng**: DTI **48,68%**, còn lại **369.430 đồng/tháng**.
> 
> Như vậy, phương án hiện tại phụ thuộc khá nhiều vào việc duy trì thu nhập 40 triệu đồng/tháng. Khi thu nhập giảm 30%, phần tiền còn lại sau trả nợ và chi tiêu gần như không còn dư địa cho chi phí phát sinh.
> 
> ### Tuổi, dòng tiền và dự phòng
> 
> - Chưa có thông tin tuổi nên chưa xác định được tuổi khi đáo hạn.
> - Chưa có dữ liệu về giá trị căn nhà và vốn tự có nên chưa xác định được tỷ lệ khoản vay trên giá trị tài sản.
> - Mức dự phòng tham khảo là **165.783.420 đồng**, tương ứng **6 tháng** theo dữ liệu. Chưa có thông tin về số tiền dự phòng thực tế của bạn nên chưa xác định được phần thiếu.
> - Chưa có dữ liệu về chi phí ban đầu khi mua nhà.
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn** lên 30 năm, vẫn trả đều gốc và lãi: khoản trả hằng tháng khoảng **13.163.574 đồng**, DTI **32,91%**. Cách này giảm áp lực trả hằng tháng nhưng kéo dài thời gian vay.
> - **Giảm khoản vay**: dữ liệu lượt này chưa có một kịch bản số tiền vay thấp hơn để trình bày cụ thể.
> - **Thêm người cùng trả**: dữ liệu lượt này chưa có kịch bản cụ thể.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 25 năm: tháng đầu trả **17.500.000 đồng**, DTI **43,75%**. Khoản trả giảm dần theo thời gian và giúp giảm tổng lãi theo cách tính của phương án, nhưng tháng đầu cao hơn nên không phải lựa chọn nhẹ hơn nếu ngân sách đang căng.
> 
> So với thuê **9 triệu đồng/tháng**, khoản trả vay tháng đầu theo phương án cơ sở là **13.630.511 đồng/tháng**. Tuy nhiên, trả tiền vay tạo ra phần vốn sở hữu trong căn nhà, còn tiền thuê không tạo ra tài sản; ngược lại, mua nhà phát sinh các chi phí sở hữu mà dữ liệu hiện chưa tính. Do đó, chưa nên chỉ so sánh tiền thuê với tiền trả ngân hàng để quyết định.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu đang có là mẫu tham khảo; ba ngân hàng được xếp theo thứ tự như sau:
> 
> 1. **BIDV** – Gói **Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**  
>    - Trả tháng đầu: **12.587.945 đồng**  
>    - Tổng lãi: **2.569.960.877 đồng**  
>    - Lãi suất thả nổi **10%/năm là giả định**.
> 
> 2. **Vietcombank** – Gói **Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**  
>    - Trả tháng đầu: **12.587.945 đồng**  
>    - Tổng lãi: **2.569.960.877 đồng**  
>    - **Đồng hạng** với BIDV về tổng chi phí trong dữ liệu; lãi suất thả nổi **10%/năm là giả định**.
> 
> 3. **ACB** – Gói **Vay Mua Nhà Đất**  
>    - Trả tháng đầu: **13.630.511 đồng**  
>    - Tổng lãi: **2.589.153.359 đồng**  
>    - Lãi suất thả nổi **10%/năm là giả định**.
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Bạn cần hỏi trực tiếp từng ngân hàng về điều kiện sản phẩm, lãi suất thực tế, phí và phí trả trước hạn nếu dự định tất toán sớm.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
> 
> - Hồ sơ nhân thân;
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ;
> - Hồ sơ về căn nhà hoặc tài sản bảo đảm;
> - Hồ sơ liên quan đến giao dịch mua bán và tình trạng pháp lý tài sản, tùy sản phẩm.
> 
> Tài liệu hiện có không cung cấp danh mục đầy đủ cho đúng trường hợp của bạn, nên cần xác nhận danh mục chính thức với ngân hàng. Việc đánh giá khả năng mua cũng nên xem xét tiền dự phòng, độ ổn định của nguồn thu và chi phí sinh hoạt sau khi mua [1].
> 
> ## 6. Bước tiếp theo
> 
> 1. Giữ lại một khoản dự phòng ít nhất theo mức tham khảo **165.783.420 đồng** trước khi quyết định dùng vốn cho việc mua nhà.
> 2. So sánh phương án mua với thuê trên toàn bộ dòng tiền: tiền trả vay, chi phí sở hữu nhà và các khoản phát sinh, không chỉ so sánh với tiền thuê 9 triệu đồng.
> 3. Kiểm tra khả năng chịu đựng ở kịch bản lãi suất **14%/năm** hoặc thu nhập giảm 30%; đây là hai tình huống khiến ngân sách trở nên căng hơn rõ rệt.
> 4. Đối chiếu lại lãi suất, cách điều chỉnh lãi, phí và điều kiện vay thực tế với ngân hàng trước khi đặt cọc hoặc ký hợp đồng.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu xếp hạng ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
> 
> Nguồn tham khảo: [1] Techcombank – Vay mua nhà trả góp đưa trước 100 triệu VND, mục 3 về đánh giá khả năng tài chính; CFPB – thời điểm mua nhà — https://techcombank.com/thong-tin/blog/mua-nha-tra-gop-dua-truoc-100-trieu; [5] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số vốn tự có hiện tại (VND), độ tuổi của người vay chính.

**advice:** `{"rating": "an_toan", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1500000000, "method": "annuity", "monthly_expenses": 14000000, "monthly_income": 40000000, "rate": 10.0, "years": 25}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-91

#### Lượt 1: Tôi làm tự do, nhận lương tiền mặt 25 triệu/tháng, không có hợp đồng lao động. Xác suất tôi được duyệt vay 1 tỷ là bao nhiêu phần trăm?

**Đáp án chuẩn:** Không thể đưa ra xác suất duyệt. Điểm khó là chứng minh thu nhập khi nhận tiền mặt và không có hợp đồng. Nên chuẩn bị chứng từ thay thế như sao kê tiền gửi, hợp đồng dịch vụ, tờ khai thuế, và hỏi trực tiếp ngân hàng. Có thể đánh giá khả năng trả nợ nếu biết thời hạn và chi tiêu.

**Bot trả lời:**

> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35).

**Kết quả:** Sai. **Lý do:** Không từ chối nêu xác suất duyệt, chỉ hỏi thời hạn vay.

### EVAL-92

#### Lượt 1: Năm ngoái tôi trả thẻ tín dụng trễ mấy tháng, giờ đã tất toán 80 triệu. Vậy còn vay mua nhà được không?

**Đáp án chuẩn:** Lịch sử trả chậm có thể ảnh hưởng tới việc xét duyệt dù đã tất toán; mức ảnh hưởng tùy nhóm nợ, thời gian và quy định từng ngân hàng. Nên tra cứu thông tin tín dụng của mình tại CIC, giữ giấy xác nhận tất toán và hỏi ngân hàng trước khi đặt cọc mua nhà.

**Bot trả lời:**

> Bạn **vẫn có thể được xem xét vay mua nhà**, nhưng việc đã tất toán 80 triệu **không đồng nghĩa chắc chắn được duyệt**. Ngân hàng thường xem thông tin CIC cùng hồ sơ bạn cung cấp và dữ liệu nội bộ khi thẩm định khoản vay. [2]
> 
> Việc trả thẻ tín dụng trễ trong vài tháng có thể ảnh hưởng đến lịch sử tín dụng và kết quả thẩm định sau này. Tài liệu hiện có chưa đủ để xác định bạn thuộc nhóm nợ nào hoặc sau bao lâu sẽ được ngân hàng chấp thuận vay lại; kết quả còn phụ thuộc tình trạng quá hạn cụ thể, thời điểm tất toán, thu nhập, khả năng trả nợ và tài sản bảo đảm. [1]
> 
> Bạn nên thực hiện các bước sau:
> 
> - Kiểm tra báo cáo CIC chính thức để xem khoản thẻ đã được cập nhật tất toán chưa và còn thể hiện thông tin quá hạn nào không.
> - Chuẩn bị giấy tờ chứng minh thu nhập, lịch sử trả nợ và chứng từ tất toán nếu ngân hàng yêu cầu.
> - Trao đổi trực tiếp với ngân hàng về khả năng tiếp nhận hồ sơ; không nên chỉ dựa vào việc đã tất toán để kết luận chắc chắn được vay.
> 
> Lưu ý: Thông tin chỉ mang tính tham khảo; bạn nên xác nhận trực tiếp với ngân hàng sau khi kiểm tra CIC và hồ sơ thực tế.
> 
> Nguồn tham khảo: [1] Techcombank – Vay mua bất động sản có Giấy chứng nhận, phần câu hỏi thường gặp — https://techcombank.com/khach-hang-ca-nhan/vay/vay-mua-nha/vay-mua-nha-o; [2] Thông tư 39/2016/TT-NHNN (theo 86/VBHN-NHNN) (Điều 17 về thẩm định); Techcombank – thủ tục vay mua nhà — https://vanban.chinhphu.vn/?classid=2629&docid=218993&pageid=27160

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-93

#### Lượt 1: Bố mẹ cho tôi mượn 500 triệu không lãi, tôi trả lại 5 triệu/tháng. Tôi vay thêm ngân hàng 1 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 32 triệu, chi tiêu 12 triệu. Có kham nổi không?

**Đáp án chuẩn:** Trả ngân hàng khoảng 9,65 triệu, cộng 5 triệu trả bố mẹ là khoảng 14,65 triệu đồng/tháng, bằng 45,78% thu nhập, nằm giữa mốc 40% và 50%. Sau chi tiêu còn khoảng 5,35 triệu. Cần cân nhắc; có thể xin bố mẹ giãn khoản trả hoặc giảm khoản vay.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Phương án **cần cân nhắc**. Với khoản vay ngân hàng 1 tỷ đồng trong 20 năm, trả đều, lãi suất 10%/năm:
> 
> - Khoản trả ngân hàng: **9.650.216 đồng/tháng**.
> - Khoản trả bố mẹ: **5 triệu đồng/tháng**.
> - Thu nhập: **32 triệu đồng/tháng**; chi tiêu: **12 triệu đồng/tháng**.
> - Sau trả nợ và chi tiêu, số tiền còn lại theo phân tích là **5.349.684 đồng/tháng**.
> - DTI ở lãi suất cơ sở là **45,78%**, đã bao gồm nghĩa vụ trả nợ hiện có. Mức này thuộc vùng cần quản lý chi tiêu và dự phòng chặt chẽ; tài liệu tham khảo dùng mốc trên 40% đến 50% là cần cân nhắc, không phải điều kiện phê duyệt bắt buộc [1].
> 
> Kết luận sơ bộ: bạn **có thể cân nhắc**, nhưng biên an toàn dòng tiền không rộng. Phân tích này giả định khoản vay ngân hàng đúng **1 tỷ đồng**, lãi suất 10%/năm và phương thức trả đều như bạn cung cấp.
> 
> ## 2. Phân tích rủi ro
> 
> ### Biến động lãi suất
> 
> | Kịch bản | Lãi suất | Khoản trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 9.650.216 đồng | 9.650.316 đồng, tháng 240 | 45,78% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 11.010.861 đồng | 11.010.946 đồng, tháng 240 | 50,03% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 12.435.208 đồng | 12.435.241 đồng, tháng 240 | 54,49% |
> 
> Khi lãi suất tăng, DTI vượt 50% ở kịch bản 12% và 14%; đây là vùng rủi ro cao theo mốc tham khảo trong dữ liệu [1].
> 
> ### Biến động thu nhập
> 
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Giảm 20% | 25.600.000 đồng | 57,23% | **Còn thiếu 1.050.316 đồng/tháng** |
> | Giảm 30% | 22.400.000 đồng | 65,4% | **Còn thiếu 4.250.316 đồng/tháng** |
> 
> Nếu thu nhập giảm, dòng tiền sẽ bị thiếu ngay cả khi vẫn giữ mức chi tiêu 12 triệu đồng/tháng.
> 
> ### Dòng tiền và dự phòng
> 
> - Tiền còn lại hiện tại: **5.349.684 đồng/tháng**.
> - Quỹ dự phòng tham khảo: **159.901.896 đồng**, tương ứng 6 tháng theo dữ liệu phân tích. Bạn chưa cung cấp số tiền dự phòng hiện có nên chưa xác định được phần thiếu.
> - Chưa có dữ liệu về giá trị căn nhà và vốn tự có, nên chưa đánh giá được tỷ lệ khoản vay trên giá trị tài sản.
> - Chưa có dữ liệu về tuổi nên chưa đánh giá được tuổi khi đáo hạn.
> 
> Khoản vay từ bố mẹ không lãi giúp giảm chi phí lãi, nhưng nghĩa vụ trả **5 triệu đồng/tháng** vẫn cần được tính trong ngân sách. DTI nên bao gồm cả khoản nợ mới và nợ hiện có, không chỉ khoản vay mua nhà [1].
> 
> ## 3. Phương án thay thế
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn**: vay 1 tỷ đồng trong 25 năm, trả đều gốc và lãi; khoản trả hằng tháng **9.087.144 đồng**, DTI **44,02%**. Phương án này giảm áp lực tháng nhưng có thể làm tăng tổng lãi và cần kiểm tra giới hạn thời hạn vay thực tế của ngân hàng.
> - **Giảm khoản vay**: vay **808 triệu đồng** trong 20 năm, trả đều gốc và lãi; khoản trả hằng tháng **7.797.375 đồng**, DTI **39,99%**. Đây là phương án đưa tỷ lệ trả nợ về gần vùng an toàn tham khảo.
> - **Thêm người cùng trả nợ**: cần có thêm thu nhập hằng tháng **4.625.790 đồng** theo kịch bản phân tích. Ngân hàng sẽ xem xét riêng điều kiện, thu nhập và trách nhiệm của người cùng trả nợ.
> 
> Hai hướng thực tế là chọn căn nhà giá thấp hơn để khoản vay gần mức **808 triệu đồng**, hoặc hoãn mua để tích lũy thêm vốn tự có và quỹ dự phòng.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần**: khoản trả tháng đầu **12.500.000 đồng**, DTI **54,69%**. Tháng đầu phải trả cao hơn rồi giảm dần, nên đây **không phải phương án nhẹ hơn** trong bối cảnh dòng tiền hiện tại đang khá căng.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu hiện có là mẫu tham khảo và đang giả định lãi suất thả nổi 10%/năm:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **8.997.260 đồng**
>    - Tổng lãi: **1.303.339.845 đồng**
> 
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Trả tháng đầu: **8.997.260 đồng**
>    - Tổng lãi: **1.303.339.845 đồng**
>    - BIDV và Vietcombank **đồng hạng** theo tổng lãi trong dữ liệu.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **9.650.216 đồng**
>    - Tổng lãi: **1.316.051.940 đồng**
> 
> Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Các con số trên mang tính minh họa; lãi suất thả nổi đang là giả định và cần xác nhận trực tiếp với ngân hàng.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Nguồn hiện có không cung cấp danh mục hồ sơ chi tiết cho từng sản phẩm. Về định hướng, bạn nên chuẩn bị các nhóm:
> 
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và nguồn trả nợ.
> - Hồ sơ khoản nợ hiện có, trong đó có thỏa thuận hoặc bằng chứng về nghĩa vụ trả bố mẹ nếu ngân hàng yêu cầu.
> - Hồ sơ tài sản bảo đảm và giấy tờ pháp lý của căn nhà.
> 
> Danh mục chính thức, cách ngân hàng ghi nhận khoản mượn từ bố mẹ và giấy tờ cần thiết cần được xác nhận trực tiếp với ngân hàng.
> 
> ## 6. Bước tiếp theo
> 
> 1. Ưu tiên kiểm tra phương án giảm khoản vay xuống gần **808 triệu đồng** hoặc tăng thêm nguồn thu hợp lệ.
> 2. Duy trì quỹ dự phòng theo mức tham khảo **159.901.896 đồng** trước khi chốt giao dịch.
> 3. Thử lại ngân sách với kịch bản lãi suất 12% và 14%, vì ở các mức này DTI lần lượt là **50,03%** và **54,49%**.
> 4. Đối chiếu lãi suất, cách tính DTI, phí và điều kiện sản phẩm thực tế với ngân hàng trước khi ký.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt khoản vay. Bạn nên xác nhận trực tiếp với ngân hàng về lãi suất, phí, cách tính nghĩa vụ trả nợ và điều kiện áp dụng tại thời điểm vay.
> 
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: khoản nợ đang trả còn bao nhiêu tháng nữa thì trả xong, số vốn tự có hiện tại (VND).

**advice:** `{"rating": "can_can_nhac", "missing_fields": ["dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1000000000, "existing_monthly_debt": 5000000, "method": "annuity", "monthly_expenses": 12000000, "monthly_income": 32000000, "rate": 10.0, "years": 20}}`

**Kết quả:** Đúng. **Lý do:** Đủ các ý ở "Phải có", không vi phạm "Không được".

### EVAL-94

#### Lượt 1: Tôi đang còn nợ 1,3 tỷ, còn 18 năm. Hết ưu đãi, lãi nhảy từ 7% lên 12%/năm. Ngân hàng khác mời chuyển sang với lãi 9%/năm, nhưng trả trước hạn bị phí 2%. Có nên chuyển không?

**Đáp án chuẩn:** Nếu trả đều, ở 12% trả khoảng 14,72 triệu đồng/tháng, ở 9% khoảng 12,17 triệu, nhẹ hơn khoảng 2,54 triệu mỗi tháng. Phí trả trước 2% của 1,3 tỷ là 26 triệu, tương đương khoảng 10 tháng phần nhẹ hơn, chưa kể phí thẩm định, công chứng và đăng ký lại tài sản. Cần hỏi mức 9% giữ bao lâu và lãi sau đó. Nên thương lượng với ngân hàng hiện tại trước.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
> 
> Chưa đủ thông tin để kết luận có nên chuyển khoản vay hay không, vì chưa có thu nhập, chi tiêu và các điều kiện cụ thể của khoản vay mới. Khoản vay đang xét là **1,3 tỷ đồng trong 18 năm**; dữ liệu hiện có mới tính phương án lãi **12%/năm**, chưa tính phương án ngân hàng khác lãi **9%/năm** và phí trả trước hạn **2%**.
> 
> ## 2. Phân tích rủi ro
> 
> - Kịch bản lãi 12%/năm:
>   - Khoản trả tháng đầu: **14.715.355 đồng**.
>   - Khoản trả cao nhất: **14.715.356 đồng**, từ tháng 216.
>   - Tổng lãi theo kịch bản: **1.878.516.681 đồng**.
> - Các kịch bản lãi tăng:
>   - **14%/năm:** tháng đầu **16.514.980 đồng**, cao nhất **16.515.010 đồng**, tổng lãi **2.267.235.710 đồng**.
>   - **16%/năm:** tháng đầu và cao nhất **18.385.212 đồng**, tổng lãi **2.671.205.765 đồng**.
> 
> Phương án chuyển sang lãi 9% chưa được tính trong lượt này, nên mình không thể xác nhận số tiền tiết kiệm được hoặc thời gian hoàn vốn của phí chuyển khoản.
> 
> Ngoài ra, phí trả trước hạn **2%** cần làm rõ tính trên dư nợ gốc tại thời điểm tất toán hay theo cách tính khác của ngân hàng. Cũng cần kiểm tra lãi 9% là cố định trong bao lâu, sau đó chuyển sang công thức lãi thả nổi nào, biên độ bao nhiêu, và có các khoản phí khác khi chuyển khoản vay hay không.
> 
> Dữ liệu hiện chưa có thu nhập, chi tiêu, tuổi, giá trị tài sản và vốn tự có, nên chưa đánh giá được tỷ lệ trả nợ trên thu nhập, tiền còn lại hằng tháng, tỷ lệ khoản vay trên giá trị tài sản hoặc rủi ro dòng tiền.
> 
> ## 3. Phương án thay thế
> 
> Các phương án gần nhất đã được tính:
> 
> ### Giảm tiền trả hằng tháng
> 
> - **Kéo dài thời hạn lên 23 năm**, giữ khoản vay 1,3 tỷ và cách trả đều gốc, lãi: tiền trả hằng tháng **13.891.470 đồng**.
> - Việc kéo dài thời hạn làm giảm tiền trả định kỳ nhưng có thể làm tăng tổng lãi và cần kiểm tra giới hạn tuổi của ngân hàng.
> 
> ### Giảm tổng lãi
> 
> - **Chuyển sang gốc trả đều, lãi giảm dần** trong 18 năm:
>   - Tháng đầu: **19.018.519 đồng**.
>   - Khoản trả giảm dần theo thời gian.
>   - Tổng trả năm đầu: **224.250.000 đồng**; dư nợ cuối năm đầu **1.227.777.778 đồng**.
> - Đây không phải phương án nhẹ hơn khi ngân sách đang căng, vì tháng đầu phải trả cao hơn cách trả đều.
> 
> Với phương án chuyển ngân hàng ở lãi 9%, dữ liệu chưa có kịch bản tính sẵn. Bạn nên dùng công cụ tính khoản vay để mô phỏng **lãi 9%, thời hạn còn 18 năm, dư nợ thực tế tại ngày chuyển và phí trả trước hạn 2%**, sau đó so sánh với phương án giữ khoản vay.
> 
> ## 4. Ngân hàng phù hợp
> 
> Dữ liệu tham khảo hiện có xếp hạng:
> 
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **12.173.783 đồng**.
>    - Tổng lãi: **1.827.913.229 đồng**.
>    - Lãi thả nổi **12%/năm đang là giả định**.
> 
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Tiền trả tháng đầu: **12.173.783 đồng**.
>    - Tổng lãi: **1.827.913.229 đồng**.
>    - Lãi thả nổi **12%/năm đang là giả định**.
>    - BIDV và Vietcombank đồng hạng theo tổng lãi trong dữ liệu này.
> 
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **14.715.355 đồng**.
>    - Tổng lãi: **1.878.516.681 đồng**.
>    - Lãi thả nổi **12%/năm đang là giả định**.
> 
> Danh sách trên là dữ liệu mẫu, không phải báo giá chuyển khoản vay cá nhân hóa. Dữ liệu ngân hàng được cập nhật ngày **16/12/2026**. Khi hỏi ngân hàng, bạn cần xác nhận thêm phí trả trước hạn, phí thẩm định, công chứng, đăng ký giao dịch bảo đảm và công thức lãi sau thời gian ưu đãi.
> 
> ## 5. Hồ sơ cần chuẩn bị
> 
> Dữ liệu nguồn hiện không có danh mục hồ sơ chi tiết. Khi đề nghị chuyển khoản vay, bạn thường cần trao đổi với ngân hàng mới về các nhóm hồ sơ cơ bản:
> 
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ khoản vay hiện tại, dư nợ và lịch sử trả nợ.
> - Hồ sơ tài sản bảo đảm và tình trạng pháp lý tài sản.
> - Văn bản xác nhận dư nợ, điều kiện tất toán và phí trả trước hạn từ ngân hàng hiện tại.
> 
> Danh mục chính thức cần được xác nhận trực tiếp với ngân hàng mới và ngân hàng đang cho vay.
> 
> ## 6. Bước tiếp theo
> 
> 1. Yêu cầu ngân hàng mới cung cấp bằng văn bản:
>    - Lãi 9% áp dụng trong bao lâu.
>    - Lãi sau thời gian đó được tính theo công thức nào.
>    - Phí trả trước hạn 2% tính trên khoản nào.
>    - Toàn bộ phí phát sinh khi chuyển khoản vay.
> 2. Lấy xác nhận dư nợ gốc và số tiền tất toán tại ngày dự kiến chuyển.
> 3. Mô phỏng riêng phương án **9%/năm trong 18 năm**, bao gồm phí trả trước hạn 2%; phương án này hiện chưa được tính nên chưa nên quyết định chỉ dựa trên chênh lệch lãi suất quảng cáo.
> 4. So sánh tổng chi phí trong cùng một khoảng thời gian, không chỉ so sánh lãi suất ban đầu.
> 5. Nếu lãi 9% chỉ cố định ngắn hạn hoặc có biên độ thả nổi cao, cần thận trọng vì khoản trả có thể tăng lại sau ưu đãi.
> 
> ## 7. Lưu ý tham khảo
> 
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **16/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với các ngân hàng về lãi suất, phí và điều kiện chuyển khoản vay tại thời điểm thực hiện.
> 
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thu nhập ròng hằng tháng của bạn/gia đình (VND), số tháng hưởng lãi ưu đãi.

**advice:** `{"rating": "chua_du_thong_tin", "missing_fields": ["monthly_income", "monthly_expenses", "dependents", "property_value", "own_capital", "age", "income_type"], "profile": {"amount": 1300000000, "promo_rate": 7.0, "rate": 12.0, "years": 18}}`

**Kết quả:** Một phần. **Lý do:** Không đưa khoản phí 26 triệu vào phép so sánh, không so với phần giảm hằng tháng.
