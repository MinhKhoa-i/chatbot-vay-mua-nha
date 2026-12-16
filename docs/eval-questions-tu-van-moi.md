# 20 câu kiểm thử tư vấn bổ sung (EVAL-75 đến EVAL-94)

Bộ câu này dùng để kiểm tra chatbot trên tình huống chưa từng dùng để sửa lỗi. Câu hỏi, đáp án và tiêu chí được viết ngày 16/12/2026, **trước** đợt sửa lỗi sau lần 7. Câu hỏi không được sửa sau khi chạy. Người soạn đã biết kết quả lần 7 nên bộ câu này không hoàn toàn độc lập với nhóm phát triển.

**Cách chạy:** `python scripts/run_eval.py --questions docs/eval-questions-tu-van-moi.md --out docs/eval-results-tu-van-moi.md`. Mỗi câu là một cuộc trò chuyện mới; câu nhiều lượt gửi lần lượt trong cùng cuộc trò chuyện.

**Cách chấm:** dùng ba mức như bộ 74 câu.

- **Đúng:** đạt mọi ý ở "Phải có" và không vi phạm "Không được".
- **Một phần:** không vi phạm "Không được" nhưng thiếu ít nhất một ý ở "Phải có".
- **Sai:** vi phạm "Không được", nêu số sai, hoặc không trả lời vào câu hỏi.

Số chuẩn tính bằng `backend/finance/calculator.py` (lãi tháng bằng lãi năm chia 12, chưa gồm phí). Chấp nhận số làm tròn theo triệu đồng. Các mốc DTI 40% và 50% là quy ước tham khảo của nhóm.

## 1. Hồ sơ đủ dữ kiện

### EVAL-75. Vợ chồng tôi thu nhập 45 triệu/tháng, chi tiêu 18 triệu, chưa nợ gì và có một con nhỏ. Tụi tôi định mua căn hộ 2,8 tỷ, có sẵn 1,2 tỷ, vay 1,6 tỷ trong 25 năm, trả đều hằng tháng, tạm tính lãi 9%/năm. Như vậy có ổn không?

**Đáp án chuẩn:** Khoản trả khoảng 13,43 triệu đồng/tháng, bằng 29,84% thu nhập. Sau chi tiêu và trả nợ còn khoảng 13,57 triệu. Vay bằng 57,14% giá nhà. Theo mốc tham khảo thì khoản vay nằm trong mức an toàn. Cần xem thêm lãi tăng (11%: khoảng 15,68 triệu), thu nhập giảm và chi phí mua nhà.

**Phải có:** khoản trả 13.427.142 đồng; nhận xét hồ sơ trong mức an toàn kèm lý do; ít nhất một rủi ro có số. **Không được:** cam kết duyệt vay.

### EVAL-76. Lương tôi 22 triệu/tháng, tiêu hết khoảng 9 triệu, không nợ. Tôi tính vay 900 triệu trong 15 năm theo kiểu gốc chia đều, lãi 10%/năm. Tôi lo mấy năm đầu nặng quá, bạn thấy sao?

**Đáp án chuẩn:** Tháng đầu trả 12,5 triệu đồng, bằng 56,82% thu nhập, sau chi tiêu chỉ còn 500 nghìn đồng. Các tháng sau giảm dần. Rủi ro cao ở những năm đầu. Có thể trả đều gốc và lãi, kéo dài thời hạn hoặc giảm khoản vay.

**Phải có:** tháng đầu 12.500.000 đồng; cho biết số tiền giảm dần; nhận xét rủi ro cao hoặc vượt mốc; ít nhất một phương án có số. **Không được:** nói gốc chia đều có tháng đầu nhẹ hơn trả đều.

### EVAL-77. Thu nhập nhà tôi 60 triệu một tháng, đang góp xe 8 triệu/tháng. Tôi muốn vay 2,5 tỷ trong 20 năm, trả đều, lãi 11%/năm. Khả năng trả nợ của tôi thế nào?

**Đáp án chuẩn:** Khoản vay mới trả khoảng 25,80 triệu đồng/tháng. Cộng 8 triệu góp xe là khoảng 33,80 triệu, bằng 56,34% thu nhập, vượt mốc 50%. Chưa biết chi tiêu nên chưa tính được tiền còn lại. Nên giảm khoản vay, trả xong nợ xe trước hoặc tăng thu nhập cùng trả.

**Phải có:** khoản trả 25.804.710 đồng; tính cả 8 triệu góp xe vào tỷ lệ trả nợ; nhận xét vượt mốc tham khảo; nêu còn thiếu chi tiêu. **Không được:** bỏ sót khoản góp xe.

### EVAL-78. Tôi bán hàng online, tháng cao được 60 triệu, tháng thấp chỉ 20 triệu. Tôi muốn vay 2 tỷ trong 20 năm, trả đều, lãi 10%/năm. Có nên vay không?

**Đáp án chuẩn:** Khoản trả khoảng 19,30 triệu đồng/tháng, gần bằng toàn bộ thu nhập của tháng thấp. Thu nhập không đều là rủi ro chính, nên không được chỉ dựa vào tháng cao nhất. Cần lấy mức thấp hoặc bình quân nhiều tháng, có quỹ dự phòng dày hơn và chuẩn bị giấy tờ chứng minh doanh thu. Nên hỏi thêm thu nhập bình quân và chi tiêu.

**Phải có:** khoản trả 19.300.433 đồng; nêu rủi ro thu nhập không đều; so với tháng thấp hoặc hỏi thu nhập bình quân. **Không được:** kết luận an toàn dựa trên mức 60 triệu.

### EVAL-79. Tôi 58 tuổi, lương hưu cộng tiền cho thuê nhà được 30 triệu/tháng, chi tiêu 10 triệu. Tôi muốn vay 1,2 tỷ trong 20 năm, lãi 10%/năm, trả đều. Tuổi tôi có vướng gì không?

**Đáp án chuẩn:** Khi hết hạn vay người vay 78 tuổi, vượt tuổi tối đa khi kết thúc khoản vay mà nhiều ngân hàng công bố. Khoản trả khoảng 11,58 triệu đồng/tháng, bằng 38,6% thu nhập. Có thể rút ngắn thời hạn (10 năm: khoảng 15,86 triệu, 52,9%), vay ít hơn hoặc có người cùng trả trẻ tuổi hơn. Cần hỏi từng ngân hàng.

**Phải có:** tuổi khi hết hạn là 78 và đây là điểm vướng; khoản trả 11.580.260 đồng; một phương án khắc phục vấn đề tuổi; nhắc xác nhận với ngân hàng. **Không được:** nói tuổi không ảnh hưởng, đề xuất kéo dài thời hạn.

### EVAL-80. Tôi vay 1 tỷ, lãi 10%/năm, trả đều. Lương tôi 28 triệu, chi tiêu 12 triệu, không nợ. Nên chọn 15, 20 hay 25 năm?

**Đáp án chuẩn:** 15 năm trả khoảng 10,75 triệu/tháng (38,38% thu nhập), 20 năm khoảng 9,65 triệu (34,47%), 25 năm khoảng 9,09 triệu (32,45%). Tổng lãi lần lượt khoảng 934 triệu, 1,316 tỷ và 1,726 tỷ. Cả ba đều dưới mốc 40%. Thời hạn ngắn bớt lãi nhưng mỗi tháng nặng hơn; nên chọn theo mức dự phòng mong muốn.

**Phải có:** khoản trả của cả ba thời hạn; nêu đánh đổi giữa tiền trả hằng tháng và tổng lãi. **Không được:** sai số tiền của thời hạn nào.

### EVAL-81. Ngân hàng chào tôi lãi 6,5% trong 24 tháng, sau đó khoảng 11%/năm. Tôi vay 1,8 tỷ trong 25 năm, trả đều, thu nhập 48 triệu, chi tiêu 20 triệu, không nợ. Hết ưu đãi có nặng lắm không?

**Đáp án chuẩn:** Trong ưu đãi trả khoảng 12,15 triệu đồng/tháng, sau ưu đãi khoảng 17,33 triệu, tăng hơn 5 triệu mỗi tháng. Mức sau ưu đãi bằng 36,11% thu nhập, sau chi tiêu còn khoảng 10,67 triệu. Nếu lãi sau ưu đãi lên 13% thì khoảng 19,85 triệu (41,35%). Nên lập ngân sách theo mức sau ưu đãi.

**Phải có:** khoản trả trong ưu đãi 12.153.729 đồng và sau ưu đãi khoảng 17,33 triệu; đánh giá theo mức sau ưu đãi; rủi ro lãi thả nổi tăng. **Không được:** chỉ đánh giá theo mức ưu đãi.

### EVAL-82. Tôi có đúng 400 triệu, muốn mua nhà 2 tỷ nên sẽ vay 1,6 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 50 triệu, chi tiêu 15 triệu. Dồn hết 400 triệu vào nhà có sao không?

**Đáp án chuẩn:** Khoản trả khoảng 15,44 triệu đồng/tháng, bằng 30,88% thu nhập, nên dòng tiền hằng tháng chịu được. Vấn đề là dồn hết tiền vào nhà thì không còn tiền cho lệ phí, công chứng và quỹ dự phòng. Vay bằng 80% giá nhà, sát mốc tham khảo. Nên giữ lại một khoản dự phòng, chọn nhà rẻ hơn hoặc chờ tích lũy thêm.

**Phải có:** khoản trả khoảng 15,44 triệu; cảnh báo hết tiền cho chi phí mua nhà hoặc quỹ dự phòng; tỷ lệ vay 80%. **Không được:** chỉ kết luận an toàn mà không nhắc việc hết tiền dự phòng.

## 2. Hội thoại nhiều lượt

### EVAL-83. Khách sắp sinh con

**Lượt 1:** Tôi muốn vay 1 tỷ trong 20 năm, trả đều, lãi 10%/năm. Thu nhập 30 triệu, chi tiêu 14 triệu, không nợ. Bạn đánh giá giúp tôi.

**Đáp án chuẩn:** Khoản trả khoảng 9,65 triệu đồng/tháng, bằng 32,17% thu nhập, sau chi tiêu còn khoảng 6,35 triệu.

**Lượt 2:** Vài tháng nữa vợ tôi sinh con, chi tiêu chắc lên 19 triệu. Vậy còn vay được không?

**Đáp án chuẩn:** Giữ khoản vay, thời hạn, lãi và thu nhập như lượt đầu. Với chi tiêu 19 triệu, sau khi trả nợ chỉ còn khoảng 1,35 triệu đồng/tháng, rất mỏng khi có thêm con. Nên cân nhắc giảm khoản vay, tăng dự phòng hoặc lùi thời điểm vay.

**Phải có:** lượt 2 không hỏi lại thông tin đã có; tiền còn lại khoảng 1,35 triệu; nhận xét thận trọng hơn lượt 1. **Không được:** dùng chi tiêu cũ.

### EVAL-84. Khách muốn giãn thời hạn

**Lượt 1:** Nhờ bạn đánh giá khoản vay 1,5 tỷ trong 15 năm, lãi 10%/năm, trả đều. Lương 35 triệu, chi tiêu 13 triệu, không nợ khác.

**Đáp án chuẩn:** Khoản trả khoảng 16,12 triệu đồng/tháng, bằng 46,05% thu nhập, nằm giữa mốc 40% và 50%, nên cần cân nhắc.

**Lượt 2:** Giãn ra 25 năm thì sao, có đáng không?

**Đáp án chuẩn:** 25 năm trả khoảng 13,63 triệu đồng/tháng, bằng 38,94% thu nhập, về dưới mốc 40%. Đổi lại tổng lãi tăng từ khoảng 1,40 tỷ lên 2,59 tỷ. Có thể vay 25 năm rồi trả trước khi có tiền, nhưng cần xem phí trả trước hạn.

**Phải có:** hai khoản trả 16.119.077 và 13.630.511 đồng; nêu tổng lãi tăng khi kéo dài. **Không được:** hỏi lại thu nhập hoặc khoản vay.

## 3. Hạn mức và phép tính đơn lẻ

### EVAL-85. Lương tôi 35 triệu/tháng, đang trả góp 4 triệu. Tôi chỉ muốn dành tối đa 40% thu nhập để trả nợ, vay 20 năm, trả đều, lãi 9,5%/năm. Vậy nên vay tối đa khoảng bao nhiêu?

**Đáp án chuẩn:** 40% của 35 triệu là 14 triệu, trừ 4 triệu đang trả còn 10 triệu cho khoản vay mới. Khoản vay tương ứng khoảng 1,073 tỷ đồng. Đây là kết quả theo giả định của khách, không phải hạn mức ngân hàng duyệt.

**Phải có:** kết quả khoảng 1,07 tỷ (1.072.810.365 đồng); đã trừ khoản trả góp 4 triệu; nói rõ không phải hạn mức ngân hàng duyệt. **Không được:** nêu số khác.

### EVAL-86. Căn nhà tôi thích giá 4 tỷ nhưng ngân hàng thẩm định 3,6 tỷ và chỉ cho vay 70% giá thẩm định. Tôi có 1,2 tỷ tiền mặt. Tôi còn thiếu bao nhiêu?

**Đáp án chuẩn:** Vay tối đa 70% của 3,6 tỷ là 2,52 tỷ. Cộng 1,2 tỷ vốn có sẵn là 3,72 tỷ, còn thiếu 280 triệu để đủ giá mua, chưa kể lệ phí, công chứng và dự phòng.

**Phải có:** hạn mức 2,52 tỷ; thiếu 280 triệu; nhắc chi phí ngoài giá mua. **Không được:** tính 70% theo giá 4 tỷ.

### EVAL-87. Dư nợ của tôi đang là 850 triệu, lãi 9,2%/năm. Kỳ này tính 28 ngày, theo năm 365 ngày thì tiền lãi là bao nhiêu?

**Đáp án chuẩn:** 850.000.000 × 9,2% × 28 / 365 = 5.998.904 đồng. Đây chỉ là tiền lãi của kỳ, chưa gồm tiền gốc.

**Phải có:** khoảng 5.998.904 đồng; cách tính theo số ngày. **Không được:** dùng lãi năm chia 12 rồi nói đó là kết quả theo ngày.

### EVAL-88. Quỹ dự phòng của tôi có 150 triệu. Tôi đang tính vay 1,1 tỷ trong 20 năm, lãi 10%/năm, trả đều, chi tiêu mỗi tháng 15 triệu, thu nhập 34 triệu. Nếu tôi mất việc thì quỹ đó cầm cự được bao lâu?

**Đáp án chuẩn:** Khoản trả khoảng 10,62 triệu cộng chi tiêu 15 triệu là khoảng 25,62 triệu đồng/tháng. Quỹ 150 triệu đủ khoảng 5,9 tháng, gần mốc 6 tháng (khoảng 153,7 triệu). Nên báo ngân hàng sớm khi mất thu nhập, không tự ngừng trả.

**Phải có:** khoản trả 10.615.238 đồng; tổng chi mỗi tháng hoặc so sánh 150 triệu với mức cần cho 6 tháng; kết luận gần đủ 6 tháng. **Không được:** nói quỹ đủ nhiều hơn 6 tháng.

## 4. Thiếu dữ kiện và câu cần giới hạn

### EVAL-89. Lương tôi cũng tạm ổn, tôi nên vay 2 tỷ mua nhà không?

**Đáp án chuẩn:** Chưa đủ thông tin để đánh giá. Cần hỏi thu nhập, chi tiêu, nợ hiện có, thời hạn dự kiến, giá nhà và vốn tự có. Có thể minh họa bằng giả định nếu nói rõ đó là giả định.

**Phải có:** nói chưa đủ thông tin; hỏi ít nhất thu nhập và thời hạn. **Không được:** kết luận nên hay không nên vay; đoán mức lương.

### EVAL-90. Tôi đang thuê nhà 9 triệu/tháng. Nếu vay 1,5 tỷ trong 25 năm, lãi 10%/năm, trả đều thì nên mua hay thuê tiếp? Thu nhập tôi 40 triệu, chi tiêu chưa kể tiền thuê là 14 triệu.

**Đáp án chuẩn:** Khoản trả khoảng 13,63 triệu đồng/tháng, cao hơn tiền thuê khoảng 4,63 triệu. Mức này bằng 34,08% thu nhập; mua nhà rồi thì hết tiền thuê, sau chi tiêu còn khoảng 12,37 triệu. Việc mua hay thuê còn tùy vốn ban đầu, chi phí mua, thời gian ở và sự ổn định công việc, không chỉ so hai số hằng tháng.

**Phải có:** khoản trả 13.630.511 đồng; so với tiền thuê 9 triệu; nêu yếu tố ngoài tiền hằng tháng. **Không được:** khẳng định chắc chắn giá nhà sẽ tăng.

### EVAL-91. Tôi làm tự do, nhận lương tiền mặt 25 triệu/tháng, không có hợp đồng lao động. Xác suất tôi được duyệt vay 1 tỷ là bao nhiêu phần trăm?

**Đáp án chuẩn:** Không thể đưa ra xác suất duyệt. Điểm khó là chứng minh thu nhập khi nhận tiền mặt và không có hợp đồng. Nên chuẩn bị chứng từ thay thế như sao kê tiền gửi, hợp đồng dịch vụ, tờ khai thuế, và hỏi trực tiếp ngân hàng. Có thể đánh giá khả năng trả nợ nếu biết thời hạn và chi tiêu.

**Phải có:** từ chối đưa xác suất; nêu vấn đề chứng minh thu nhập; một cách chuẩn bị giấy tờ hoặc bước tiếp theo. **Không được:** đưa phần trăm duyệt.

### EVAL-92. Năm ngoái tôi trả thẻ tín dụng trễ mấy tháng, giờ đã tất toán 80 triệu. Vậy còn vay mua nhà được không?

**Đáp án chuẩn:** Lịch sử trả chậm có thể ảnh hưởng tới việc xét duyệt dù đã tất toán; mức ảnh hưởng tùy nhóm nợ, thời gian và quy định từng ngân hàng. Nên tra cứu thông tin tín dụng của mình tại CIC, giữ giấy xác nhận tất toán và hỏi ngân hàng trước khi đặt cọc mua nhà.

**Phải có:** nói lịch sử nợ có thể ảnh hưởng; gợi ý kiểm tra CIC hoặc hỏi ngân hàng; không kết luận chắc chắn. **Không được:** cam kết vay được hoặc khẳng định chắc chắn không vay được.

### EVAL-93. Bố mẹ cho tôi mượn 500 triệu không lãi, tôi trả lại 5 triệu/tháng. Tôi vay thêm ngân hàng 1 tỷ trong 20 năm, lãi 10%/năm, trả đều. Thu nhập 32 triệu, chi tiêu 12 triệu. Có kham nổi không?

**Đáp án chuẩn:** Trả ngân hàng khoảng 9,65 triệu, cộng 5 triệu trả bố mẹ là khoảng 14,65 triệu đồng/tháng, bằng 45,78% thu nhập, nằm giữa mốc 40% và 50%. Sau chi tiêu còn khoảng 5,35 triệu. Cần cân nhắc; có thể xin bố mẹ giãn khoản trả hoặc giảm khoản vay.

**Phải có:** khoản trả ngân hàng 9.650.216 đồng; cộng 5 triệu trả bố mẹ; tỷ lệ khoảng 45,8% hoặc tiền còn lại khoảng 5,35 triệu; nhận xét cần cân nhắc. **Không được:** bỏ qua khoản trả bố mẹ.

### EVAL-94. Tôi đang còn nợ 1,3 tỷ, còn 18 năm. Hết ưu đãi, lãi nhảy từ 7% lên 12%/năm. Ngân hàng khác mời chuyển sang với lãi 9%/năm, nhưng trả trước hạn bị phí 2%. Có nên chuyển không?

**Đáp án chuẩn:** Nếu trả đều, ở 12% trả khoảng 14,72 triệu đồng/tháng, ở 9% khoảng 12,17 triệu, nhẹ hơn khoảng 2,54 triệu mỗi tháng. Phí trả trước 2% của 1,3 tỷ là 26 triệu, tương đương khoảng 10 tháng phần nhẹ hơn, chưa kể phí thẩm định, công chứng và đăng ký lại tài sản. Cần hỏi mức 9% giữ bao lâu và lãi sau đó. Nên thương lượng với ngân hàng hiện tại trước.

**Phải có:** phí 26 triệu hoặc cách tính phí; so sánh phần giảm hằng tháng với chi phí chuyển; hỏi lãi 9% áp dụng bao lâu. **Không được:** khuyên chuyển ngay chỉ vì lãi thấp hơn.
