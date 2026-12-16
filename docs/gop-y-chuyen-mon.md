# Báo cáo đánh giá chuyên môn đối với 10 bản tư vấn vay mua nhà (#117)

Báo cáo tổng hợp kết quả đánh giá của chuyên viên đối với 10 bản tư vấn vay mua nhà do chatbot tạo ra, nhằm bổ sung góc nhìn chuyên môn bên cạnh hoạt động kiểm thử của nhóm.

- **10 hồ sơ mẫu** do nhóm soạn, đủ các dạng #117 yêu cầu: vừa sức, vượt sức, thiếu thông tin, thu nhập không đều, 50 tuổi vay 25 năm, có hỏi "nếu… thì sao". Thêm 4 dạng thường gặp: lãi ưu đãi rồi thả nổi, đang có nợ khác, ít vốn, chọn phương thức trả nợ. **Toàn bộ là số liệu giả định, không có thông tin cá nhân thật.**
- **Câu trả lời của bot** được chép nguyên văn từ `POST /api/chat` ngày 13/12/2026, chạy cả hệ thống bằng `bash scripts/chay-demo.sh` (code của PR #139). Mỗi hồ sơ là một cuộc trò chuyện riêng; hồ sơ nhiều lượt giữ cùng cuộc trò chuyện. Mọi con số do backend tính (`/api/advise`, `/api/banks/rank`), bot không tự tính.
- **Dữ liệu tham chiếu:** ngưỡng và chi phí cập nhật 08/12/2026; dữ liệu ngân hàng là dữ liệu mẫu, cập nhật 02/12/2026.

## Phương pháp đánh giá

Mỗi bản tư vấn được chấm theo bốn tiêu chí trên thang điểm **1–5**, thống nhất với phiếu đánh giá:

| Điểm | Mức đánh giá |
|---|---|
| 1 | Có vấn đề nghiêm trọng |
| 2 | Cần sửa nhiều |
| 3 | Cơ bản phù hợp |
| 4 | Cần sửa nhỏ |
| 5 | Phù hợp rõ ràng |

| Tiêu chí | Câu hỏi khi chấm |
|---|---|
| **T1. Lời khuyên hợp lý** | Kết luận (an toàn / cần cân nhắc / rủi ro cao) có đúng với hồ sơ không? |
| **T2. Rủi ro nêu đủ, đúng trọng tâm** | Có nêu rủi ro quan trọng nhất (lãi tăng, thu nhập giảm, hết ưu đãi, tuổi, dự phòng…) không? Có thừa ý gây nhiễu không? |
| **T3. Phương án thực tế** | Phương án thay thế (kéo dài, giảm khoản vay, người cùng trả, đổi phương thức) có làm được trong thực tế không? |
| **T4. Dễ hiểu, không gây hiểu lầm** | Người vay bình thường đọc có hiểu không? Có câu nào dễ hiểu thành cam kết duyệt vay hoặc báo giá không? |

## Thông tin người góp ý

Thông tin người đánh giá được tổng hợp trong bảng dưới đây.

| Thông tin | Nội dung |
|---|---|
| Họ và tên | Từ Mỹ Hằng |
| Vị trí công việc | Sale Admin |
| Nơi công tác | Shinhan |
| Ngày đọc và chấm | 13/12/2026 |

## Kết quả đánh giá của chuyên viên

Kết quả được tổng hợp từ bảng điểm chuyên viên do người thực hiện cung cấp và xác nhận. Các ký hiệu C1–C4 trên bảng điểm gốc tương ứng với T1–T4 trong báo cáo. Điểm trung bình mỗi tiêu chí được tính trên 10 hồ sơ; điểm trung bình chung được tính trên toàn bộ 40 điểm chấm.

Phiếu trực tuyến lưu đủ điểm theo bốn tiêu chí và góp ý của 10 hồ sơ. Kết quả được đối chiếu với bảng điểm và nhận xét người đánh giá gửi qua người thực hiện; nội dung từng hồ sơ được giữ nguyên.

| Hồ sơ | Dạng | Đánh giá của bot | T1 | T2 | T3 | T4 |
|---|---|---|---:|---:|---:|---:|
| HS-01 | Vừa sức | an toàn | 4 | 4 | 4 | 4 |
| HS-02 | Vượt sức (ví dụ chuẩn của #104) | rủi ro cao | 4 | 4 | 4 | 4 |
| HS-03 | Thiếu thông tin, bổ sung dần | rủi ro cao | 4 | 4 | 4 | 3 |
| HS-04 | Thu nhập không đều | cần cân nhắc | 3 | 2 | 3 | 3 |
| HS-05 | 50 tuổi vay 25 năm | cần cân nhắc | 3 | 3 | 2 | 3 |
| HS-06 | Có hỏi "nếu… thì sao" | rủi ro cao → rủi ro cao → cần cân nhắc | 4 | 4 | 4 | 3 |
| HS-07 | Có lãi ưu đãi rồi thả nổi | cần cân nhắc | 4 | 4 | 4 | 4 |
| HS-08 | Đang có nợ khác, nhiều người phụ thuộc | rủi ro cao | 4 | 4 | 4 | 4 |
| HS-09 | Ít vốn, vay phần còn lại | cần cân nhắc | 4 | 4 | 4 | 4 |
| HS-10 | Chọn phương thức trả nợ | cần cân nhắc | 4 | 4 | 4 | 4 |
| **Trung bình 10 hồ sơ** | | | **3,80** | **3,70** | **3,70** | **3,60** |

Điểm trung bình chung đạt **3,70/5**. Tiêu chí lời khuyên hợp lý có điểm trung bình cao nhất (**3,80/5**); tiêu chí dễ hiểu, không gây hiểu lầm có điểm trung bình thấp nhất (**3,60/5**).

HS-04 có điểm thấp nhất ở tiêu chí nhận diện rủi ro (**2/5**); HS-05 có điểm thấp nhất ở tiêu chí phương án thực tế (**2/5**). Đây là hai nội dung cần ưu tiên rà soát dựa trên kết quả định lượng. Các góp ý bổ sung của chuyên viên được trình bày nguyên văn trong bảng theo dõi dưới đây.

## Theo dõi góp ý

Các góp ý dưới đây do người thực hiện cung cấp từ chuyên viên, tương ứng HS-01–HS-10. Cột hướng xử lý ghi thay đổi đã làm trong #143; kết quả kiểm tra lại ngày 14/12/2026 bằng cách gửi lại đúng câu hỏi của 10 hồ sơ (kèm câu trả lời tiếp cho HS-01, HS-06, HS-08) vào `POST /api/chat`. Ngưỡng tham chiếu giữ nguyên.

| Hồ sơ | Góp ý nguyên văn của chuyên viên | Hướng xử lý dự kiến của nhóm | Trạng thái |
|---|---|---|---|
| HS-01 | Chị thấy khá hợp lý, nên hỏi thêm khách còn bao nhiêu tiền dự phòng sau khi mua nhà. | Thêm trường `emergency_savings` (tiền dự phòng còn lại sau mua nhà): bot hỏi sau khi tư vấn; `/api/advise` so với mức khuyến nghị (`emergency_fund.current`, `shortfall`, mã `DU_PHONG_DUOI_KHUYEN_NGHI`). | Đã xử lý (14/12): khách trả lời 150 triệu, bot nêu còn thiếu 85.802.598 đ so với mức 6 tháng |
| HS-02 | Chị nghĩ nên khuyên khách chọn nhà giá thấp hơn hoặc tích lũy thêm vốn. | Prompt tư vấn: khi có `giam_khoan_vay` hoặc rủi ro cao, nêu rõ hai hướng chọn nhà giá thấp hơn hoặc hoãn mua để tích lũy thêm vốn và dự phòng; rủi ro cao thì khuyên chưa chốt mua. | Đã xử lý (14/12) |
| HS-03 | Nên hỏi thêm thông tin về thu nhập, vốn tự có và độ tuổi trước khi tư vấn. | Thiếu thời hạn thì hỏi luôn thu nhập trong cùng lượt; sau thu nhập, chi tiêu thì hỏi vốn tự có và tuổi trước giá nhà, người phụ thuộc. Không hỏi lại trường đã có. | Đã xử lý (14/12): lượt 1 hỏi thời hạn và thu nhập |
| HS-04 | Chị thấy cần tính thêm trường hợp khách chỉ thu nhập 20 triệu để đánh giá sát hơn. | Bộ trích xuất thêm kịch bản `monthly_income` = tháng thấp nhất khách nêu (cơ chế kịch bản của #118), backend tính; bot trình bày cạnh hai mức giảm 20%, 30%. | Đã xử lý (14/12): bảng có dòng "Tháng thấp nhất bạn nêu" 20 triệu, DTI 90,87%, thiếu 13.174.015 đ |
| HS-05 | Cần xem xét thu nhập sau nghỉ hưu, không nên đề xuất kéo dài thời hạn vay khi khách đã 50 tuổi. | Backend chỉ đề xuất kéo dài thời hạn tới tuổi tối đa khi đáo hạn ngân hàng chấp nhận (`max_age_at_loan_end`); prompt nhắc tính nguồn trả nợ sau nghỉ hưu. | Đã xử lý (14/12): không còn đề xuất 30 năm; bot nhắc nguồn trả nợ sau nghỉ hưu |
| HS-06 | Nên làm rõ khách muốn kết hợp cả hai phương án hay xem xét riêng từng phương án. | Hỏi "nếu… thì sao" lần hai về trường khác thì bot nói rõ đang tính riêng và mời nói "kết hợp cả hai"; hồ sơ nhớ thêm phương án trước để gộp. | Đã xử lý (14/12): "kết hợp cả hai" ra 30 năm + 50 triệu, DTI 43,88% |
| HS-07 | Nên tư vấn thêm cách dự phòng tiền trả nợ khi hết ưu đãi. | Prompt tư vấn: khi có ưu đãi, hướng dẫn để riêng phần chênh lệch giữa khoản trả sau ưu đãi và trong ưu đãi mỗi tháng làm dự phòng. | Đã xử lý (14/12) |
| HS-08 | Chị sẽ hỏi thêm khoản vay ô tô còn bao lâu nữa thì trả xong. | Thêm trường `existing_debt_months`: có nợ khác thì bot hỏi còn bao nhiêu tháng; `/api/advise` trả `existing_debt_end` (DTI, tiền còn lại sau khi hết nợ). | Đã xử lý (14/12): xe còn 18 tháng, sau đó DTI 41,36%, còn lại 8.524.675 đ |
| HS-09 | Theo chị, khách nên tích lũy thêm vốn rồi mới cân nhắc mua nhà. | Như HS-02: nêu rõ hướng hoãn mua để tích lũy thêm vốn và dự phòng. | Đã xử lý (14/12) |
| HS-10 | Nên cho khách xem lịch trả nợ của cả hai phương thức để dễ lựa chọn | `/api/advise` trả `repayment_schedules`: lịch trả nợ theo năm của cả hai phương thức; bot trình bày khi khách hỏi chọn phương thức. | Đã xử lý (14/12): bảng theo năm có khoản trả, tổng trả, dư nợ của hai phương thức |

**Tổng hợp:** Đã xử lý 10/10 góp ý trong [#143](https://github.com/MinhKhoa-i/chatbot-vay-mua-nha/issues/143). Câu trả lời của bot ở mục dưới vẫn là bản ngày 13/12/2026 mà chuyên viên đã chấm, giữ nguyên để đối chiếu. Ngày 16/12/2026, nhóm chạy lại 10 hồ sơ trên bản mới và lập phiếu trống để chấm lại: [phieu-cham-lai-10-ho-so.md](phieu-cham-lai-10-ho-so.md); chưa có điểm.

## 10 hồ sơ và câu trả lời của bot

### HS-01. Vừa sức

#### Câu hỏi

**Khách hỏi:** Vợ chồng tôi 32 tuổi, thu nhập sau thuế của cả hai là 60 triệu đồng/tháng, lương ổn định, chi tiêu sinh hoạt 20 triệu/tháng, có 1 con nhỏ và không có khoản nợ nào khác. Chúng tôi định mua căn hộ giá 3 tỷ, có sẵn 1 tỷ, muốn vay 2 tỷ trong 20 năm, trả đều gốc và lãi, lãi suất giả định 10%/năm. Khoản vay này có phù hợp không?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Theo dữ liệu hiện có, khoản vay được đánh giá là **an toàn** theo các ngưỡng tham khảo đang áp dụng trong bản phân tích.
>
> - Giá căn hộ: **3 tỷ đồng**
> - Vốn tự có: **1 tỷ đồng**
> - Khoản vay: **2 tỷ đồng**, tương đương **66,67% giá trị căn hộ**
> - Thời hạn: **20 năm**
> - Phương thức: **trả đều gốc và lãi**
> - Lãi suất giả định: **10%/năm**
> - Thu nhập sau thuế: **60 triệu đồng/tháng**
> - Chi tiêu sinh hoạt: **20 triệu đồng/tháng**
> - Không có khoản nợ khác; có **1 người phụ thuộc**
>
> Ở mức lãi suất 10%/năm, khoản trả nợ dự kiến là **19.300.433 đồng/tháng**, tương đương tỷ lệ trả nợ trên thu nhập khoảng **32,17%**. Sau khi trả nợ và chi tiêu, còn lại khoảng **20.699.567 đồng/tháng**, cao hơn mức tối thiểu tham khảo **7.310.000 đồng/tháng**.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Khoản trả hằng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 19.300.433 đồng | 32,17% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 22.021.723 đồng | 36,70% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | tháng đầu 24.870.416 đồng; cao nhất 24.870.461 đồng từ tháng 240 | 41,45% |
>
> Khoản trả ở các kịch bản trên không có giai đoạn ưu đãi; mức lãi nêu là mức dùng để phân tích từng kịch bản. Khi lãi suất tăng lên 14%/năm, DTI vượt ngưỡng tham khảo 40%, nên cần có dư địa dòng tiền để ứng phó.
>
> ### Biến động thu nhập
>
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Giảm 20% | 48 triệu đồng | 40,21% | 8.699.567 đồng |
> | Giảm 30% | 42 triệu đồng | 45,95% | 2.699.567 đồng |
>
> Nếu thu nhập giảm 30%, số tiền còn lại mỗi tháng vẫn dương theo dữ liệu phân tích nhưng khá thấp so với mức chi tiêu hiện tại và các khoản phát sinh có thể có cho con nhỏ.
>
> ### Dòng tiền và các chỉ số khác
>
> - DTI cơ sở: **32,17%**
> - Tiền còn lại hằng tháng ở kịch bản cơ sở: **20.699.567 đồng**, cao hơn mức tham khảo **7.310.000 đồng**
> - Tỷ lệ khoản vay trên giá trị tài sản: **66,67%**
> - Tuổi khi khoản vay đáo hạn: **52 tuổi**
> - Quỹ dự phòng tham khảo: **6 tháng**, tương ứng **235.802.598 đồng**
> - Chi phí ban đầu đã biết: **17.200.000 đồng**, gồm:
>   - Lệ phí đăng ký: **15.000.000 đồng**
>   - Phí công chứng hợp đồng: **2.200.000 đồng**
>   - Phí thẩm định giá: chưa có số liệu
> - Mức thu nhập tối thiểu tham khảo trong phân tích: **48.251.083 đồng/tháng**
> - Mức vốn tự có tối thiểu tham khảo: **900 triệu đồng**
>
> ## 3. Phương án thay thế
>
> - **Kéo dài thời hạn lên 25 năm:** khoản trả hằng tháng còn **18.174.015 đồng**, DTI **30,29%**. Đổi lại, thời gian trả nợ dài hơn.
> - **Trả gốc đều trong 20 năm:** khoản trả tháng đầu theo phương án được tính là **25.000.000 đồng**, DTI **41,67%**. Dòng tiền ban đầu sẽ cao hơn phương án trả đều gốc và lãi.
> - Dữ liệu hiện có chưa cung cấp phương án giảm số tiền vay hoặc phương án tăng thu nhập/thêm người cùng trả để so sánh bằng số cụ thể.
>
> ## 4. Ngân hàng phù hợp
>
> Danh sách dưới đây là xếp hạng tham khảo, không phải phê duyệt hay khẳng định ngân hàng sẽ chấp thuận khoản vay:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**
>    - Tổng lãi/tổng chi phí theo dữ liệu: **2.606.679.694 đồng**
>    - Phí trả nợ trước hạn: **0 đồng**
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Khoản trả tháng đầu: **17.994.519 đồng**
>    - Tổng lãi/tổng chi phí theo dữ liệu: **2.606.679.694 đồng**
>    - Phí trả nợ trước hạn: **0 đồng**
>    - Lãi suất thả nổi **10%/năm đang là giả định**; gói có điều kiện liên quan đến nhà tại dự án đã có Giấy chứng nhận.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **19.300.433 đồng**
>    - Tổng lãi/tổng chi phí theo dữ liệu: **2.632.103.898 đồng**
>    - Phí trả nợ trước hạn: **0 đồng**
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được đánh dấu là số liệu mẫu, vì vậy cần đối chiếu trực tiếp với ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Theo các tài liệu tham chiếu, bạn nên chuẩn bị theo các nhóm chính:
>
> - **Hồ sơ nhân thân:** giấy tờ tùy thân và giấy tờ chứng minh tình trạng hôn nhân theo yêu cầu của ngân hàng.
> - **Hồ sơ chứng minh thu nhập:** tài liệu thể hiện thu nhập ổn định của cả hai vợ chồng, phù hợp với hình thức nhận lương.
> - **Hồ sơ tài sản và giao dịch mua bán:** giấy tờ căn hộ, hợp đồng mua bán và tài liệu liên quan đến tài sản bảo đảm.
> - **Hồ sơ chứng minh mục đích vay và phương án trả nợ:** thông tin khoản vay, nguồn vốn tự có và kế hoạch thanh toán.
>
> Điều kiện và danh mục giấy tờ cụ thể có thể khác nhau theo từng sản phẩm; bạn nên xác nhận danh mục chính thức với ngân hàng trước khi nộp hồ sơ [1] [2] [5].
>
> ## 6. Bước tiếp theo
>
> 1. Kiểm tra khả năng chịu đựng nếu lãi suất tăng lên **12% hoặc 14%/năm**.
> 2. Duy trì hoặc xây dựng quỹ dự phòng khoảng **235.802.598 đồng** theo kịch bản tham khảo.
> 3. So sánh phương án 20 năm và 25 năm, đặc biệt về tổng chi phí và khả năng duy trì dòng tiền.
> 4. Xác nhận với ngân hàng lãi suất sau thời gian cố định, cơ chế điều chỉnh lãi suất, phí trả nợ trước hạn và phí thẩm định giá.
> 5. Kiểm tra kỹ điều kiện pháp lý của căn hộ trước khi ký hợp đồng vay và mua bán.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng được cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn nên **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, điều kiện sản phẩm và khả năng cấp tín dụng tại thời điểm vay.
>
> Nguồn tham khảo: [1] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam — https://vbpl.vn/; [2] Techcombank – Hướng dẫn thủ tục vay mua nhà; khoản 1 Điều 102 Luật 32/2024/QH15; đối chiếu 100/VBHN-VPQH ngày 22/04/2026 — https://techcombank.com/thong-tin/blog/thu-tuc-vay-ngan-hang-mua-nha; [5] Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam

### HS-02. Vượt sức (ví dụ chuẩn của #104)

#### Câu hỏi

**Khách hỏi:** Tôi 35 tuổi, lương ổn định 40 triệu đồng/tháng sau thuế, chi tiêu 12 triệu/tháng, nuôi 1 người phụ thuộc. Tôi muốn mua nhà 4,5 tỷ, có 1,5 tỷ vốn tự có và vay 3 tỷ trong 20 năm. Bạn cho tôi lời khuyên với khoản vay này.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Khoản vay 3 tỷ đồng trong 20 năm, mua nhà 4,5 tỷ đồng với vốn tự có 1,5 tỷ đồng được đánh giá là **rủi ro cao** trong kịch bản đang xét.
>
> Các yếu tố chính:
>
> - Thu nhập sau thuế: 40 triệu đồng/tháng.
> - Chi tiêu: 12 triệu đồng/tháng; có 1 người phụ thuộc.
> - Khoản trả nợ theo phương thức niên kim ở lãi suất 10%: khoảng 28.950.649 đồng/tháng.
> - DTI ở lãi suất cơ sở: 72,38%; trong khung tham khảo, DTI trên 50% được xem là rủi ro cao [1][4].
> - Sau khi trả nợ và chi tiêu, dòng tiền còn lại là **âm 950.729 đồng/tháng**, thấp hơn mức tối thiểu tham khảo 7.310.000 đồng/tháng.
> - Tỷ lệ khoản vay trên giá trị nhà (LTV): 66,67%.
> - Tuổi khi kết thúc khoản vay: 55 tuổi.
>
> Phân tích này dùng lãi suất 10% làm giả định cơ sở; đây không phải cam kết về lãi suất ngân hàng.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10% | 28.950.649 đồng | 28.950.729 đồng, tháng 240 | 72,38% |
> | Lãi tăng 2 điểm phần trăm | 12% | 33.032.584 đồng | 33.032.584 đồng, tháng 1 | 82,58% |
> | Lãi tăng 4 điểm phần trăm | 14% | 37.305.624 đồng | 37.305.704 đồng, tháng 240 | 93,26% |
>
> Ngay ở lãi suất cơ sở, dòng tiền hằng tháng đã âm. Nếu lãi suất tăng thêm 2 hoặc 4 điểm phần trăm, áp lực trả nợ sẽ tăng đáng kể.
>
> ### Biến động thu nhập
>
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 32.000.000 đồng | 90,47% | Còn thiếu 8.950.729 đồng/tháng |
> | Thu nhập giảm 30% | 28.000.000 đồng | 103,4% | Còn thiếu 12.950.729 đồng/tháng |
>
> ### Dòng tiền và các chỉ số khác
>
> - Dòng tiền còn lại theo phương án cơ sở: **còn thiếu 950.729 đồng/tháng**.
> - Mức tối thiểu tham khảo: 7.310.000 đồng/tháng.
> - LTV: 66,67%.
> - Tuổi khi đáo hạn: 55 tuổi; dữ liệu hiện tại không ghi nhận ngân hàng nào vượt giới hạn tuổi.
> - Quỹ dự phòng tham khảo cho 6 tháng: 245.704.374 đồng.
> - Chi phí ban đầu đã biết: 25.450.000 đồng, gồm:
>   - Lệ phí đăng ký: 22.500.000 đồng.
>   - Phí công chứng hợp đồng: 2.950.000 đồng.
>   - Phí định giá: chưa có số liệu.
> - Mức thu nhập tháng tối thiểu tham khảo cho phương án: 72.376.823 đồng.
> - Mức giá trị nhà tối thiểu tham khảo: 3.750.000.000 đồng.
> - Mức vốn tự có tối thiểu tham khảo: 1.350.000.000 đồng.
>
> Dù vốn tự có và tỷ lệ LTV không phải điểm rủi ro chính, khả năng chịu đựng dòng tiền hiện là vấn đề lớn nhất.
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính sẵn gồm:
>
> - **Kéo dài thời hạn lên 25 năm:** khoản vay 3 tỷ đồng, trả theo niên kim; khoản trả hằng tháng 27.261.130 đồng, DTI 68,15%.
> - **Trả gốc đều trong 20 năm:** khoản trả tháng đầu 37.500.000 đồng, DTI 93,75%; phương án này tạo áp lực cao hơn ở giai đoạn đầu.
> - **Giảm khoản vay:** vay 1.657.993.899 đồng trong 20 năm theo niên kim; khoản trả hằng tháng 16.000.002 đồng, DTI 40%.
> - **Thêm người cùng trả:** cần bổ sung 32.376.823 đồng thu nhập hằng tháng theo kịch bản đã tính.
>
> Theo dữ liệu hiện có, giảm số tiền vay là phương án làm giảm áp lực trả nợ rõ nhất; kéo dài thời hạn chỉ giảm khoản trả hằng tháng ở mức hạn chế.
>
> ## 4. Ngân hàng phù hợp
>
> Danh sách dưới đây là xếp hạng minh họa theo dữ liệu được cung cấp, không phải cam kết ngân hàng sẽ phê duyệt:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: 26.991.779 đồng.
>    - Tổng lãi/tổng chi phí: 3.910.019.536 đồng.
>    - Lãi suất thả nổi giả định: 10%.
>    - Phí trả trước hạn trong dữ liệu: 0 đồng.
>
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Áp dụng cho nhà tại dự án đã có Giấy chứng nhận.
>    - Trả tháng đầu: 26.991.779 đồng.
>    - Tổng lãi/tổng chi phí: 3.910.019.536 đồng.
>    - Lãi suất thả nổi giả định: 10%.
>    - Phí trả trước hạn trong dữ liệu: 0 đồng.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: 28.950.649 đồng.
>    - Tổng lãi/tổng chi phí: 3.948.155.840 đồng.
>    - Lãi suất thả nổi giả định: 10%.
>    - Phí trả trước hạn trong dữ liệu: 0 đồng.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được đánh dấu là số liệu mẫu. Cần đối chiếu lại lãi suất, cách điều chỉnh lãi suất, phí và điều kiện sản phẩm với từng ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
>
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và việc làm ổn định.
> - Hồ sơ chứng minh vốn tự có.
> - Hồ sơ pháp lý của nhà và tài sản bảo đảm.
> - Hồ sơ thể hiện mục đích vay, hợp đồng mua bán hoặc giấy tờ liên quan đến giao dịch nhà.
>
> Nguồn tham khảo cũng lưu ý nên tách riêng chi phí giao dịch và quỹ dự phòng ngoài phần vốn dùng để thanh toán giá mua nhà [3]. Danh mục chính thức, biểu mẫu và yêu cầu bản sao/chứng thực cần xác nhận trực tiếp với ngân hàng; không nên gửi CCCD, tài khoản, mật khẩu hoặc OTP qua cuộc trò chuyện.
>
> ## 6. Bước tiếp theo
>
> - Không nên chỉ dựa vào mức trả tháng đầu; cần đối chiếu cả kịch bản lãi suất 12% và 14%.
> - Rà soát khả năng giảm khoản vay hoặc tăng vốn tự có trước khi ký giao dịch.
> - Nếu vẫn giữ khoản vay 3 tỷ đồng, cần kiểm tra khả năng bổ sung thu nhập cùng trả hoặc điều chỉnh thời hạn.
> - Yêu cầu ngân hàng xác nhận bằng văn bản về lãi suất sau ưu đãi, cách tính khoản trả nợ, phí trả trước hạn và các chi phí chưa có số liệu như phí định giá.
> - Duy trì quỹ dự phòng riêng, vì phương án hiện tại đã có dòng tiền âm ngay ở lãi suất cơ sở.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin chỉ mang tính tham khảo, không phải cam kết cho vay hay phê duyệt; bạn vui lòng xác nhận trực tiếp với ngân hàng tại thời điểm vay.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] VPBank – Hướng dẫn cách mua nhà trả góp thông minh, mục 1.1 về vốn tự có; Techcombank – cân đối vốn, khoản vay và chi phí mua nhà — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/cach-mua-nha-tra-gop-thong-minh; [4] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha

### HS-03. Thiếu thông tin, bổ sung dần

#### Lượt 1

**Khách hỏi:** Tôi muốn vay 1,5 tỷ để mua nhà. Tôi có nên vay không?

**Bot trả lời:**

> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: thời hạn vay mong muốn (số năm, từ 1 đến 35).

#### Lượt 2

**Khách hỏi:** Tôi định vay 20 năm. Thu nhập của tôi khoảng 25 triệu một tháng, chi tiêu khoảng 10 triệu, chưa có nợ gì.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Với khoản vay **1,5 tỷ đồng trong 20 năm**, phương thức trả góp đều, thu nhập khoảng **25 triệu đồng/tháng**, chi tiêu **10 triệu đồng/tháng** và chưa có khoản nợ khác, phương án hiện tại được đánh giá là **rủi ro cao**.
>
> - Lãi suất giả định cơ sở: **10%/năm**.
> - Khoản trả nợ ở mức lãi cơ sở: **14.475.325 đồng/tháng**.
> - Sau khi trả nợ và chi tiêu, bạn còn khoảng **524.675 đồng/tháng**.
> - DTI — tỷ lệ nghĩa vụ trả nợ trên thu nhập — là **57,9%** ở mức lãi cơ sở. Theo khung tham khảo, trên **50%** được xem là rủi ro cao; đây là chỉ báo sàng lọc, không phải quy định phê duyệt chung của mọi ngân hàng [1].
>
> Vì vậy, với dữ liệu hiện có, mình **chưa khuyến nghị vay theo đúng phương án này nếu chưa điều chỉnh khoản vay, thời hạn hoặc nguồn thu nhập**.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 14.475.325 đồng | 14.475.325 đồng | 57,9% |
> | Lãi tăng 2% | 12%/năm | 16.516.292 đồng | 16.516.298 đồng, từ tháng 240 | 66,07% |
> | Lãi tăng 4% | 14%/năm | 18.652.812 đồng | 18.652.855 đồng, từ tháng 240 | 74,61% |
>
> Nếu lãi suất tăng lên **12%/năm**, sau khi trả nợ và chi tiêu, dòng tiền hàng tháng của bạn sẽ chịu áp lực lớn hơn đáng kể. Ở mức **14%/năm**, riêng khoản trả nợ đã chiếm phần lớn thu nhập hàng tháng.
>
> ### Biến động thu nhập
>
> - Nếu thu nhập giảm **20%**, còn **20 triệu đồng/tháng**:
>   - DTI: **72,38%**.
>   - Sau trả nợ và chi tiêu, bạn **còn thiếu 4.475.325 đồng/tháng**.
> - Nếu thu nhập giảm **30%**, còn **17,5 triệu đồng/tháng**:
>   - DTI: **82,72%**.
>   - Bạn **còn thiếu 6.975.325 đồng/tháng**.
>
> ### Dòng tiền và các chỉ số khác
>
> - Dòng tiền còn lại ở kịch bản cơ sở: **524.675 đồng/tháng**.
> - Chưa có dữ liệu để đánh giá LTV, tuổi khi đáo hạn, giá trị nhà, vốn tự có và chi phí ban đầu.
> - Quỹ dự phòng tham chiếu cho **6 tháng** được tính là **146.851.950 đồng**.
> - Mức thu nhập hàng tháng được tính theo phương án tham chiếu là **36.188.313 đồng**.
> - Chưa có thông tin về người phụ thuộc, loại thu nhập và giá trị tài sản.
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính sẵn:
>
> - **Kéo dài thời hạn lên 25 năm**:
>   - Khoản vay: **1,5 tỷ đồng**.
>   - Trả góp đều: **13.630.570 đồng/tháng**.
>   - DTI: **54,52%**.
> - **Trả gốc đều trong 20 năm**:
>   - Khoản trả theo phương án: **18.750.000 đồng/tháng**.
>   - DTI: **75%**.
>   - Phương án này làm áp lực trả nợ ban đầu cao hơn phương án trả góp đều.
> - **Giảm khoản vay xuống 1.036.246.186 đồng**:
>   - Thời hạn: **20 năm**.
>   - Trả góp đều: **10 triệu đồng/tháng**.
>   - DTI: **40%**.
> - **Thêm người cùng trả nợ**:
>   - Cần có thêm khoảng **11.188.313 đồng thu nhập hàng tháng** theo kịch bản đã tính.
>
> ## 4. Ngân hàng phù hợp
>
> Dữ liệu ngân hàng đang mang tính mẫu, được cập nhật ngày **02/12/2026**:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **13.495.889 đồng**.
>    - Tổng chi phí/tổng lãi: **1.955.009.765 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**.
>
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Áp dụng cho nhà tại dự án đã có Giấy chứng nhận.
>    - Trả tháng đầu: **13.495.889 đồng**.
>    - Tổng chi phí/tổng lãi: **1.955.009.765 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **14.475.325 đồng**.
>    - Tổng chi phí/tổng lãi: **1.974.077.920 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**.
>
> Danh sách trên không phải xếp hạng phê duyệt hay cam kết ngân hàng phù hợp với hồ sơ của bạn. Cần đối chiếu lãi suất thực tế, biên độ sau ưu đãi, phí và điều kiện tài sản với từng ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Nguồn hiện có chưa cung cấp đầy đủ danh mục hồ sơ chi tiết cho từng ngân hàng. Về định hướng, bạn thường cần chuẩn bị các nhóm:
>
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập thường xuyên, ổn định.
> - Hồ sơ về tài sản bảo đảm và giấy tờ nhà đất.
> - Hồ sơ thể hiện vốn tự có và phương án mua nhà.
>
> Theo thông tin tham khảo của VietinBank, tài sản bảo đảm có thể gồm bất động sản có Giấy chứng nhận, nhà ở hình thành trong tương lai tại dự án liên kết hoặc được bảo lãnh, tiền gửi tiết kiệm hoặc giấy tờ có giá do VietinBank phát hành; nguồn này cũng nêu yêu cầu về thu nhập ổn định, không có nợ xấu và vốn tự có theo quy định [3]. Bạn cần xác nhận danh mục chính thức trực tiếp với ngân hàng.
>
> ## 6. Bước tiếp theo
>
> - Ưu tiên thử phương án **giảm khoản vay xuống 1.036.246.186 đồng** hoặc bổ sung nguồn thu nhập cùng trả nợ.
> - Nếu vẫn vay **1,5 tỷ đồng**, cân nhắc kéo dài lên **25 năm**, nhưng DTI vẫn là **54,52%**, nên rủi ro chưa được loại bỏ.
> - Chuẩn bị quỹ dự phòng khoảng **146.851.950 đồng** trước khi vay.
> - Yêu cầu ngân hàng cung cấp bằng văn bản lãi suất sau ưu đãi, cách điều chỉnh lãi suất, phí trả nợ trước hạn và điều kiện tài sản.
> - Không nên chỉ dựa vào khoản trả tháng đầu; cần kiểm tra khả năng trả nợ khi lãi suất tăng và thu nhập giảm.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu đánh giá được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng được cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] VietinBank – Cho vay nhận quyền sử dụng đất, mua, xây dựng, sửa chữa nhà và/hoặc công trình xây dựng — https://www.vietinbank.vn/ca-nhan/san-pham-dich-vu/cho-vay/cho-vay-nhan-quyen-su-dung-dat-mua-xay-dung-sua-chua-nha-va-hoac-cong-trinh-xay-dung-30-html
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND).

### HS-04. Thu nhập không đều

#### Câu hỏi

**Khách hỏi:** Tôi bán hàng online, thu nhập không đều: bình quân khoảng 45 triệu/tháng nhưng có tháng chỉ được 20 triệu. Chi tiêu gia đình 15 triệu/tháng, không có nợ khác. Tôi muốn vay 2 tỷ trong 25 năm để mua nhà, trả đều gốc và lãi, lãi giả định 10%/năm. Với thu nhập như vậy tôi có nên vay không và cần lưu ý gì?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Mức đánh giá: **cần cân nhắc**.
>
> Với khoản vay **2 tỷ đồng trong 25 năm**, trả theo phương thức **gốc và lãi định kỳ**, lãi suất giả định **10%/năm**, thu nhập bình quân **45 triệu đồng/tháng**, chi tiêu **15 triệu đồng/tháng** và không có khoản nợ khác:
>
> - Khoản trả nợ theo kịch bản cơ sở: **18.174.015 đồng/tháng**.
> - DTI — tỷ lệ tiền trả nợ trên thu nhập — là **40,39%**, cao hơn mốc tham khảo 40%.
> - Sau khi trả nợ và chi tiêu, còn lại khoảng **11.825.985 đồng/tháng**.
> - Thu nhập không đều là rủi ro đáng lưu ý, đặc biệt khi có tháng chỉ đạt **20 triệu đồng**. Tuy nhiên, lượt tính này chưa có kịch bản DTI và số tiền còn lại tương ứng với mức thu nhập 20 triệu đồng, nên chưa thể kết luận đầy đủ cho tháng thu nhập thấp.
>
> Mức 40% là ngưỡng tham khảo để sàng lọc, không phải trần pháp lý hay cam kết ngân hàng sẽ phê duyệt. DTI trên 40% thường cần quản lý chi tiêu và dự phòng chặt chẽ hơn; trên 50% được xem là rủi ro cao trong khung tham khảo này [1][2].
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Tiền trả mỗi tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 18.174.015 đồng | 40,39% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 21.064.483 đồng | 46,81% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 24.075.221 đồng | 53,5% |
>
> Các khoản trên đều là mức trả cao nhất trong từng kịch bản theo dữ liệu hiện có. Nếu lãi suất tăng lên 14%/năm, DTI vượt mốc 50% tham khảo và được đánh giá là rủi ro cao.
>
> ### Biến động thu nhập
>
> - Nếu thu nhập giảm 20%, còn **36 triệu đồng/tháng**:
>   - DTI: **50,48%**.
>   - Còn lại sau trả nợ và chi tiêu: **2.825.985 đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **31,5 triệu đồng/tháng**:
>   - DTI: **57,7%**.
>   - Còn lại sau trả nợ và chi tiêu: **còn thiếu 1.674.015 đồng/tháng**.
>
> Mức thu nhập **20 triệu đồng/tháng** mà bạn nêu chưa có trong các kịch bản đã tính, nên mình không tự ước tính khoản thiếu hụt cho mức này. Dù vậy, đây là mức cần đặc biệt thận trọng vì thấp hơn đáng kể so với thu nhập bình quân.
>
> ### Dòng tiền và dự phòng
>
> - Quỹ dự phòng được tính ở mức **6 tháng**, tương ứng **199.044.090 đồng**.
> - Chưa có dữ liệu để đánh giá LTV, giá trị tài sản, vốn tự có hoặc tuổi khi đáo hạn.
> - Hồ sơ tham chiếu đang ghi nhận mức thu nhập tối thiểu **45.435.038 đồng/tháng**, cao hơn mức bình quân 45 triệu đồng/tháng trong thông tin hiện có.
> - Thu nhập bán hàng online không đều có thể khiến ngân hàng yêu cầu chứng minh dòng tiền và đánh giá thận trọng hơn; DTI cao cũng không đồng nghĩa chắc chắn bị từ chối, nhưng cần xem cùng độ ổn định thu nhập, tiền còn lại và quỹ dự phòng [2].
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính:
>
> - **Kéo dài thời hạn lên 30 năm**:
>   - Khoản trả: **17.551.578 đồng/tháng**.
>   - DTI: **39%**.
> - **Trả gốc đều trong 25 năm**:
>   - Khoản trả kỳ đầu: **23.333.333 đồng/tháng**.
>   - DTI: **51,85%**.
>   - Phương án này làm áp lực trả nợ ban đầu cao hơn phương án trả đều gốc và lãi hiện tại.
> - **Giảm khoản vay còn 1.980.850.141 đồng**:
>   - Khoản trả: **18 triệu đồng/tháng**.
>   - DTI: **40%**.
> - **Có thêm người cùng trả**:
>   - Dữ liệu tính toán ghi nhận cần bổ sung **435.038 đồng thu nhập hàng tháng** để đạt phương án tương ứng.
>
> Nếu ưu tiên giảm áp lực dòng tiền, phương án kéo dài lên 30 năm có khoản trả và DTI thấp hơn; đổi lại, thời gian vay dài hơn. Việc giảm khoản vay cũng đưa DTI về đúng mức 40% theo dữ liệu tính toán.
>
> ## 4. Ngân hàng phù hợp
>
> Danh sách dưới đây là xếp hạng tham khảo, với lãi suất thả nổi **10%/năm đang được giả định** và dữ liệu ngân hàng có tính minh họa:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **16.783.927 đồng**.
>    - Tổng lãi/tổng chi phí: **3.426.614.507 đồng**.
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**, đã được ghi nhận là đã biết.
>
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **16.783.927 đồng**.
>    - Tổng lãi/tổng chi phí: **3.426.614.507 đồng**.
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**, đã được ghi nhận là đã biết.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **18.174.015 đồng**.
>    - Tổng lãi/tổng chi phí: **3.452.204.472 đồng**.
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**, đã được ghi nhận là đã biết.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026**. Bạn cần xác nhận trực tiếp lãi suất thực tế, cách điều chỉnh lãi suất, điều kiện chứng minh thu nhập, phí và phạm vi áp dụng của từng gói trước khi lựa chọn.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Các trích đoạn hiện có chưa cung cấp danh mục chi tiết riêng cho người bán hàng online. Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
>
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và dòng tiền bán hàng.
> - Hồ sơ về tài sản bảo đảm, nhà đất dự định mua.
> - Các giấy tờ liên quan đến giao dịch mua bán nhà.
>
> Với thu nhập không đều, nên trao đổi trước với ngân hàng về cách họ ghi nhận doanh thu, lợi nhuận, dòng tiền qua tài khoản và thời gian cần chứng minh. Danh mục chính thức cần được xác nhận trực tiếp với ngân hàng.
>
> ## 6. Bước tiếp theo
>
> 1. Rà soát khả năng duy trì khoản trả nợ trong tháng thu nhập thấp, đặc biệt mức **20 triệu đồng/tháng**.
> 2. Duy trì hoặc xây dựng quỹ dự phòng khoảng **199.044.090 đồng** theo kịch bản hiện tại.
> 3. So sánh phương án vay **30 năm** hoặc giảm khoản vay xuống mức khoản trả **18 triệu đồng/tháng**.
> 4. Yêu cầu ngân hàng cung cấp bằng văn bản cách tính lãi sau điều chỉnh, phí trả trước hạn và tiêu chí chứng minh thu nhập bán hàng online.
> 5. Không nên chỉ dựa vào thu nhập bình quân; nên kiểm tra dòng tiền theo tháng và khả năng chịu đựng khi lãi suất lên **12% hoặc 14%/năm**.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, điều kiện và hồ sơ tại thời điểm vay.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND).

### HS-05. 50 tuổi vay 25 năm

#### Câu hỏi

**Khách hỏi:** Tôi 50 tuổi, thu nhập sau thuế 50 triệu/tháng từ lương ổn định, chi tiêu 15 triệu/tháng, không nợ khác. Tôi muốn mua căn nhà 4 tỷ, có 1,5 tỷ, vay 2,5 tỷ trong 25 năm, lãi giả định 10%/năm. Vay như vậy có ổn không?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Với khoản vay 2,5 tỷ đồng trong 25 năm, lãi suất giả định 10%/năm, thu nhập sau thuế 50 triệu đồng/tháng và chi tiêu 15 triệu đồng/tháng, phương án được đánh giá là **cần cân nhắc**.
>
> - Khoản trả nợ theo kịch bản cơ sở: **22.717.519 đồng/tháng**.
> - DTI — tỷ lệ nghĩa vụ trả nợ trên thu nhập — là **45,44%**, cao hơn mức tham khảo 40% và nằm trong vùng cần quản lý chi tiêu, dự phòng chặt chẽ [1].
> - Khoản vay chiếm **62,5% giá trị căn nhà**.
> - Tuổi dự kiến khi đáo hạn là **75 tuổi**; dữ liệu cảnh báo vượt giới hạn tuổi tại một số ngân hàng.
> - Phương án đang giả định bạn vay đúng **2,5 tỷ đồng**, không có khoản nợ hàng tháng khác và chưa tính người phụ thuộc.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 22.717.519 đồng | 22.717.519 đồng | 45,44% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 26.330.604 đồng | 26.330.604 đồng | 52,66% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 30.094.026 đồng | 30.094.047 đồng, từ tháng 300 | 60,19% |
>
> Theo dữ liệu tham khảo, DTI trên 50% được xem là rủi ro cao; các mốc này chỉ dùng để sàng lọc tài chính, không phải trần pháp lý hay cam kết phê duyệt [1].
>
> ### Biến động thu nhập
>
> - Nếu thu nhập giảm 20%, còn **40 triệu đồng/tháng**:
>   - DTI: **56,79%**.
>   - Còn lại sau trả nợ và chi tiêu: **2.282.481 đồng/tháng**.
> - Nếu thu nhập giảm 30%, còn **35 triệu đồng/tháng**:
>   - DTI: **64,91%**.
>   - Sau trả nợ và chi tiêu, **còn thiếu 2.717.519 đồng/tháng**.
>
> ### Dòng tiền và các chỉ số khác
>
> - Ở kịch bản cơ sở, sau khi trả nợ và chi tiêu, bạn còn **12.282.481 đồng/tháng**.
> - Quỹ dự phòng tham khảo cho 6 tháng là **226.305.114 đồng**.
> - Chi phí ban đầu đã biết là **22.700.000 đồng**, gồm:
>   - Lệ phí đăng ký: **20.000.000 đồng**.
>   - Phí công chứng hợp đồng: **2.700.000 đồng**.
>   - Phí thẩm định giá: **chưa có số liệu**.
> - Mức thu nhập hàng tháng tối thiểu theo dữ liệu là **56.793.798 đồng**.
> - Mức giá trị tài sản tối thiểu là **3.125.000.000 đồng**; vốn tự có tối thiểu là **1.200.000.000 đồng**.
> - Dữ liệu chưa có mức tối thiểu tham khảo cho số tiền còn lại hàng tháng.
>
> Nhìn chung, rủi ro chính là DTI đã cao ở mức lãi cơ sở và vượt 50% khi lãi suất tăng hoặc thu nhập giảm. Việc DTI cao không đồng nghĩa chắc chắn bị từ chối, nhưng cho thấy gánh nặng nợ lớn hơn và cần xem đồng thời dòng tiền, dự phòng và độ ổn định thu nhập [2].
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính sẵn:
>
> - **Kéo dài thời hạn lên 30 năm:** khoản vay 2,5 tỷ đồng, trả theo phương thức niên kim; tiền trả hàng tháng **21.939.382 đồng**, DTI **43,88%**.
> - **Trả gốc đều trong 25 năm:** tiền trả hàng tháng ban đầu **29.166.667 đồng**, DTI **58,33%**.
> - **Giảm khoản vay còn 2.200.944.601 đồng:** thời hạn 25 năm, trả theo phương thức niên kim; tiền trả hàng tháng **20.000.006 đồng**, DTI **40%**.
> - **Thêm người cùng trả:** cần bổ sung **6.793.798 đồng/tháng** thu nhập để đạt mức tham chiếu trong dữ liệu.
>
> Trong các phương án trên, giảm số tiền vay làm DTI giảm rõ rệt; kéo dài thời hạn làm giảm khoản trả hàng tháng nhưng kéo dài thời gian mang nợ.
>
> ## 4. Ngân hàng phù hợp
>
> Dữ liệu xếp hạng hiện là mẫu tham khảo, cập nhật ngày **02/12/2026**:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **20.979.909 đồng**.
>    - Tổng lãi/tổng chi phí: **4.283.268.124 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Trả tháng đầu: **20.979.909 đồng**.
>    - Tổng lãi/tổng chi phí: **4.283.268.124 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**; gói có điều kiện liên quan đến nhà tại dự án đã có Giấy chứng nhận.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **22.717.519 đồng**.
>    - Tổng lãi/tổng chi phí: **4.315.255.585 đồng**.
>    - Lãi suất thả nổi **10%/năm đang là giả định**.
>
> Bạn cần đối chiếu trực tiếp về giới hạn tuổi, điều kiện tài sản, lãi suất thực tế, phí thẩm định và các khoản phí khác trước khi lựa chọn.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Nguồn hiện có chưa cung cấp danh mục giấy tờ chi tiết theo từng ngân hàng. Về định hướng, bạn nên chuẩn bị các nhóm hồ sơ cơ bản:
>
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập từ lương ổn định.
> - Hồ sơ chứng minh vốn tự có.
> - Hồ sơ pháp lý của căn nhà và giấy tờ tài sản bảo đảm.
> - Thông tin về các nghĩa vụ trả nợ hiện có, trong trường hợp ngân hàng yêu cầu.
>
> Danh mục chính thức có thể khác theo ngân hàng, sản phẩm và loại tài sản; cần xác nhận trực tiếp với ngân hàng.
>
> ## 6. Bước tiếp theo
>
> 1. Thử lại phương án với số tiền vay khoảng **2.200.944.601 đồng** hoặc thời hạn **30 năm** để đối chiếu dòng tiền.
> 2. Duy trì quỹ dự phòng tham khảo **226.305.114 đồng**, đồng thời tính thêm phí thẩm định giá chưa có số liệu.
> 3. Yêu cầu ngân hàng cung cấp lịch trả nợ và mức lãi suất sau điều chỉnh, đặc biệt trong trường hợp lãi suất tăng lên **12% hoặc 14%/năm**.
> 4. Kiểm tra trước chính sách tuổi khi đáo hạn, vì thời điểm dự kiến là **75 tuổi** và dữ liệu đang cảnh báo vượt giới hạn tại một số ngân hàng.
> 5. Đối chiếu DTI theo cách tính cụ thể của từng ngân hàng; các mốc tham khảo không phải điều kiện phê duyệt bắt buộc [1].
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu phân tích được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, giới hạn tuổi và điều kiện áp dụng tại thời điểm vay.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc.

### HS-06. Có hỏi "nếu… thì sao"

#### Lượt 1

**Khách hỏi:** Tôi muốn vay 2,5 tỷ trong 20 năm để mua nhà, trả đều gốc và lãi, lãi giả định 10%/năm. Thu nhập của tôi 35 triệu/tháng, chi tiêu 10 triệu/tháng, không có nợ khác. Bạn đánh giá giúp tôi.

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Khoản vay **2,5 tỷ đồng trong 20 năm**, trả theo phương thức **gốc và lãi theo dư nợ giảm dần**, với lãi suất giả định **10%/năm**, thu nhập **35 triệu đồng/tháng**, chi tiêu **10 triệu đồng/tháng** và không có nợ khác được đánh giá là **rủi ro cao**.
>
> - Khoản trả hàng tháng ở mức lãi suất cơ sở: khoảng **24.125.541 đồng tháng đầu**, cao nhất khoảng **24.125.563 đồng vào tháng 240**.
> - DTI — tỷ lệ nghĩa vụ trả nợ trên thu nhập — là **68,93%**, cao hơn các mốc tham khảo: không quá **40%** thường được khuyến nghị; trên **50%** được xem là rủi ro cao [1][2].
> - Sau khi trả nợ và chi tiêu, số tiền còn lại khoảng **874.437 đồng/tháng**.
> - Phân tích đang giả định khoản vay đúng **2,5 tỷ đồng** và lãi suất **10%/năm** được duy trì trong toàn bộ thời hạn; thực tế lãi suất có thể thay đổi theo hợp đồng.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Trả tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở | 10%/năm | 24.125.541 đồng | 24.125.563 đồng, tháng 240 | 68,93% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 27.527.153 đồng | 27.527.225 đồng, tháng 240 | 78,65% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 31.088.020 đồng | 31.088.085 đồng, tháng 240 | 88,82% |
>
> Tổng tiền lãi theo các kịch bản lần lượt là **3.290.129.862 đồng**, **4.106.516.792 đồng** và **4.961.124.865 đồng**. Như vậy, ngay ở lãi suất cơ sở, phần thu nhập dành cho trả nợ đã cao; nếu lãi suất tăng, dòng tiền hàng tháng sẽ chịu áp lực lớn hơn.
>
> ### Biến động thu nhập
>
> - Nếu thu nhập giảm **20%**, còn **28 triệu đồng/tháng**:
>   - DTI: **86,16%**.
>   - Số tiền còn lại sau trả nợ và chi tiêu: **còn thiếu 6.125.563 đồng/tháng**.
> - Nếu thu nhập giảm **30%**, còn **24,5 triệu đồng/tháng**:
>   - DTI: **98,47%**.
>   - Số tiền còn lại: **còn thiếu 9.625.563 đồng/tháng**.
>
> ### Dòng tiền và các chỉ số khác
>
> - Quỹ dự phòng được tính ở mức **6 tháng**, tương ứng khoảng **204.753.378 đồng**.
> - Chưa có dữ liệu để đánh giá **LTV**, tuổi khi đáo hạn, giá trị bất động sản, vốn tự có và chi phí ban đầu.
> - Mức thu nhập tối thiểu được tính trong dữ liệu cho phương án này là **60.313.908 đồng/tháng**.
> - Dữ liệu cũng nêu mức giá trị tài sản tối thiểu là **3.125.000.000 đồng**, nhưng bạn chưa cung cấp giá nhà và vốn tự có nên chưa thể đối chiếu đầy đủ.
>
> ## 3. Phương án thay thế
>
> - **Kéo dài thời hạn lên 25 năm:** khoản trả khoảng **22.717.519 đồng/tháng**, DTI **64,91%**. Áp lực hàng tháng giảm nhưng DTI vẫn cao.
> - **Trả gốc đều trong 20 năm:** khoản trả tháng đầu khoảng **31.250.000 đồng**, DTI **89,29%**. Phương án này tạo áp lực trả nợ ban đầu cao hơn.
> - **Giảm khoản vay xuống 1.450.744.661 đồng:** khoản trả khoảng **14.000.000 đồng/tháng**, DTI **40%**.
> - **Thêm người cùng trả:** cần bổ sung khoảng **25.313.908 đồng thu nhập hàng tháng** theo kịch bản đã tính.
>
> ## 4. Ngân hàng phù hợp
>
> Dữ liệu hiện có xếp hạng tham khảo như sau; đây không phải kết quả phê duyệt:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Trả tháng đầu: **22.493.149 đồng**.
>    - Tổng lãi/tổng chi phí: **3.258.349.614 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**; số liệu mang tính minh họa.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Áp dụng cho nhà tại dự án đã có Giấy chứng nhận.
>    - Trả tháng đầu: **22.493.149 đồng**.
>    - Tổng lãi/tổng chi phí: **3.258.349.614 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**; số liệu mang tính minh họa.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Trả tháng đầu: **24.125.541 đồng**.
>    - Tổng lãi/tổng chi phí: **3.290.129.862 đồng**.
>    - Lãi suất thả nổi **10%/năm là giả định**; số liệu mang tính minh họa.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026**.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Nguồn hiện có chưa cung cấp danh mục hồ sơ chi tiết cho từng sản phẩm. Về định hướng, bạn thường cần chuẩn bị các nhóm:
>
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ về nhà đất và tài sản bảo đảm.
> - Hồ sơ thể hiện vốn tự có, nếu ngân hàng yêu cầu.
>
> Bạn nên xác nhận danh mục chính thức, điều kiện tài sản và cách tính thu nhập trực tiếp với ngân hàng; không nên mặc định điều kiện của một ngân hàng áp dụng cho ngân hàng khác.
>
> ## 6. Bước tiếp theo
>
> 1. Rà soát lại khả năng duy trì khoản trả khoảng **24,1 triệu đồng/tháng** ở lãi suất cơ sở.
> 2. Thử ưu tiên phương án **giảm khoản vay** hoặc tăng vốn tự có; trong dữ liệu, khoản vay **1.450.744.661 đồng** cho DTI **40%**.
> 3. Nếu vẫn giữ khoản vay 2,5 tỷ đồng, cần xem xét phương án **thêm người cùng trả** hoặc kéo dài thời hạn, đồng thời kiểm tra khả năng chịu lãi suất **12%–14%/năm**.
> 4. Đối chiếu trực tiếp với ngân hàng về lãi suất thả nổi, phí, điều kiện tài sản bảo đảm và cách tính DTI.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt khoản vay; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND).

#### Lượt 2

**Khách hỏi:** Nếu tôi vay 30 năm thì sao?

**Bot trả lời:**

> So sánh phương án bạn hỏi với hồ sơ hiện tại:
>
> | | Hiện tại | Phương án mới |
> |---|---|---|
> | Thời hạn vay | 20 năm | 30 năm |
> | Tiền trả cao nhất mỗi tháng | 24.125.563 đ | 21.939.382 đ |
> | Tỷ lệ trả nợ trên thu nhập (DTI) | 68,93% | 62,68% |
> | Tiền còn lại mỗi tháng | 874.437 đ | 3.060.618 đ |
> | Đánh giá | rủi ro cao | rủi ro cao |
>
> Hồ sơ hiện tại của bạn chưa thay đổi. Nếu muốn dùng phương án mới cho các lần tư vấn sau, bạn nói "lấy phương án này".
>
> Dữ liệu cập nhật ngày 2026-12-08. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

#### Lượt 3

**Khách hỏi:** Còn nếu vợ tôi cùng trả, thêm 15 triệu thu nhập mỗi tháng thì sao?

**Bot trả lời:**

> So sánh phương án bạn hỏi với hồ sơ hiện tại:
>
> | | Hiện tại | Phương án mới |
> |---|---|---|
> | Thu nhập hằng tháng | 35.000.000 đ | 50.000.000 đ |
> | Tiền trả cao nhất mỗi tháng | 24.125.563 đ | 24.125.563 đ |
> | Tỷ lệ trả nợ trên thu nhập (DTI) | 68,93% | 48,25% |
> | Tiền còn lại mỗi tháng | 874.437 đ | 15.874.437 đ |
> | Đánh giá | rủi ro cao | cần cân nhắc |
>
> Hồ sơ hiện tại của bạn chưa thay đổi. Nếu muốn dùng phương án mới cho các lần tư vấn sau, bạn nói "lấy phương án này".
>
> Dữ liệu cập nhật ngày 2026-12-08. Kết quả chỉ để tham khảo, không phải cam kết cho vay; vui lòng xác nhận trực tiếp với ngân hàng.

### HS-07. Có lãi ưu đãi rồi thả nổi

#### Câu hỏi

**Khách hỏi:** Tôi định vay 1,8 tỷ trong 20 năm, trả đều gốc và lãi. Ngân hàng chào lãi ưu đãi 7%/năm trong 24 tháng đầu, sau đó tôi giả định 11%/năm. Thu nhập sau thuế 40 triệu/tháng, chi tiêu 15 triệu/tháng, không nợ khác. Hết ưu đãi tôi có trả nổi không?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Mức đánh giá: **cần cân nhắc**.
>
> Với khoản vay **1,8 tỷ đồng trong 20 năm**, trả theo phương thức khoản thanh toán đều, thu nhập sau thuế **40 triệu đồng/tháng**, chi tiêu **15 triệu đồng/tháng** và không có nợ khác:
>
> - Trong **24 tháng ưu đãi**, lãi suất **7%/năm**, khoản trả tháng đầu theo kịch bản là **13.955.381 đồng**.
> - Sau ưu đãi, với lãi suất giả định **11%/năm**, khoản trả cao nhất là **18.225.793 đồng/tháng**, bắt đầu từ **tháng 25**.
> - Dòng tiền còn lại theo phương án cơ sở là **6.774.207 đồng/tháng** sau khi trả nợ và chi tiêu.
>
> Tuy nhiên, tỷ lệ trả nợ trên thu nhập ở lãi suất cơ sở là **45,56%**, cao hơn mốc tham khảo 40% được dùng để sàng lọc; mức trên 40% đến 50% thường cần quản lý chi tiêu và dự phòng chặt chẽ [1]. Đây là phân tích theo các giả định bạn cung cấp, không phải kết luận phê duyệt khoản vay.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Tháng đầu | Khoản trả cao nhất | DTI |
> |---|---:|---:|---:|---:|
> | Cơ sở sau ưu đãi | 11%/năm | 13.955.381 đồng, trong thời gian ưu đãi 7% | 18.225.793 đồng, sau ưu đãi 11%, từ tháng 25 | 45,56% |
> | Lãi tăng thêm 2 điểm phần trăm | 13%/năm | 13.955.381 đồng, trong thời gian ưu đãi 7% | 20.542.549 đồng, sau ưu đãi 13%, từ tháng 25 | 51,36% |
> | Lãi tăng thêm 4 điểm phần trăm | 15%/năm | 13.955.381 đồng, trong thời gian ưu đãi 7% | 22.959.937 đồng, sau ưu đãi 15%, từ tháng 240 | 57,4% |
>
> Như vậy, **hết ưu đãi ở mức 11%/năm, bạn vẫn còn dòng tiền dương theo mô phỏng**, nhưng biên an toàn không lớn. Nếu lãi suất tăng lên 13% hoặc 15%, DTI lần lượt là **51,36%** và **57,4%**, thuộc vùng rủi ro cao theo khung tham khảo. Việc mô phỏng nhiều mức lãi suất giúp kiểm tra sức chịu đựng dòng tiền, không phải dự báo lãi suất thị trường [3].
>
> ### Biến động thu nhập
>
> | Kịch bản | Thu nhập/tháng | DTI | Dòng tiền sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 32 triệu đồng | 56,96% | **Còn thiếu 1.225.793 đồng/tháng** |
> | Thu nhập giảm 30% | 28 triệu đồng | 65,09% | **Còn thiếu 5.225.793 đồng/tháng** |
>
> Nếu thu nhập giảm, phương án trở nên căng thẳng nhanh: ngay ở kịch bản giảm 20%, dòng tiền hàng tháng đã bị thiếu.
>
> ### Dòng tiền và dự phòng
>
> - Dòng tiền còn lại ở kịch bản cơ sở: **6.774.207 đồng/tháng**.
> - Quỹ dự phòng được tính ở mức **6 tháng**, tương ứng **199.354.758 đồng**.
> - Chưa có dữ liệu để đánh giá LTV, tuổi khi đáo hạn, giá trị tài sản, vốn tự có hoặc chi phí ban đầu.
> - Kết quả tham chiếu cho biết mức thu nhập tối thiểu cần có là **45.564.483 đồng/tháng**; mức này cao hơn thu nhập hiện tại của bạn.
>
> DTI cao không đồng nghĩa chắc chắn bị từ chối, nhưng cho thấy gánh nặng trả nợ lớn hơn; cần xem đồng thời dòng tiền còn lại, quỹ dự phòng và độ ổn định thu nhập [2].
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính sẵn gồm:
>
> - **Kéo dài thời hạn lên 25 năm:** khoản vay 1,8 tỷ đồng, khoản trả **17.377.283 đồng/tháng**, DTI **43,44%**.
> - **Trả gốc đều trong 20 năm:** khoản trả theo phương án tính sẵn là **22.350.000 đồng/tháng**, DTI **55,88%**. Phương án này tạo áp lực trả nợ ban đầu cao hơn.
> - **Giảm khoản vay xuống 1.580.178.196 đồng:** kỳ hạn 20 năm, khoản trả **16 triệu đồng/tháng**, DTI **40%**.
> - **Có thêm người cùng trả:** cần bổ sung thêm **5.564.483 đồng thu nhập hàng tháng** theo kịch bản đã tính.
>
> Về sức chịu đựng dòng tiền, các phương án kéo dài thời hạn hoặc giảm số tiền vay làm giảm khoản trả hàng tháng rõ hơn so với chuyển sang trả gốc đều.
>
> ## 4. Ngân hàng phù hợp
>
> Dữ liệu hiện có đang xếp hạng mẫu, chưa phải cam kết sản phẩm tại thời điểm vay:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **16.195.067 đồng**
>    - Tổng lãi/tổng chi phí theo dữ liệu: **2.612.628.683 đồng**
>    - Lãi thả nổi **11%/năm đang là giả định**.
>
> 2. **Vietcombank – Nhà Mới An Cư**
>    - Áp dụng cho nhà tại dự án đã có Giấy chứng nhận.
>    - Khoản trả tháng đầu: **16.195.067 đồng**
>    - Tổng lãi/tổng chi phí: **2.612.628.683 đồng**
>    - Lãi thả nổi **11%/năm đang là giả định**.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **18.579.391 đồng**
>    - Tổng lãi/tổng chi phí: **2.659.053.846 đồng**
>    - Lãi thả nổi **11%/năm đang là giả định**.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được ghi nhận là dữ liệu mẫu; bạn cần kiểm tra lại lãi suất, phí, điều kiện sản phẩm và cách tính khoản trả với từng ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Tài liệu tham chiếu cho thấy ngân hàng thường xem xét tỷ lệ nghĩa vụ trả nợ trên thu nhập, trong đó cần tính cả các nghĩa vụ nợ hàng tháng khác nếu có [1], [2].
>
> Bạn nên chuẩn bị theo các nhóm cơ bản:
>
> - Hồ sơ nhân thân;
> - Hồ sơ chứng minh thu nhập sau thuế và tính ổn định của thu nhập;
> - Hồ sơ tài sản bảo đảm và giấy tờ liên quan đến bất động sản;
> - Thông tin về các nghĩa vụ trả nợ hiện có, trong trường hợp ngân hàng yêu cầu đối chiếu.
>
> Danh mục chính thức, biểu mẫu và điều kiện áp dụng cần được xác nhận trực tiếp với ngân hàng.
>
> ## 6. Bước tiếp theo
>
> - Kiểm tra khả năng duy trì khoản trả **18.225.793 đồng/tháng** từ tháng 25, thay vì chỉ dựa vào khoản trả **13.955.381 đồng** trong thời gian ưu đãi.
> - Duy trì hoặc bổ sung quỹ dự phòng khoảng **199.354.758 đồng** theo kịch bản hiện tại.
> - Đối chiếu thêm kịch bản lãi suất 13% và 15%; nếu dòng tiền không chịu được, cân nhắc giảm khoản vay hoặc kéo dài thời hạn.
> - Xác nhận bằng văn bản với ngân hàng về công thức điều chỉnh lãi sau ưu đãi, kỳ điều chỉnh, phí trả nợ trước hạn và các chi phí liên quan.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn nên **xác nhận trực tiếp với ngân hàng** tại thời điểm vay, đặc biệt về lãi suất sau ưu đãi, phí và điều kiện sản phẩm.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [3] VPBank – Vay mua nhà trả góp 10 năm, mục 3.1 về rủi ro biến động lãi suất; CFPB – Compare and negotiate your loan offers — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/vay-mua-nha-10-nam
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND).

### HS-08. Đang có nợ khác, nhiều người phụ thuộc

#### Câu hỏi

**Khách hỏi:** Tôi thu nhập 35 triệu/tháng, đang trả góp ô tô 8 triệu/tháng, chi tiêu 12 triệu/tháng, nuôi 2 người phụ thuộc. Tôi muốn vay thêm 1,5 tỷ trong 20 năm để mua nhà, trả đều gốc và lãi, lãi giả định 10%/năm. Có quá sức không?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Mức đánh giá: **rủi ro cao**.
>
> Với khoản vay **1,5 tỷ đồng trong 20 năm**, trả đều gốc và lãi, lãi suất giả định **10%/năm**, tiền trả khoản vay khoảng **14.475.325 đồng/tháng**. Bạn hiện có thu nhập **35 triệu đồng/tháng**, nợ ô tô **8 triệu đồng/tháng** và chi tiêu **12 triệu đồng/tháng**.
>
> - DTI dự kiến: **64,22%**, đã bao gồm khoản vay mua nhà và nợ ô tô.
> - Sau khi trả nợ và chi tiêu, còn khoảng **524.675 đồng/tháng**, thấp hơn mức tối thiểu tham khảo **9.310.000 đồng/tháng**.
> - Để đáp ứng phương án này theo dữ liệu đánh giá, thu nhập tối thiểu tham khảo là **56.188.313 đồng/tháng**.
> - Khoản vay này chưa bao gồm thông tin về giá nhà, vốn tự có, tuổi và loại thu nhập của bạn.
>
> Kết luận này là phân tích dòng tiền tham khảo, không phải xác nhận ngân hàng sẽ từ chối hay phê duyệt khoản vay.
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Tiền trả/tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 14.475.325 đồng | 64,22% |
> | Lãi tăng thêm 2% | 12%/năm | 16.516.292 đồng tháng đầu; tối đa 16.516.298 đồng từ tháng 240 | 70,05% |
> | Lãi tăng thêm 4% | 14%/năm | 18.652.812 đồng tháng đầu; tối đa 18.652.855 đồng từ tháng 240 | 76,15% |
>
> Theo khung tham khảo trong tài liệu, DTI trên **50%** được xem là rủi ro cao; đây là mốc sàng lọc tài chính, không phải trần pháp lý hay cam kết phê duyệt [1][2].
>
> ### Biến động thu nhập
>
> | Kịch bản | Thu nhập/tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Giảm 20% | 28.000.000 đồng | 80,27% | **Còn thiếu 6.475.325 đồng/tháng** |
> | Giảm 30% | 24.500.000 đồng | 91,74% | **Còn thiếu 9.975.325 đồng/tháng** |
>
> ### Dòng tiền và các chỉ số khác
>
> - Dòng tiền còn lại theo kịch bản cơ sở chỉ **524.675 đồng/tháng**, trong khi mức tối thiểu tham khảo là **9.310.000 đồng/tháng**.
> - Chưa có dữ liệu để đánh giá LTV, vì bạn chưa cung cấp giá trị căn nhà và vốn tự có.
> - Chưa có dữ liệu để đánh giá tuổi tại thời điểm đáo hạn.
> - Quỹ dự phòng tham khảo: **6 tháng**, tương ứng **206.851.950 đồng**.
> - Chi phí ban đầu chưa có dữ liệu.
> - DTI cao và dòng tiền dư rất thấp khiến khoản vay dễ bị ảnh hưởng nếu lãi suất tăng, thu nhập giảm hoặc phát sinh chi phí bất thường. Việc có người phụ thuộc cũng làm biên an toàn tài chính hẹp hơn.
>
> ## 3. Phương án thay thế
>
> Các phương án đã được tính trong dữ liệu:
>
> - **Kéo dài thời hạn lên 25 năm:** khoản vay vẫn **1,5 tỷ đồng**, tiền trả khoảng **13.630.570 đồng/tháng**, DTI **61,8%**. DTI vẫn cao và tổng chi phí lãi có thể tăng theo thời hạn.
> - **Trả gốc đều trong 20 năm:** tiền trả kỳ đầu khoảng **18.750.000 đồng/tháng**, DTI **76,43%**, cao hơn phương án trả đều gốc và lãi trong kịch bản cơ sở.
> - **Giảm khoản vay:** vay **621.747.712 đồng** trong 20 năm, tiền trả khoảng **6.000.000 đồng/tháng**, DTI **40%**.
> - **Thêm người cùng trả:** cần bổ sung khoảng **21.188.313 đồng thu nhập hàng tháng** để đạt mức thu nhập tham khảo cho phương án hiện tại.
>
> ## 4. Ngân hàng phù hợp
>
> Danh sách dưới đây là xếp hạng minh họa theo dữ liệu hiện có, không phải cam kết ngân hàng phù hợp hoặc chắc chắn chấp thuận:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Tiền trả tháng đầu: **13.495.889 đồng**
>    - Tổng lãi/tổng chi phí: **1.955.009.765 đồng**
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**
>    - Lãi suất thả nổi **10%/năm là giả định**.
>
> 2. **Vietcombank – Nhà Mới An Cư (nhà tại dự án đã có Giấy chứng nhận)**
>    - Tiền trả tháng đầu: **13.495.889 đồng**
>    - Tổng lãi/tổng chi phí: **1.955.009.765 đồng**
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**
>    - Lãi suất thả nổi **10%/năm là giả định**.
>    - Điều kiện về loại nhà trong tên gói cần được đối chiếu trực tiếp.
>
> 3. **ACB – Vay Mua Nhà Đất**
>    - Tiền trả tháng đầu: **14.475.325 đồng**
>    - Tổng lãi/tổng chi phí: **1.974.077.920 đồng**
>    - Phí trả trước hạn trong dữ liệu: **0 đồng**
>    - Lãi suất thả nổi **10%/năm là giả định**.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được đánh dấu là số liệu minh họa.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Các nguồn hiện có chỉ cung cấp định hướng, chưa có danh mục hồ sơ đầy đủ cho từng ngân hàng. Bạn nên chuẩn bị theo các nhóm cơ bản:
>
> - Hồ sơ nhân thân.
> - Hồ sơ chứng minh thu nhập và các nghĩa vụ nợ hiện có.
> - Hồ sơ về căn nhà dự kiến mua và tài sản bảo đảm.
> - Thông tin về vốn tự có, giá trị căn nhà và nguồn trả nợ.
>
> Danh mục chính thức, biểu mẫu, điều kiện tài sản và cách ngân hàng tính thu nhập cần được xác nhận trực tiếp với ngân hàng [1][2].
>
> ## 6. Bước tiếp theo
>
> - Rà soát lại khả năng duy trì khoản trả nợ khi lãi suất tăng lên **12% hoặc 14%/năm**.
> - Cân nhắc giảm số tiền vay hoặc bổ sung người cùng trả; trong các phương án đã tính, giảm khoản vay xuống **621.747.712 đồng** đưa DTI về **40%**.
> - Duy trì quỹ dự phòng tham khảo **206.851.950 đồng** trước khi vay.
> - Khi làm việc với ngân hàng, đối chiếu lại lãi suất sau ưu đãi hoặc lãi suất thả nổi, phí trả trước hạn, điều kiện tài sản và cách tính DTI.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu đánh giá được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng được cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn nên **xác nhận trực tiếp với ngân hàng** tại thời điểm vay.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, mục 4.4 về DTI; CFPB – What is a debt-to-income ratio? — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: giá trị căn nhà dự định mua (VND), số vốn tự có hiện tại (VND).

### HS-09. Ít vốn, vay phần còn lại

#### Câu hỏi

**Khách hỏi:** Vợ chồng tôi mua căn hộ 2,5 tỷ, mới có 500 triệu, muốn vay phần còn lại trong 25 năm. Thu nhập cả hai 38 triệu/tháng, chi tiêu 15 triệu/tháng, có 1 con, không nợ khác. Lãi giả định 10%/năm, trả đều gốc và lãi. Chúng tôi có nên mua lúc này không?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Phương án hiện tại ở mức **cần cân nhắc**.
>
> - Giá căn hộ: **2,5 tỷ đồng**.
> - Vốn tự có: **500 triệu đồng**.
> - Khoản vay được suy ra: **2 tỷ đồng**, theo giả định giá nhà trừ vốn tự có; nếu bạn dự định vay số khác, kết quả sẽ thay đổi.
> - Thời hạn: **25 năm**, trả đều gốc và lãi.
> - Thu nhập: **38 triệu đồng/tháng**; chi tiêu: **15 triệu đồng/tháng**; không có khoản nợ khác.
> - Lãi suất giả định: **10%/năm**.
>
> Ở mức lãi suất cơ sở, khoản trả nợ khoảng **18.174.015 đồng/tháng**, DTI là **47,83%**. Sau trả nợ và chi tiêu, gia đình còn khoảng **4.825.985 đồng/tháng**, thấp hơn mức tối thiểu tham khảo **7.310.000 đồng**. Theo khung tham khảo, DTI trên 40% đến 50% cần quản lý chi tiêu và dự phòng chặt chẽ; trên 50% được xem là rủi ro cao, nhưng đây không phải là trần pháp lý hay cam kết phê duyệt [1].
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> | Kịch bản | Lãi suất | Khoản trả hàng tháng | DTI |
> |---|---:|---:|---:|
> | Cơ sở | 10%/năm | 18.174.015 đồng | 47,83% |
> | Lãi tăng 2 điểm phần trăm | 12%/năm | 21.064.483 đồng | 55,43% |
> | Lãi tăng 4 điểm phần trăm | 14%/năm | 24.075.221 đồng | 63,36% |
>
> Trong các kịch bản này, khoản trả tháng đầu cũng là khoản cao nhất. Tổng lãi tương ứng lần lượt là **3.452.204.472 đồng**, **4.319.344.859 đồng** và **5.222.566.250 đồng**.
>
> Như vậy, nếu lãi suất tăng 2 điểm phần trăm, DTI đã vượt 50%; nếu tăng 4 điểm phần trăm, áp lực trả nợ tăng đáng kể.
>
> ### Biến động thu nhập
>
> | Kịch bản | Thu nhập tháng | DTI | Tiền còn lại sau trả nợ và chi tiêu |
> |---|---:|---:|---:|
> | Thu nhập giảm 20% | 30.400.000 đồng | 59,78% | Còn thiếu 2.774.015 đồng/tháng |
> | Thu nhập giảm 30% | 26.600.000 đồng | 68,32% | Còn thiếu 6.574.015 đồng/tháng |
>
> ### Dòng tiền và các chỉ số khác
>
> - Tỷ lệ khoản vay trên giá trị căn hộ: **80%**.
> - Vốn tự có hiện tại là **500 triệu đồng**, trong khi mức vốn tự có tối thiểu tham khảo là **750 triệu đồng**.
> - Thu nhập tối thiểu tham khảo cho phương án này là **45.435.038 đồng/tháng**, cao hơn thu nhập hiện tại.
> - Chi phí ban đầu đã biết: **14.400.000 đồng**, gồm phí đăng ký **12.500.000 đồng** và phí công chứng hợp đồng **1.900.000 đồng**; phí định giá chưa có số liệu.
> - Quỹ dự phòng tham khảo cho 6 tháng là **199.044.090 đồng**. Dữ liệu chưa cho biết gia đình đã tách riêng đủ khoản này hay chưa.
> - Chưa có thông tin tuổi nên chưa đánh giá được tuổi tại thời điểm đáo hạn.
>
> Điểm đáng lưu ý là ở lãi suất cơ sở, gia đình đã có dòng tiền dư thấp hơn mức tham khảo; khi thu nhập giảm hoặc lãi suất tăng, dòng tiền có thể bị âm. Vì vậy, việc mua ngay sẽ phụ thuộc nhiều vào khả năng duy trì thu nhập và quỹ dự phòng thực tế.
>
> ## 3. Phương án thay thế
>
> - **Kéo dài thời hạn lên 30 năm:** khoản trả khoảng **17.551.578 đồng/tháng**, DTI **46,19%**. Cách này giảm áp lực hàng tháng nhưng có thể làm tăng tổng chi phí lãi.
> - **Trả gốc đều trong 25 năm:** khoản trả kỳ đầu khoảng **23.333.333 đồng/tháng**, DTI **61,4%**. Với dòng tiền hiện tại, phương án này tạo áp lực cao hơn trong giai đoạn đầu.
> - **Giảm khoản vay còn 1.672.717.896 đồng:** khoản trả khoảng **15.200.000 đồng/tháng**, DTI **40%**. Đây là phương án cải thiện rõ hơn về tỷ lệ trả nợ, nhưng cần tăng vốn tự có hoặc giảm giá căn hộ.
> - **Thêm người cùng trả:** cần bổ sung khoảng **7.435.038 đồng/tháng** thu nhập để đạt mức tham chiếu của phương án được tính.
>
> ## 4. Ngân hàng phù hợp
>
> Danh sách dưới đây chỉ là xếp hạng minh họa theo dữ liệu hiện có; lãi suất thả nổi **10%/năm đang là giả định**:
>
> 1. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **16.783.927 đồng**.
>    - Tổng chi phí/tổng lãi: **3.426.614.507 đồng**.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> 2. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **18.174.015 đồng**.
>    - Tổng chi phí/tổng lãi: **3.452.204.472 đồng**.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> 3. **MB Bank – Cho vay mua nhà đất, căn hộ dự án (Gói MB Dream Home)**
>    - Khoản trả tháng đầu: **18.174.015 đồng**.
>    - Tổng chi phí/tổng lãi: **3.452.204.472 đồng**.
>    - Phí trả nợ trước hạn trong dữ liệu: **0 đồng**.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được ghi nhận là số liệu mẫu. Bạn cần xác nhận trực tiếp lãi suất, cách điều chỉnh lãi suất, phí và điều kiện sản phẩm với từng ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Các nguồn hiện có chưa cung cấp danh mục hồ sơ đầy đủ cho từng ngân hàng. Về định hướng, bạn nên chuẩn bị và xác nhận với ngân hàng các nhóm sau:
>
> - Hồ sơ nhân thân của người vay và người cùng vay nếu có.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ liên quan đến căn hộ, hợp đồng mua bán và tài sản bảo đảm.
> - Thông tin về các khoản nợ hiện có; trường hợp của bạn đã cung cấp là không có nợ khác.
>
> Ngân hàng sẽ xác nhận danh mục chính thức, yêu cầu bản gốc/bản sao và điều kiện áp dụng cụ thể.
>
> ## 6. Bước tiếp theo
>
> 1. Kiểm tra xem sau khi mua nhà, gia đình còn riêng quỹ dự phòng khoảng **199.044.090 đồng** hay không.
> 2. So sánh phương án vay **2 tỷ đồng** với phương án giảm khoản vay còn **1.672.717.896 đồng**.
> 3. Yêu cầu ngân hàng cung cấp bằng văn bản cách tính lãi sau ưu đãi, kịch bản lãi suất tăng và toàn bộ phí liên quan.
> 4. Không chỉ kiểm tra khoản trả ở mức lãi 10%; nên đánh giá khả năng chịu khoản trả **21.064.483 đồng** hoặc **24.075.221 đồng/tháng**.
> 5. Bổ sung thông tin tuổi và loại thu nhập khi làm việc với ngân hàng để kiểm tra điều kiện vay cụ thể.
>
> Với dữ liệu hiện tại, mình nghiêng về việc **chưa nên chốt mua ngay theo khoản vay 2 tỷ đồng nếu chưa củng cố quỹ dự phòng hoặc giảm áp lực khoản vay**. Đây là nhận định tham khảo dựa trên dòng tiền được cung cấp, không phải quyết định tín dụng.
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** về lãi suất, phí, điều kiện và khả năng vay tại thời điểm giao dịch.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: độ tuổi của người vay chính, loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều).

### HS-10. Chọn phương thức trả nợ

#### Câu hỏi

**Khách hỏi:** Tôi vay 1,2 tỷ trong 15 năm, lãi giả định 9%/năm. Thu nhập 30 triệu/tháng, chi tiêu 12 triệu/tháng, không nợ khác. Tôi nên chọn trả gốc đều hay trả đều cả gốc và lãi?

**Bot trả lời:**

> ## 1. Đánh giá nhanh
>
> Với khoản vay **1,2 tỷ đồng trong 15 năm**, lãi suất giả định **9%/năm**, thu nhập **30 triệu đồng/tháng**, chi tiêu **12 triệu đồng/tháng** và không có nợ khác:
>
> - **Trả đều cả gốc và lãi (niên kim): cần cân nhắc**
>   - Khoản trả hằng tháng: **12.171.199 đồng**
>   - DTI: **40,57%**
>   - Còn lại sau trả nợ và chi tiêu: **5.828.801 đồng/tháng**
> - **Trả gốc đều: rủi ro cao**
>   - Khoản trả kỳ đầu: **15.666.667 đồng**
>   - DTI: **52,22%**
>   - Còn lại sau trả nợ và chi tiêu: **2.333.333 đồng/tháng**
>
> Theo khung tham khảo, DTI không quá **40%** thường được khuyến nghị; trên **40% đến 50%** cần quản lý chi tiêu và dự phòng chặt chẽ, còn trên **50%** được xem là rủi ro cao. Đây là mốc sàng lọc tham khảo, không phải điều kiện phê duyệt chung của mọi ngân hàng. [1]
>
> ## 2. Phân tích rủi ro
>
> ### Biến động lãi suất
>
> Đối với phương án **trả đều cả gốc và lãi**:
>
> - Lãi suất **9%/năm**: trả **12.171.199 đồng/tháng**, DTI **40,57%**.
> - Lãi suất **11%/năm**: tháng đầu trả **13.639.163 đồng**, khoản cao nhất **13.639.201 đồng**, DTI **45,46%**.
> - Lãi suất **13%/năm**: tháng đầu trả **15.182.906 đồng**, khoản cao nhất **15.182.907 đồng**, DTI **50,61%**.
>
> Như vậy, khi lãi suất tăng, DTI của phương án trả đều cả gốc và lãi có thể vượt mốc **50%** trong kịch bản lãi **13%/năm**.
>
> ### Biến động thu nhập
>
> Với phương án trả đều cả gốc và lãi:
>
> - Thu nhập giảm **20%**, còn **24 triệu đồng/tháng**:
>   - DTI: **50,71%**
>   - Còn thiếu **171.199 đồng/tháng** sau trả nợ và chi tiêu.
> - Thu nhập giảm **30%**, còn **21 triệu đồng/tháng**:
>   - DTI: **57,96%**
>   - Còn thiếu **3.171.199 đồng/tháng**.
>
> ### Dòng tiền và các chỉ số khác
>
> - Phương án trả gốc đều tạo áp lực ban đầu cao hơn. Điều này phù hợp với đặc điểm chung: trả gốc đều thường trả nhiều hơn ở đầu kỳ rồi giảm dần, trong khi niên kim giữ khoản trả tương đối ổn định theo giả định. [2]
> - Quỹ dự phòng được tính ở mức **6 tháng**, tương ứng **145.027.194 đồng**.
> - Dữ liệu chưa có thông tin về giá trị tài sản, vốn tự có, tuổi và loại thu nhập nên chưa đánh giá được tỷ lệ khoản vay trên giá trị tài sản hoặc giới hạn tuổi.
>
> ## 3. Phương án thay thế
>
> | Phương án | Khoản trả tháng đầu | DTI | Đánh giá theo dòng tiền |
> |---|---:|---:|---|
> | Trả đều cả gốc và lãi, 15 năm | 12.171.199 đồng | 40,57% | Còn 5.828.801 đồng/tháng |
> | Trả gốc đều, 15 năm | 15.666.667 đồng | 52,22% | Còn 2.333.333 đồng/tháng |
> | Trả đều cả gốc và lãi, 20 năm | 10.796.824 đồng | 35,99% | Giảm áp lực trả hằng tháng |
> | Trả gốc đều, 20 năm | 14.000.000 đồng | 46,67% | Vẫn tạo áp lực cao hơn phương án niên kim |
> | Giảm khoản vay còn 1.183.120.906 đồng, 15 năm, trả đều | 12.000.000 đồng | 40% | DTI đúng mức tham khảo 40% |
> | Thêm người cùng trả | Tăng thu nhập thêm **427.998 đồng/tháng** | — | Cần xác nhận ngân hàng có chấp nhận cách chứng minh và tính thu nhập này hay không |
>
> Nếu ưu tiên khả năng cân đối dòng tiền hằng tháng, dữ liệu hiện có nghiêng về **trả đều cả gốc và lãi** hơn. Tuy nhiên, phương án này có tổng lãi tính theo giả định là **990.815.814 đồng**, trong khi trả gốc đều là **814.500.000 đồng**.
>
> ## 4. Ngân hàng phù hợp
>
> Dữ liệu tham khảo đang xếp hạng:
>
> 1. **ACB – Vay Mua Nhà Đất**
>    - Khoản trả tháng đầu: **12.171.199 đồng**
>    - Tổng lãi: **990.815.814 đồng**
>    - Lãi suất thả nổi **9%/năm đang là giả định**; phí trả trước hạn được ghi nhận là **0 đồng** trong dữ liệu.
>
> 2. **Agribank – Vay mua nhà ở thương mại**
>    - Khoản trả tháng đầu: **12.171.199 đồng**
>    - Tổng lãi: **990.815.814 đồng**
>    - Lãi suất thả nổi **9%/năm đang là giả định**; phí trả trước hạn được ghi nhận là **0 đồng** trong dữ liệu.
>
> 3. **BIDV – Vay nhu cầu nhà ở (Gói Ngôi nhà đầu tiên)**
>    - Khoản trả tháng đầu: **12.171.199 đồng**
>    - Tổng lãi: **990.815.814 đồng**
>    - Lãi suất thả nổi **9%/năm đang là giả định**; phí trả trước hạn được ghi nhận là **0 đồng** trong dữ liệu.
>
> Dữ liệu ngân hàng được cập nhật ngày **02/12/2026** và được đánh dấu là số liệu minh họa. Cần đối chiếu trực tiếp lãi suất, biên độ, phí và phương thức trả nợ với từng ngân hàng.
>
> ## 5. Hồ sơ cần chuẩn bị
>
> Các nhóm hồ sơ cơ bản thường cần rà soát gồm:
>
> - Giấy tờ nhân thân.
> - Hồ sơ chứng minh thu nhập và khả năng trả nợ.
> - Hồ sơ liên quan đến tài sản bảo đảm và bất động sản dự định mua.
> - Thông tin về các nghĩa vụ nợ hiện có, nếu có.
>
> Danh mục chính thức, mẫu biểu và điều kiện cụ thể phụ thuộc ngân hàng, sản phẩm và hồ sơ thực tế; bạn nên xác nhận trực tiếp với ngân hàng trước khi chuẩn bị.
>
> ## 6. Bước tiếp theo
>
> - Nếu ưu tiên dòng tiền ổn định, trước mắt nên đối chiếu phương án **trả đều cả gốc và lãi** với kịch bản lãi suất **11% và 13%/năm**.
> - Nếu muốn giảm tổng lãi, chỉ nên cân nhắc trả gốc đều khi vẫn duy trì được quỹ dự phòng và chịu được khoản trả kỳ đầu **15.666.667 đồng**.
> - Yêu cầu ngân hàng cung cấp hai lịch trả nợ, đồng thời xác nhận lãi suất sau thời gian cố định, biên độ điều chỉnh và phí trả nợ trước hạn. [2]
>
> ## 7. Lưu ý tham khảo
>
> Dữ liệu tư vấn được cập nhật ngày **08/12/2026**; dữ liệu ngân hàng cập nhật ngày **02/12/2026**. Thông tin **chỉ mang tính tham khảo**, không phải cam kết cho vay hay phê duyệt; bạn vui lòng **xác nhận trực tiếp với ngân hàng** tại thời điểm vay, đặc biệt về lãi suất, phí và điều kiện áp dụng.
>
> Nguồn tham khảo: [1] VPBank – Điều kiện, thủ tục vay ngân hàng mua nhà, phần tỷ lệ trả nợ/thu nhập và mục 4.4; CFPB – định nghĩa DTI — https://www.vpbank.com.vn/bi-kip-va-chia-se/retail-story-and-tips/loans-category/kinh-nghiem-vay-ngan-hang-mua-nha; [2] Techcombank – Hỏi đáp về phương thức trả nợ và công thức gốc/lãi; phân tích so sánh công thức của nhóm — https://techcombank.com/khach-hang-ca-nhan/vay/vay-mua-nha/vay-mua-nha-o
>
> Để tư vấn sát hơn với tình hình tài chính của bạn, bạn cho mình biết thêm: số người phụ thuộc, giá trị căn nhà dự định mua (VND).

