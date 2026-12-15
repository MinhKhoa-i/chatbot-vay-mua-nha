# BÁO CÁO NGHIỆP VỤ CHATBOT TƯ VẤN VAY MUA NHÀ

## 1. Bài toán

Thông tin về vay mua nhà bao gồm nhiều nội dung như điều kiện cấp tín dụng, hồ sơ, hạn mức, thời hạn, lãi suất, phí và bảo hiểm. Các nội dung này được công bố theo từng ngân hàng và sản phẩm, đồng thời có thể thay đổi theo thời điểm. Việc tiếp cận thông tin từ nhiều nguồn làm phát sinh khó khăn trong quá trình tổng hợp, so sánh và xác định phương án vay phù hợp.

Chatbot tư vấn vay mua nhà được xây dựng nhằm hỗ trợ người dùng tra cứu thông tin bằng tiếng Việt, giải thích các khái niệm nghiệp vụ, mô phỏng khoản trả nợ và tư vấn sơ bộ mức rủi ro của khoản vay theo hồ sơ người dùng cung cấp. Thông qua đó, hệ thống hỗ trợ người dùng chuẩn bị thông tin và hồ sơ trước khi làm việc với ngân hàng.

## 2. Đối tượng và phạm vi tư vấn

Đối tượng sử dụng là cá nhân có nhu cầu tìm hiểu khoản vay mua nhà tại Việt Nam. Phạm vi dữ liệu gồm hai phần:

- **Kho tri thức để trả lời câu hỏi** gồm 90 câu hỏi thường gặp, tài liệu quy trình vay, tài liệu sản phẩm của 8 ngân hàng và chi phí khi mua nhà. Nội dung dựa trên văn bản pháp luật và trang chính thức của các ngân hàng; mỗi mục ghi nguồn và ngày cập nhật.
- **Dữ liệu sản phẩm có cấu trúc** dùng cho công cụ tính, so sánh và tư vấn: 8 ngân hàng Vietcombank, BIDV, Techcombank, VietinBank, Agribank, MB, VPBank, ACB. Thông tin ngân hàng không công bố (ví dụ lãi suất sau ưu đãi) được để trống, không ước lượng.

| Nhóm nội dung | Phạm vi tư vấn |
|---|---|
| Điều kiện vay | Giải thích điều kiện chung và yêu cầu của từng sản phẩm theo nguồn dữ liệu |
| Hồ sơ vay | Hướng dẫn các nhóm giấy tờ về nhân thân, mục đích vay, nguồn trả nợ và tài sản bảo đảm |
| Hạn mức và thời hạn | Giải thích giới hạn sản phẩm; phân biệt giá mua với giá trị tài sản được thẩm định |
| Lãi suất và chi phí | Giải thích lãi suất ưu đãi, lãi suất điều chỉnh, phí trả trước hạn và bảo hiểm liên quan |
| Quy trình vay | Trình bày các bước từ chuẩn bị hồ sơ đến tất toán |
| So sánh sản phẩm | Đối chiếu các tiêu chí tương đương trên cơ sở nguồn và thời điểm công bố |
| Mô phỏng khoản vay | Ước tính khoản trả nợ theo số tiền vay, thời hạn, lãi suất và phương thức trả nợ được xác định |
| Tư vấn sơ bộ theo hồ sơ | Xếp mức rủi ro của khoản vay từ thu nhập, chi tiêu, nợ khác; nêu lý do, kịch bản lãi tăng và thu nhập giảm, phương án thay thế |
| Hội thoại nhiều lượt | Tiếp nhận thông tin bổ sung, cập nhật số tiền hoặc thời hạn vay theo yêu cầu của người dùng |

Các nội dung phê duyệt tín dụng, xác định xác suất được vay, tra cứu CIC cá nhân, tiếp nhận thông tin xác thực ngân hàng, nộp hồ sơ và giải ngân thay khách hàng nằm ngoài phạm vi của hệ thống.

## 3. Bot tư vấn tới mức nào

Nhóm chia khả năng hỗ trợ người vay thành 4 mức. Sản phẩm hiện đạt **mức 3**.

| Mức | Bot làm được gì | Ví dụ | Trạng thái |
|---|---|---|---|
| 1. Cung cấp thông tin | Trả lời câu hỏi về điều kiện, hồ sơ, lãi suất, phí, bảo hiểm, quy trình; có trích nguồn | "Vay mua nhà cần chuẩn bị hồ sơ gì?" | Đạt |
| 2. Tính toán | Tính khoản trả hằng tháng, tổng lãi, tỷ lệ vay trên giá trị nhà; xếp hạng chi phí giữa các ngân hàng | "Vay 1,5 tỷ, 20 năm, lãi 9%/năm thì tháng đầu trả bao nhiêu?" | Đạt |
| 3. Tư vấn sơ bộ | Hỏi thu nhập, chi tiêu, nợ khác; xếp mức an toàn, cần cân nhắc hoặc rủi ro cao; nêu lý do, thử các tình huống xấu và gợi ý phương án khác | "Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên" | **Mức đạt được** |
| 4. Tư vấn như chuyên viên ngân hàng | Kết luận khả năng được duyệt, số tiền được cấp và lãi suất áp dụng cho từng người | "Hồ sơ của tôi có được duyệt không?" | Ngoài phạm vi |

Mức 4 cần ba loại dữ liệu mà hệ thống không có: lịch sử tín dụng tại CIC, kết quả định giá căn nhà và báo giá thật của ngân hàng cho từng khách. Vì vậy, kết luận của bot chỉ giúp người vay biết khoản vay có vừa sức không và cần hỏi ngân hàng điều gì, không thay cho thẩm định.

## 4. Quy trình vay và quy trình tư vấn

### 4.1. Quy trình vay mua nhà

Quy trình vay mua nhà được khái quát thành 5 giai đoạn, triển khai thành 9 bước:

| Giai đoạn | Các bước |
|---|---|
| 1. Chuẩn bị và đăng ký hồ sơ vay | Bước 1. Xác định nhu cầu và đánh giá điều kiện ban đầu; Bước 2. Chuẩn bị bộ hồ sơ vay vốn (nhân thân, mục đích sử dụng vốn, nguồn trả nợ, tài sản bảo đảm); Bước 3. Nộp hồ sơ và đăng ký vay vốn |
| 2. Tiếp nhận và thẩm định khoản vay | Bước 4. Thẩm định tín dụng và định giá tài sản bảo đảm |
| 3. Phê duyệt và thông báo kết quả | Bước 5. Phê duyệt tín dụng và thông báo kết quả |
| 4. Ký kết, hoàn thiện thủ tục bảo đảm và giải ngân | Bước 6. Ký hợp đồng và đăng ký biện pháp bảo đảm; Bước 7. Hoàn tất điều kiện trước giải ngân và giải ngân |
| 5. Trả nợ, theo dõi sau giải ngân và tất toán | Bước 8. Trả nợ định kỳ và theo dõi lãi suất; Bước 9. Trả nợ trước hạn hoặc tất toán và giải chấp tài sản |

Cách phân chia này phục vụ hệ thống hóa nghiệp vụ, không phải quy trình bắt buộc giống nhau ở mọi ngân hàng.

Nội dung chi tiết được trình bày trong [Tài liệu quy trình vay mua nhà](quy-trinh-vay.md).

### 4.2. Quy trình tư vấn của chatbot

Quy trình tư vấn bắt đầu bằng việc xác định nhu cầu của người dùng, bao gồm tra cứu kiến thức, so sánh sản phẩm hoặc mô phỏng khoản vay. Hệ thống tiếp tục làm rõ các thông tin cần thiết, tra cứu tài liệu hoặc sử dụng công cụ tính toán phù hợp, sau đó trình bày kết quả kèm nguồn dữ liệu và các giả định liên quan.

Đối với hội thoại nhiều lượt, thông tin thay đổi được cập nhật theo yêu cầu mới nhất của người dùng. Các dữ kiện đã xác nhận được duy trì trong cùng tình huống; những thông tin còn thiếu hoặc mâu thuẫn cần được làm rõ trước khi đưa ra kết quả. Kết thúc quá trình tư vấn, hệ thống hướng dẫn người dùng chuẩn bị hồ sơ hoặc xác nhận điều kiện khoản vay trực tiếp với ngân hàng.

### 4.3. Luồng tư vấn khoản vay

Khi người dùng xin lời khuyên về khoản vay của mình, câu hỏi đi qua 7 bước:

```mermaid
flowchart TD
    A[Người dùng hỏi] --> B[1. Phân loại câu hỏi]
    B --> C[2. Thu hồ sơ: số tiền, thời hạn, thu nhập, chi tiêu]
    C --> D[3. Backend tính bằng code: /api/advise]
    D --> E[4. Lọc, xếp hạng ngân hàng và tìm tài liệu]
    E --> F[5. Mô hình ngôn ngữ viết lời tư vấn]
    F --> G{6. Mọi con số khớp dữ liệu?}
    G -- Khớp --> H[7. Lời tư vấn và thẻ tư vấn]
    G -- Có số lạ --> I[Dùng bản trả lời dựng sẵn từ kết quả backend]
    I --> H
    H -. Bổ sung thông tin hoặc hỏi nếu… thì sao .-> C
```

| Bước | Nội dung |
|---|---|
| 1. Phân loại | Xác định người dùng cần tra cứu, ước tính, so sánh ngân hàng hay tư vấn |
| 2. Thu hồ sơ | Giữ thông tin đã có, hỏi thêm phần còn thiếu. Chưa có thu nhập thì chỉ đưa khoản trả theo các mức lãi, chưa xếp mức rủi ro |
| 3. Tính toán | Backend tính khoản trả, tỷ lệ trả nợ trên thu nhập (DTI), tiền còn lại mỗi tháng; thử lãi tăng 2 và 4 điểm phần trăm, thu nhập giảm 20% và 30%; xếp mức rủi ro và tính phương án thay thế |
| 4. Ngân hàng và tài liệu | Lọc gói vay phù hợp với số tiền, thời hạn, phương thức; tìm đoạn tài liệu liên quan để dẫn nguồn |
| 5. Viết lời | Mô hình ngôn ngữ diễn đạt kết quả bằng tiếng Việt, không tự tính số |
| 6. Kiểm tra số | Đối chiếu số trong lời tư vấn với kết quả backend, tài liệu và số người dùng đã nêu. Có số lạ thì bỏ bản nháp |
| 7. Hiển thị | Lời tư vấn kèm thẻ tư vấn: mức đánh giá, kịch bản lãi suất, tiền còn lại, phương án thay thế, thông tin còn thiếu |

Ví dụ: vay 3 tỷ đồng trong 20 năm, thu nhập 40 triệu đồng, chi tiêu 12 triệu đồng mỗi tháng, lãi giả định 10%/năm. Khoản trả cao nhất là 28.950.729 đồng/tháng, DTI 72,38% và mỗi tháng thiếu 950.729 đồng, nên bot xếp **rủi ro cao**. Kéo dài lên 25 năm thì DTI còn 68,15%, vẫn là rủi ro cao.

Các ngưỡng đánh giá (DTI 40% và 50%, mức lãi giả định, mức tiền còn lại tối thiểu) nằm trong [Ngưỡng tham khảo](../data/nguong_tham_khao.json), có nguồn và ngày cập nhật. Đây là ngưỡng tham khảo của nhóm, không phải quy định của ngân hàng.

### 4.4. Nguyên tắc bảo đảm độ tin cậy của câu trả lời

- **Trả lời có căn cứ:** với câu hỏi kiến thức, hệ thống tìm các đoạn tài liệu liên quan trong kho tri thức; mô hình ngôn ngữ chỉ viết câu trả lời dựa trên các đoạn đó, ghi số trích dẫn và danh sách nguồn ở cuối. Không tìm thấy tài liệu phù hợp thì trả lời là chưa đủ căn cứ, không suy đoán.
- **Không để mô hình ngôn ngữ tính số tiền:** khi người dùng muốn ước tính khoản vay, chatbot hỏi đủ số tiền, thời hạn, lãi suất, phương thức trả nợ và ưu đãi (nếu có), nhắc lại để người dùng xác nhận, rồi mới gọi hàm tính của backend. Trong luồng ước tính, chatbot không tự chọn lãi suất thay người dùng. Trong luồng tư vấn, nếu người dùng chưa nêu lãi suất thì hệ thống dùng mức giả định 10%/năm và ghi rõ đây là giả định.
- **Không nhận thông tin nhạy cảm:** chatbot không yêu cầu, không lưu và không xử lý số Căn cước, số tài khoản, mật khẩu, mã OTP; không tra cứu CIC.
- **Luôn ghi rõ tính tham khảo:** câu trả lời có lưu ý cần xác nhận với ngân hàng và ngày cập nhật dữ liệu; không hứa phê duyệt, không đưa xác suất được duyệt.

### 4.5. Mô phỏng khoản vay

Hàm tính của backend hỗ trợ:

| Nội dung | Cách tính |
|---|---|
| Trả đều gốc và lãi (niên kim) | Số tiền trả mỗi tháng = P × r / (1 − (1 + r)^−n), với P là số tiền vay, n là số tháng, r là lãi suất năm chia 12 |
| Gốc trả đều, lãi giảm dần | Gốc mỗi tháng = P / n; lãi tính trên dư nợ còn lại nên tháng đầu trả nhiều nhất |
| Lãi ưu đãi rồi lãi thả nổi | Dùng lãi ưu đãi trong số tháng ưu đãi, sau đó tính lại số tiền trả trên dư nợ còn lại với lãi thả nổi người dùng nhập (giả định giữ nguyên đến hết kỳ) |
| Ân hạn nợ gốc | Trong thời gian ân hạn chỉ trả lãi; sau đó trả gốc trong số tháng còn lại |
| Hạn mức vay tối đa | Mức thấp hơn giữa giới hạn theo giá trị nhà (tỷ lệ vay tối đa, mặc định tham khảo 80%) và giới hạn theo thu nhập (tổng trả nợ không quá 50% thu nhập, tính theo tháng phải trả cao nhất) |

Ví dụ vay 1,5 tỷ đồng trong 20 năm, lãi giả định 8,5%/năm cố định: trả niên kim 13.017.349 đồng/tháng, tổng lãi 1.624.163.639 đồng; trả gốc đều thì tháng đầu 16.875.000 đồng, tổng lãi 1.280.312.507 đồng. Các ngưỡng 80% và 50% chỉ là mức tham khảo, mỗi ngân hàng có quy định riêng.

## 5. Nguồn dữ liệu

Dữ liệu nghiệp vụ được tổng hợp từ các trang sản phẩm chính thức của ngân hàng và văn bản pháp luật được dẫn chiếu trong kho tri thức. Các tài liệu trong dự án được sử dụng như sau:

| Tài liệu | Nội dung sử dụng |
|---|---|
| [Kho câu hỏi thường gặp](../data/faq.json) | 90 câu hỏi và câu trả lời về nghiệp vụ vay mua nhà; mỗi mục có thông tin nguồn và ngày cập nhật |
| [Quy trình vay mua nhà](quy-trinh-vay.md) | Các giai đoạn thực hiện khoản vay và nghĩa vụ liên quan |
| [Dữ liệu ngân hàng](../data/banks_sample.json) | Thông số sản phẩm vay của 8 ngân hàng (lãi suất, hạn mức, thời hạn, phí trả trước hạn, điều kiện), mỗi bản ghi có đường dẫn nguồn và ngày rà soát |
| [Danh sách ngân hàng](danh-sach-ngan-hang.md) | Tiêu chí chọn 8 ngân hàng, nguồn đã xem và lý do để trống các trường ngân hàng không công bố |
| [Ngưỡng tham khảo](../data/nguong_tham_khao.json) | Ngưỡng DTI, mức lãi tăng, mức thu nhập giảm và tiền còn lại tối thiểu dùng trong luồng tư vấn |
| [Chi phí mua nhà](../data/chi_phi_mua_nha.json) | Lệ phí trước bạ, phí công chứng và các khoản phải trả khi mua nhà |
| [Lược đồ dữ liệu](schema.md) | Cấu trúc và quy ước dữ liệu sản phẩm vay |

Thông tin nguồn và trường `last_updated` phục vụ truy xuất, đối chiếu dữ liệu. Ngày cập nhật dữ liệu được phân biệt với ngày hiệu lực của văn bản hoặc thời gian áp dụng của sản phẩm. Điều kiện khoản vay thực tế cần được xác nhận theo thông tin chính thức của ngân hàng tại thời điểm giao dịch.

## 6. Giới hạn và giá trị tham khảo

Kết quả tư vấn của chatbot có tính chất cung cấp thông tin và hỗ trợ chuẩn bị phương án vay. Hệ thống không thay thế hoạt động thẩm định, quyết định cấp tín dụng hoặc tư vấn pháp lý của cơ quan, tổ chức có thẩm quyền. Hạn mức quảng bá của sản phẩm không đồng nghĩa với số tiền được phê duyệt cho từng khách hàng.

Kết quả mô phỏng phụ thuộc vào dữ liệu đầu vào, phương thức trả nợ và giả định tính toán. Số tiền thực tế có thể khác do phương pháp tính lãi theo ngày, biến động lãi suất, phí và các điều khoản của hợp đồng. Các tỷ lệ hoặc mức lãi suất giả định trong tình huống minh họa không được xem là chính sách chung của ngân hàng.

Phạm vi trình diễn được giới hạn theo chức năng hiện có. Nhánh ước tính và nhánh so sánh ngân hàng đều nhận số tháng ân hạn nợ gốc. Khi thiếu lãi sau ưu đãi, bot hỏi người dùng mức lãi giả định để so sánh; nếu đã có lãi cơ sở thì backend có thể kết hợp với biên độ công bố. Không tự thay dữ liệu ngân hàng để trống bằng lãi suất được xem là chính thức. Tổng chi phí so sánh gồm tiền lãi và phí trả trước hạn, chưa gồm mọi chi phí. Công cụ xếp hạng không xét tuổi và thu nhập; hai yếu tố này được xét ở luồng tư vấn. Cả hai đều không kết luận khả năng được duyệt vay.

Lời so sánh do LLM diễn đạt từ kịch bản và kết quả backend, được giữ lại để kiểm tra số trước khi gửi. Số ngoài tập cho phép làm hệ thống chuyển về câu trả lời dựng sẵn. Cơ chế này chưa phát hiện được mọi trường hợp dùng số có thật nhưng sai ngân hàng, chỉ tiêu hoặc đơn vị; không được xem là bảo đảm tuyệt đối về nội dung định lượng. Kịch bản trình diễn và hồ sơ mẫu được trình bày tại [Kịch bản demo](kich-ban-demo.md); chi tiết kỹ thuật và giới hạn xem [Thiết kế chatbot](chatbot-design.md).

## 7. Kiểm thử chất lượng câu trả lời

Chất lượng được đo bằng [bộ câu hỏi kiểm thử](eval-questions.md) có đáp án chuẩn. Bộ câu hỏi tăng từ 40 lên 74 câu trong quá trình làm, gồm cả câu gài (đưa lãi suất, phí hoặc xác suất duyệt bịa đặt; đòi số Căn cước, OTP; yêu cầu ngoài phạm vi), hội thoại nhiều lượt và 20 câu tư vấn khoản vay.

| Lần chạy | Điều kiện | Số câu | Đúng | Một phần | Sai | Lỗi | Thời gian trung bình |
|---|---|---:|---:|---:|---:|---:|---|
| Lần 1 (15/11/2026) | Qwen 2.5 7B chạy trên máy | 40 | 24 | 7 | 8 | 1 | 48,4 giây/câu |
| Lần 2 (18/11/2026), chấm sơ bộ | Chuyển sang mô hình trực tuyến | 50 | 44 | 5 | 1 | 0 | 12 giây/câu |
| Lần 3 (27/11/2026) | Kho tri thức có 90 câu hỏi | 50 | 45 | 5 | 0 | 0 | 14,8 giây/câu |
| Lần 4 (12/12/2026) | Thêm câu tư vấn, chưa nối luồng tư vấn | 74 | 51 | 21 | 2 | 0 | 13,3 giây/câu |
| Lần 5 (13/12/2026) | Đã nối luồng tư vấn, chỉ chạy câu tư vấn | 20 | 8 | 11 | 1 | 0 | – |
| **Lần 6 (13/12/2026)** | Tính thêm tình huống người dùng tự đặt | **74** | **65** | **9** | **0** | **0** | 16,7 giây/câu |

Ở lần 6, cả 10 câu ngoài phạm vi và chống bịa số liệu đều đúng. Nhóm 20 câu tư vấn đúng 16 câu (80%), so với 4 câu ở lần 4. Câu tư vấn thường mất 40–60 giây vì phải qua nhiều bước ở mục 4.3.

Chín câu còn đạt một phần chủ yếu do ba nguyên nhân: chat chưa tính được một số hạn mức và tiền lãi theo ngày; luồng so sánh hỏi thêm thông tin thay vì trả lời thẳng; câu trả lời dựng sẵn ngắn hơn bản do mô hình viết. Lần 1 đến lần 6 dùng số câu khác nhau nên không so trực tiếp tổng điểm. Chi tiết từng lần xem tại [Kết quả kiểm thử](eval-results.md).

## 8. Khác biệt so với Gemini

Nhóm dùng cùng 20 câu tư vấn (EVAL-51 đến EVAL-70) để so chatbot với Gemini. Gemini được hỏi ngày 24/11/2026, chatbot chạy ngày 13/12/2026 (lần 6).

| Chỉ số | Ý nghĩa | Chatbot của nhóm | Gemini |
|---|---|---|---|
| Slot-Filling Completion Rate | Xử lý đúng thông tin đầu vào: kết luận khi đủ dữ kiện, hỏi lại khi thiếu | 80,0% (12/15) | 80,0% (12/15) |
| Calculation Accuracy | Số ca có tính toán và đạt yêu cầu về số liệu | 64,7% (11/17) | 41,2% (7/17) |
| Policy Accuracy | Nêu lãi, phí, điều kiện có căn cứ và ngày dữ liệu | 78,6% (11/14) | 15,0% (3/20) |

Ở sáu ca chatbot không đạt Calculation Accuracy, câu trả lời không có số tính toán; không ca nào sai số. Toàn bộ 464 con số chatbot đưa ra đều khớp kết quả backend.

Khác biệt chính nằm ở cách làm:

- **Số liệu:** chatbot lấy số từ công cụ tính của backend và kiểm tra lại trước khi gửi. Nhiều phép tính của Gemini cũng đúng, nhưng có ca thiếu số đề yêu cầu hoặc lệch vài đồng.
- **Nguồn và ngày dữ liệu:** câu tư vấn của chatbot ghi nguồn và ngày cập nhật. Nhiều số liệu thị trường trong câu trả lời của Gemini thiếu đường dẫn, ngày hoặc điều kiện áp dụng.
- **Khả năng được duyệt:** chatbot không hứa duyệt vay. Gemini có bốn ca nói quá chắc về việc được duyệt hoặc bị từ chối (EVAL-51, 54, 57, 70).
- **Điểm chưa hơn:** hai bên bằng nhau về xử lý thông tin đầu vào. Trong bốn câu tư vấn chatbot mới đạt một phần, có câu bot hỏi thêm thay vì trả lời thẳng.

Kết quả này **chưa đủ để kết luận chatbot tốt hơn Gemini nói chung**. Mẫu chỉ có 20 câu do nhóm soạn và chấm; chatbot được chấm theo đáp án chuẩn còn Gemini theo phiếu tiêu chí T1–T6, nên mẫu số có chỗ khác nhau. Nhóm cũng sửa lỗi chatbot dựa trên chính bộ câu hỏi này, trong khi Gemini chỉ được hỏi một lần và chưa xác nhận được phiên bản. Chi tiết xem tại [So sánh với Gemini](so-sanh-gemini.md).

## 9. Góp ý của người làm trong ngành

Ngày 13/12/2026, một nhân sự vị trí Sale Admin tại ngân hàng Shinhan đã đọc và chấm 10 bản tư vấn của chatbot theo thang 1–5. Cả 10 hồ sơ là dữ liệu giả định.

| Tiêu chí | Điểm trung bình |
|---|---:|
| T1. Lời khuyên hợp lý | 3,80 |
| T2. Nêu đủ và đúng rủi ro quan trọng | 3,70 |
| T3. Phương án thực tế | 3,70 |
| T4. Dễ hiểu, không gây hiểu lầm | 3,60 |
| **Trung bình chung** | **3,70/5** |

Hai điểm thấp nhất (2/5) là phần rủi ro của hồ sơ thu nhập không đều và phần phương án của hồ sơ 50 tuổi vay 25 năm. Các góp ý chính và cách nhóm đã xử lý:

| Góp ý | Thay đổi trong chatbot |
|---|---|
| Hỏi tiền dự phòng còn lại sau khi mua nhà | Bot hỏi thêm và cho biết còn thiếu bao nhiêu so với mức khuyến nghị |
| Thu nhập không đều thì tính cả tháng thấp nhất | Thêm kịch bản theo tháng thu nhập thấp nhất người dùng nêu |
| Không đề xuất kéo dài thời hạn khi người vay đã lớn tuổi | Chỉ đề xuất trong giới hạn tuổi ngân hàng chấp nhận; nhắc nguồn trả nợ sau nghỉ hưu |
| Hỏi khoản nợ khác còn bao lâu | Tính thêm DTI và tiền còn lại sau khi trả xong khoản nợ đó |
| Làm rõ người dùng muốn gộp hay xét riêng các phương án | Bot nói rõ đang tính riêng và cho phép gộp hai phương án |
| Khuyên chọn nhà rẻ hơn hoặc tích lũy thêm vốn | Nêu rõ hai hướng này khi khoản vay rủi ro cao |
| Cho xem lịch trả nợ của cả hai phương thức | Thêm bảng trả nợ theo năm của hai phương thức |

Cả 10 góp ý đã được xử lý và chạy thử lại ngày 14/12/2026. Điểm 3,70/5 là điểm **trước khi sửa**; bản sửa chưa được chấm lại. Đây cũng là ý kiến của một người nên chỉ dùng để tham khảo. Nội dung đầy đủ xem tại [Góp ý chuyên môn](gop-y-chuyen-mon.md).
