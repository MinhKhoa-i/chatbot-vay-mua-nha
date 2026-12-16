# Tài liệu API

Hợp đồng chung giữa Frontend, Backend, AI service, Tài chính và Dữ liệu. Chốt ở tuần 1 (STT 2, STT 16 trong bảng phân công).

- Phiên bản: `0.1.0`, ngày chốt: 2026-11-08
- Ai đổi tên trường, endpoint hay giá trị cho phép thì sửa file này và `backend/tests/test_api.py` **trong cùng PR**, rồi báo cả nhóm.

## 1. Các phần và cổng chạy

```
Trình duyệt ──► frontend (Vite, :5173)
                  │  POST /api/chat, GET /api/banks, POST /api/banks/rank
                  ▼
              backend (FastAPI, :8000)  ◄──── POST /api/estimate, /api/banks/rank, /api/advise, /api/limit, /api/interest ──── ai_service (FastAPI, :8001)
                  │                                                                              │
                  └── backend/finance/calculator.py, ranking.py, advice.py, limits.py                       └── PostgreSQL + pgvector (:5432)
                  └── data/banks_sample.json
```

| Phần | Thư mục | Cổng | Ai phụ trách |
|---|---|---|---|
| Frontend | `frontend/` | 5173 | Sang |
| Backend | `backend/` | **8000** | Hiếu |
| Hàm tính khoản vay, đánh giá khoản vay | `backend/finance/calculator.py`, `advice.py` | (thư viện, không có cổng) | Định |
| AI service (RAG, chat) | `ai_service/` | **8001** | Hoàn |
| Dữ liệu ngân hàng | `data/banks_sample.json`, `docs/schema.md` | | Vương |

Quy tắc:
- **Frontend chỉ gọi backend** (`VITE_API_URL=http://localhost:8000`). Frontend không gọi thẳng `ai_service`.
- **Mọi phép tính tiền đều qua `calculator.py`.** Backend gọi hàm này; `ai_service` gọi `POST /api/estimate` của backend. LLM không được tự tính số.
- CORS của backend cho phép `localhost` và `127.0.0.1` ở cổng 5173, 5174. Đổi cổng dev thì sửa danh sách trong `backend/app/main.py`.

## 2. Quy ước chung

| Nội dung | Quy ước | Ví dụ |
|---|---|---|
| Định dạng | JSON, UTF-8 | |
| Tiền | VND, **số nguyên** | `1500000000` |
| Lãi suất | **%/năm**, số thực (không dùng dạng thập phân 0,085) | `8.5` |
| Thời hạn vay | `years` (số nguyên năm, 1–35) ở API; `calculator.py` dùng số tháng = `years * 12` | `20` |
| Thời gian ưu đãi | `promo_duration_months` (số nguyên tháng) | `12` |
| Phương thức trả nợ | `"annuity"` (niên kim, trả đều gốc + lãi) hoặc `"reducing_balance"` (gốc đều, lãi giảm dần) | |
| Ngày | `YYYY-MM-DD` | `"2026-10-31"` |
| Ngày cập nhật dữ liệu | Mọi response có `updated_at`; giao diện phải hiển thị ngày này | |
| Mã phiên chat | UUID v4 do frontend tạo (`crypto.randomUUID()`) | `"2dd4d22a-993d-4a2e-b544-91409ebfb17b"` |

**Lỗi.** Backend dùng mã HTTP chuẩn của FastAPI:
- `422`: dữ liệu gửi lên sai. Nếu sai kiểu hoặc thiếu trường, `detail` là **danh sách** lỗi của FastAPI. Nếu `calculator.py` từ chối (ví dụ ưu đãi dài hơn kỳ hạn), `detail` là **một câu tiếng Việt**: `{"detail": "Số tháng ưu đãi không được lớn hơn số tháng vay"}`.
- `500`: lỗi máy chủ. Frontend hiển thị câu báo lỗi chung, không hiện chi tiết kỹ thuật.

## 3. Backend (`http://localhost:8000`)

Swagger: http://localhost:8000/docs

### 3.1. `GET /api/health`

Trả về `{"status": "ok"}`.

### 3.2. `POST /api/chat`

Gửi lên:

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `message` | string | Có | 1–1000 ký tự |
| `session_id` | string | Không | UUID v4 của cuộc trò chuyện |
| `client_request_id` | string | Không | UUID v4 của tin nhắn. Gửi lại **cùng mã** khi bấm "Thử lại" sau lỗi mạng hoặc hết giờ thì `ai_service` trả câu trả lời đã lưu nếu lượt trước thật ra đã xong, không ghi trùng tin nhắn |

Trước khi gửi `message` cho `ai_service`, backend thay dãy 12 chữ số bắt đầu bằng 0 (số căn cước, kể cả khi viết cách bằng dấu cách, dấu chấm, gạch ngang) bằng `[đã ẩn số căn cước]`.

Trả về:

```json
{
  "reply": "Quy trình vay mua nhà gồm 5 giai đoạn: ...",
  "updated_at": "2026-10-31",
  "estimate": null,
  "advice": null
}
```

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `reply` | string | Văn bản trả lời, có thể có xuống dòng |
| `updated_at` | string | Ngày cập nhật dữ liệu dùng để trả lời |
| `estimate` | object hoặc `null` | Có khi câu trả lời kèm ước tính khoản vay; frontend hiển thị thẻ ước tính |
| `advice` | object hoặc `null` | Có khi câu trả lời là bản tư vấn (luồng ADVICE, #112); frontend hiển thị thẻ tư vấn (#115). Không có trường này cũng coi như `null` |

`estimate` gồm đúng các trường `amount`, `years`, `rate`, `method`, `promo_rate`, `promo_duration_months`, `monthly_payment`, `total_interest`, `updated_at` (cùng ý nghĩa với response của `/api/estimate`, mục 3.3). Khi có ân hạn nợ gốc (`grace_period_months` > 0) thì có thêm `grace_period_months`, `grace_monthly_payment`, `after_grace_monthly_payment` (Issue #87); không có ân hạn thì không có ba trường này. Backend lấy từ event `done` của `ai_service` và kiểm tra trước khi trả (mục 5), nên khi `estimate` khác `null` thì luôn có đủ `monthly_payment` và `total_interest` là số nguyên ≥ 0. Frontend không tự tính khi chạy với backend thật.

`advice` = nguyên response của `POST /api/advise` (mục 3.6) mà `ai_service` đã dùng để viết câu trả lời, thêm 2 trường:
- `profile`: các trường khách **đã nói** trong cuộc trò chuyện (cùng tên với request của mục 3.6), để giao diện hiện "Thông tin bạn đã cung cấp" và nút sửa;
- `ranked_banks`: tối đa 3 phần tử đầu của `ranked` từ `POST /api/banks/rank` (mục 3.5, giữ nguyên các trường), `[]` nếu không xếp hạng được.

Khi khách hỏi "nếu… thì sao" sau khi đã được tư vấn (#114), `advice` là kết quả của **phương án mới** (bản sao hồ sơ đã áp thay đổi; `profile` là hồ sơ của phương án đó) và có thêm `what_if`:
- `what_if.changes`: thay đổi khách nêu, cùng tên trường với request mục 3.6, hoặc khóa `*_delta` cho số cộng thêm (`amount_delta`, `years_delta`, `monthly_income_delta`, `monthly_expenses_delta`, `existing_monthly_debt_delta`, `own_capital_delta`; số âm là giảm);
- `what_if.before_profile`: hồ sơ hiện tại (chưa đổi). Hồ sơ lưu trong cuộc trò chuyện chỉ đổi khi khách nói "lấy phương án này"; lượt đó trả `advice` bình thường, không có `what_if`.

`reply` của lượt "nếu… thì sao" là bảng trước / sau do code điền từ hai kết quả `/api/advise`. Các lượt khác không có trường `what_if`.

Backend kiểm tra `advice` trước khi trả (mục 5): thiếu `input`, `rating` hoặc `rate_scenarios`, hay `rating` không thuộc 4 giá trị cho phép thì trả `advice: null`, vẫn trả `reply`. Backend **không** tính lại `advice`. Frontend hiện số đúng như nhận được, không tự tính.

**Hiện trạng:** đã đặt biến môi trường `AI_SERVICE_URL` thì backend hỏi `ai_service` theo mục 5 và trả `estimate` lấy từ event `done`; chưa đặt thì trả một câu cố định (dữ liệu mẫu), `estimate: null`, `advice: null`.

Lỗi riêng của endpoint này: `ai_service` lỗi, không kết nối được hoặc thử lại hết số lần thì trả **`502`** với `detail` là một câu tiếng Việt. Frontend hiện câu báo lỗi chung.

### 3.2.1. `DELETE /api/chat/{session_id}`

Xóa cuộc trò chuyện trên máy chủ, dùng cho nút "Xóa dữ liệu của tôi". Frontend gọi một lần cho mỗi `session_id` đang có. Không cần đăng nhập: ai giữ mã cuộc trò chuyện thì xóa được cuộc đó, giống cách đọc.

Backend đổi `session_id` sang `conversation_id` bằng cùng cách với `POST /api/chat` (mục 5, bước 2), rồi gọi `DELETE {AI_SERVICE_URL}/api/v1/conversations/{conversation_id}` của `ai_service`. Lệnh này xóa tin nhắn, hồ sơ, sổ ghi yêu cầu và đánh dấu cuộc trò chuyện `deleted`.

| `ai_service` trả | Backend trả | Ghi chú |
|---|---|---|
| `204` | `204` (không có nội dung) | Đã xóa |
| `404` | `204` | Không có hoặc đã xóa rồi vẫn coi là xóa xong (bấm xóa 2 lần không báo lỗi) |
| `503`, lỗi mạng, quá thời gian | `502` + `detail`: "Chưa xóa được dữ liệu trên máy chủ, bạn vui lòng thử lại sau." | Thử lại tối đa 3 lần như `POST /api/chat` |
| Chưa đặt `AI_SERVICE_URL` | `204` | Chế độ câu trả lời mẫu không lưu gì |

Backend không ghi nội dung hội thoại vào log, chỉ ghi mã lỗi.

### 3.3. `POST /api/estimate`

Tính khoản trả hàng tháng bằng `backend/finance/calculator.py`.

Gửi lên:

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `amount` | integer | Có | | > 0, VND |
| `years` | integer | Có | | 1–35 |
| `rate` | number | Không | `8.5` | ≥ 0. Nếu có ưu đãi thì đây là lãi **sau** ưu đãi (thả nổi) |
| `method` | string | Không | `"annuity"` | `"annuity"` hoặc `"reducing_balance"` |
| `promo_rate` | number | Không | `null` | ≥ 0, lãi ưu đãi %/năm |
| `promo_duration_months` | integer | Không | `0` | ≥ 0, không vượt quá `years * 12` |
| `grace_period_months` | integer | Không | `0` | Từ 0 đến `years * 12 - 1`. Số tháng đầu chỉ trả lãi (ân hạn nợ gốc), nằm **trong** kỳ hạn |

`promo_rate` và `promo_duration_months` phải đi cùng nhau: có cái này thì phải có cái kia, nếu không sẽ bị lỗi 422.

LTV và hạn mức vay tối đa (không bắt buộc). Gửi `property_value` thì backend trả thêm `ltv_percent`. Gửi **cả** `property_value` và `monthly_income` thì tính thêm `max_loan` bằng `max_loan()` của `calculator.py`, dùng cùng `years`, `rate`, `method`, `promo_rate`, `promo_duration_months`, `grace_period_months` ở trên. Gửi `monthly_income` mà thiếu `property_value` thì lỗi 422.

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `property_value` | integer | Không | `null` | > 0, giá trị nhà / tài sản bảo đảm (VND) |
| `monthly_income` | integer | Không | `null` | > 0, thu nhập ròng hằng tháng (VND) |
| `existing_monthly_debt` | integer | Không | `0` | ≥ 0, nợ khác đang trả hằng tháng (VND) |
| `max_ltv_percent` | number | Không | `80` | [1, 100], theo % (70 = 70%). Form gửi `loan_limit.max_ltv_percent` của ngân hàng đã chọn |
| `max_dti_percent` | number | Không | `50` | (0, 100] |

Phí trả nợ trước hạn (không bắt buộc). Gửi **cả** hai trường thì backend tính thêm `prepay` bằng `prepay_fee()` của `calculator.py`. Chỉ gửi một trong hai thì lỗi 422 với `detail` = "Cần nhập cả số tiền trả trước và tỷ lệ phí trả trước hạn".

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `prepay_amount` | integer | Không | `null` | > 0, ≤ `amount`, số gốc định trả trước (VND) |
| `prepay_fee_percent` | number | Không | `null` | [0, 100], tỷ lệ phí theo hợp đồng (%) |

Trường số nguyên không nhận `true`/`false`; trường số thực không nhận `NaN`/`Infinity`. Gửi sai thì lỗi 422.

Ví dụ:

```json
{ "amount": 1500000000, "years": 20 }
```

Trả về:

```json
{
  "amount": 1500000000,
  "years": 20,
  "rate": 8.5,
  "method": "annuity",
  "promo_rate": null,
  "promo_duration_months": 0,
  "grace_period_months": 0,
  "monthly_payment": 13017349,
  "max_monthly_payment": 13017349,
  "max_payment_month": 1,
  "grace_monthly_payment": null,
  "after_grace_monthly_payment": null,
  "total_interest": 1624163639,
  "max_loan": null,
  "ltv_percent": null,
  "prepay": null,
  "updated_at": "2026-10-31"
}
```

Khi gửi thêm `"property_value": 3000000000, "monthly_income": 40000000, "max_ltv_percent": 70`, trường `max_loan` có dạng:

```json
"max_loan": {
  "max_loan": 2100000000,
  "by_ltv": 2100000000,
  "by_dti": 2304616796,
  "limited_by": "ltv",
  "max_ltv_percent": 70.0,
  "max_dti_percent": 50.0
}
```

và `"ltv_percent": 50.0` (1,5 tỷ / 3 tỷ). Khi gửi thêm `"prepay_amount": 200000000, "prepay_fee_percent": 1`:

```json
"prepay": { "amount": 200000000, "fee_percent": 1.0, "fee": 2000000 }
```

| Trường | Ghi chú |
|---|---|
| `amount`, `years`, `rate`, `method`, `promo_rate`, `promo_duration_months`, `grace_period_months` | Trả lại đúng giá trị đã gửi. `ai_service` dùng các trường này để kiểm tra response có đúng là của request mình gửi không |
| `monthly_payment` | Tiền trả **tháng đầu tiên**, VND, số nguyên. Niên kim: số tiền đều hằng tháng (trong thời gian ưu đãi). Gốc đều không ưu đãi: tháng cao nhất. Tháng cao nhất xem `max_monthly_payment` |
| `max_monthly_payment` | Tiền trả của tháng **cao nhất** trong cả kỳ hạn, VND, số nguyên (= `max(payment)` của `schedule()`). Có ưu đãi thì tháng đầu chưa chắc cao nhất: gốc đều vay 2 tỷ, 20 năm, ưu đãi 9% 12 tháng rồi 10% thì tháng 1 là 23.333.333 đ, tháng 13 là 24.166.667 đ. Form dùng số này cho tỷ lệ trả nợ / thu nhập và cảnh báo 50% (bug #81, FORM-15), khớp với `by_dti` của `max_loan` |
| `max_payment_month` | Tháng có `max_monthly_payment` (bắt đầu từ 1). Nhiều tháng bằng nhau thì lấy tháng sớm nhất |
| `grace_monthly_payment` | `null` nếu `grace_period_months` = 0. Nếu có: tiền trả mỗi tháng ân hạn (chỉ có lãi, tháng 1), VND |
| `after_grace_monthly_payment` | `null` nếu `grace_period_months` = 0. Nếu có: tiền trả tháng đầu sau ân hạn (tháng `grace_period_months + 1`), VND. Ví dụ EVAL-47 (1,2 tỷ, 20 năm, 9%, gốc đều, ân hạn 12 tháng): ân hạn 9.000.000 đ, tháng 13 là 14.263.158 đ (1,2 tỷ / 228 tháng + lãi 9 triệu). Issue #87 |
| `total_interest` | Tổng lãi cả kỳ hạn, VND, số nguyên |
| `max_loan` | `null` nếu không gửi `property_value` và `monthly_income`. Nếu có: `max_loan` = hạn mức tối đa (VND) = min(`by_ltv`, `by_dti`); `by_ltv` = theo giá trị nhà; `by_dti` = theo thu nhập (tính với tháng phải trả **cao nhất**); `limited_by` = `"ltv"` hoặc `"dti"` cho biết bị giới hạn bởi cái nào; kèm hai tỷ lệ đã dùng |
| `ltv_percent` | `null` nếu không gửi `property_value`. Nếu có: `ltv(amount, property_value) * 100` (hàm `ltv()` trả tỷ lệ 0,5 = 50%), làm tròn 2 chữ số thập phân. Dùng cho EVAL-06 |
| `prepay` | `null` nếu không gửi `prepay_amount` và `prepay_fee_percent`. Nếu có: `amount` = số gốc trả trước, `fee_percent` = tỷ lệ phí, `fee` = phí (VND, số nguyên) từ `prepay_fee()`. Dùng cho EVAL-22 |
| `updated_at` | Ngày cập nhật dữ liệu |

Làm tròn đến đồng; phần chênh do làm tròn dồn vào tháng cuối nên tổng tiền gốc luôn bằng `amount`.

Form nhập thông tin khách ở frontend (STT 18) gọi endpoint này và `GET /api/banks`. Khi khách chọn ngân hàng, form gửi `rate` = `floating_rate_estimated`, `promo_rate` và `promo_duration_months` lấy từ `interest_rate` của gói vay. Tỷ lệ vay/giá trị nhà và trả nợ/thu nhập chỉ là phép chia trên giao diện, dùng `monthly_payment` do backend trả về.

### 3.4. `GET /api/banks`

Trả về dữ liệu mẫu đọc từ `data/banks_sample.json`. Mỗi phần tử của `banks` là một gói vay theo đúng `docs/schema.md`, backend không đổi tên trường.

```json
{
  "banks": [
    {
      "id": "vietcombank",
      "short_name": "Vietcombank",
      "interest_rate": { "promo_rate": 5.2, "promo_duration_months": 12, "floating_margin": 3.5, "...": "..." },
      "loan_limit": { "max_ltv_percent": 70.0, "max_loan_term_years": 30, "...": "..." },
      "repayment_methods": ["reducing_balance", "annuity"],
      "last_updated": "2026-10-31",
      "disclaimer": "Thông tin chỉ mang tính tham khảo...",
      "...": "..."
    }
  ],
  "updated_at": "2026-10-31",
  "is_sample": true
}
```

`is_sample: true` nghĩa là dữ liệu nhập tay, chưa phải dữ liệu crawl. Giao diện phải hiện `last_updated` của từng ngân hàng và câu `disclaimer`.

### 3.5. `POST /api/banks/rank`

Xếp hạng các gói vay trong `data/banks_sample.json` từ rẻ đến đắt theo **tổng chi phí = tiền lãi + phí trả nợ trước hạn**, bằng `rank_banks()` của `backend/finance/ranking.py`. Thứ tự chỉ để so sánh, không phải khuyến nghị.

Gửi lên:

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `amount` | integer | Có | | > 0, VND |
| `years` | integer | Có | | 1–35 |
| `method` | string | Không | `"annuity"` | `"annuity"` hoặc `"reducing_balance"` |
| `grace_period_months` | integer | Không | `0` | ≥ 0 và nhỏ hơn `years * 12`. Số tháng đầu chỉ trả lãi |
| `prepay_month` | integer | Không | `null` | 1 đến `years * 12 - 1`. Trả hết nợ sau bấy nhiêu tháng; `null` = giữ đến hết kỳ hạn |
| `property_value` | integer | Không | `null` | > 0. Có thì loại ngân hàng có LTV tối đa thấp hơn mức cần vay |
| `base_rate` | number | Không | `null` | ≥ 0, lãi cơ sở %/năm, cộng với `floating_margin` của ngân hàng |
| `assumed_floating_rate` | number | Không | `null` | ≥ 0, lãi thả nổi **giả định** %/năm cho ngân hàng không công bố lãi thả nổi |

Dữ liệu mẫu hiện chưa có lãi thả nổi (`floating_rate_estimated`, `floating_margin` đều `null`). Không gửi `base_rate` hoặc `assumed_floating_rate` thì các ngân hàng cần lãi thả nổi bị đưa vào `excluded`. Frontend nên gửi `assumed_floating_rate` và hiện rõ đó là giả định.

Ví dụ: `{ "amount": 1500000000, "years": 20, "prepay_month": 36, "assumed_floating_rate": 10 }`

Trả về:

```json
{
  "ranked": [
    {
      "id": "agribank",
      "short_name": "Agribank",
      "package_name": "Vay mua nhà ở thương mại",
      "total_cost": 466928374,
      "total_interest": 438579027,
      "prepay_fee": 28349347,
      "prepay_fee_known": true,
      "prepay_fee_is_upper_bound": false,
      "first_payment": 14475325,
      "floating_rate": 10.0,
      "floating_rate_assumed": true
    }
  ],
  "excluded": [],
  "assumptions": { "floating_rate": 10.0 },
  "updated_at": "2026-11-16",
  "is_sample": true
}
```

| Trường | Ghi chú |
|---|---|
| `ranked` | Ngân hàng phù hợp, từ rẻ đến đắt. Điều kiện `null` trong dữ liệu (chưa công bố) được bỏ qua khi lọc, riêng ân hạn gốc `null` thì bị loại nếu `grace_period_months` > 0. Ngân hàng chưa rõ phí trả trước (`total_cost: null`) xếp sau, theo `total_interest` |
| `total_cost` | Tiền lãi + phí trả trước (VND). `null` nếu phí trả trước chưa rõ |
| `total_interest` | Tiền lãi đến tháng trả hết nợ (hoặc cả kỳ hạn) |
| `prepay_fee` | Phí trả trước (VND); `0` khi không trả trước; `null` nếu chưa rõ. `prepay_fee_is_upper_bound: true` = đây là mức tối đa |
| `first_payment` | Tiền trả tháng đầu (VND) |
| `floating_rate`, `floating_rate_assumed` | Lãi thả nổi đã dùng; `true` = lấy từ `assumed_floating_rate`, giao diện phải ghi là giả định |
| `excluded` | Ngân hàng không phù hợp (thời hạn, số tiền, phương thức, ân hạn, LTV, thiếu lãi thả nổi) kèm `reason` tiếng Việt |
| `assumptions` | `{"floating_rate": ...}` nếu có ngân hàng dùng lãi giả định, ngược lại `{}` |

Lỗi: sai kiểu hoặc ngoài khoảng → `422` danh sách lỗi; `ranking.py` từ chối (ví dụ `prepay_month` ≥ số tháng vay, ân hạn ≥ số tháng vay) → `422` với `detail` là một câu tiếng Việt.

### 3.6. `POST /api/advise`

Đánh giá khoản vay theo hồ sơ của khách bằng `assess()` của `backend/finance/advice.py` (issue #106): kịch bản lãi tăng, thu nhập giảm, tiền còn lại, điều kiện cần có, chi phí ban đầu, phương án thay thế và mức đánh giá. Dùng cho luồng tư vấn trong chat (#112) và thẻ tư vấn (#115). Issue #104.

Nguyên tắc:
- Mọi số do `calculator.py` tính (`schedule()`, `max_loan()`), mọi ngưỡng đọc từ `data/nguong_tham_khao.json`, không viết cứng trong code.
- Backend **chỉ trả số và mã**, không trả câu văn. Câu chữ là việc của LLM (#112) và giao diện (#115).
- Thiếu thông tin thì vẫn trả phần tính được, phần không tính được là `null`, và liệt kê trong `missing_fields`.

Gửi lên:

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `amount` | integer | Có | | > 0, VND |
| `years` | integer | Có | | 1–35 |
| `method` | string | Không | `"annuity"` | `"annuity"` hoặc `"reducing_balance"` |
| `rate` | number | Không | `null` | ≥ 0, lãi **sau** ưu đãi %/năm. `null` thì dùng `assumed_rate_after_promo` trong `nguong_tham_khao.json` (#105) và ghi vào `assumptions` |
| `promo_rate`, `promo_duration_months` | | Không | `null`, `0` | Như `/api/estimate` (mục 3.3), phải đi cùng nhau |
| `monthly_income` | integer | Không | `null` | > 0, thu nhập ròng hằng tháng của hộ (VND) |
| `existing_monthly_debt` | integer | Không | `0` | ≥ 0, nợ khác đang trả hằng tháng |
| `monthly_expenses` | integer | Không | `null` | ≥ 0, chi tiêu sinh hoạt hằng tháng (không tính tiền trả nợ) |
| `dependents` | integer | Không | `null` | 0–20, số người phụ thuộc |
| `property_value` | integer | Không | `null` | > 0, giá nhà |
| `own_capital` | integer | Không | `null` | ≥ 0, vốn tự có |
| `age` | integer | Không | `null` | 18–80, tuổi người vay chính |
| `income_type` | string | Không | `null` | `"luong_on_dinh"`, `"kinh_doanh"` hoặc `"khong_deu"` |
| `preferred_bank` | string | Không | `null` | `id` trong `data/banks_sample.json`, ví dụ `"bidv"`. Sai `id` thì lỗi 422 |
| `emergency_savings` | integer | Không | `null` | ≥ 0, tiền dự phòng còn lại sau khi mua nhà (VND), #143 |
| `existing_debt_months` | integer | Không | `null` | 1–420, số tháng còn lại của khoản nợ đang trả (`existing_monthly_debt`), #143 |

Quy tắc kiểu giống `/api/estimate`: số nguyên không nhận `true`/`false`, số thực không nhận `NaN`/`Infinity`.

Trả về: ví dụ vay 3 tỷ, 20 năm, trả đều, chưa nói lãi (dùng lãi giả định 10%), thu nhập 40 triệu, chi tiêu 12 triệu, 1 người phụ thuộc, nhà 4,5 tỷ, vốn tự có 1,5 tỷ, 35 tuổi, lương ổn định. Các số tiền trả và tổng lãi tính bằng `calculator.py`; ngưỡng (40%, 50%, 6 tháng...) và `min_residual` lấy theo `nguong_tham_khao.json` hiện tại. Kết quả thật đầy đủ (kèm `profile`, `ranked_banks` như mục 3.2) ở `frontend/src/lib/mock/advice_sample.json`.

```json
{
  "input": { "amount": 3000000000, "years": 20, "method": "annuity", "rate": 10.0, "promo_rate": null, "promo_duration_months": 0,
             "monthly_income": 40000000, "existing_monthly_debt": 0, "monthly_expenses": 12000000, "dependents": 1,
             "property_value": 4500000000, "own_capital": 1500000000, "age": 35, "income_type": "luong_on_dinh", "preferred_bank": null,
             "emergency_savings": null, "existing_debt_months": null },
  "rating": "rui_ro_cao",
  "reasons": ["DTI_VUOT_NGUONG", "DTI_VUOT_NGUONG_KHI_LAI_TANG_2", "DTI_VUOT_NGUONG_KHI_LAI_TANG_4",
              "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_20", "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_30", "TIEN_CON_LAI_AM"],
  "rate_scenarios": [
    { "code": "co_so",       "rate": 10.0, "first_payment": 28950649, "max_payment": 28950729, "max_payment_month": 240, "total_interest": 3948155840, "dti_percent": 72.38 },
    { "code": "lai_tang_2",  "rate": 12.0, "first_payment": 33032584, "max_payment": 33032584, "max_payment_month": 1,   "total_interest": 4927820160, "dti_percent": 82.58 },
    { "code": "lai_tang_4",  "rate": 14.0, "first_payment": 37305624, "max_payment": 37305704, "max_payment_month": 240, "total_interest": 5953349840, "dti_percent": 93.26 }
  ],
  "income_scenarios": [
    { "code": "thu_nhap_giam_20", "monthly_income": 32000000, "dti_percent": 90.47, "residual": -8950729 },
    { "code": "thu_nhap_giam_30", "monthly_income": 28000000, "dti_percent": 103.4, "residual": -12950729 }
  ],
  "residual_monthly": -950729,
  "min_residual": 7310000,
  "ltv_percent": 66.67,
  "age_at_maturity": 55,
  "banks_age_exceeded": [],
  "emergency_fund": { "months": 6, "amount": 245704374, "current": null, "shortfall": null },
  "existing_debt_end": null,
  "required": { "min_monthly_income": 72376823, "min_property_value": 3750000000, "min_own_capital": 1350000000 },
  "upfront_costs": {
    "total_known": 25450000,
    "items": [
      { "code": "registration_fee",    "amount": 22500000 },
      { "code": "notary_fee_contract", "amount": 2950000 },
      { "code": "valuation_fee",       "amount": null }
    ]
  },
  "alternatives": [
    { "code": "keo_dai_thoi_han",   "amount": 3000000000, "years": 25, "method": "annuity",          "monthly_payment": 27261130, "total_interest": 5178306708, "dti_percent": 68.15 },
    { "code": "tra_goc_deu",        "amount": 3000000000, "years": 20, "method": "reducing_balance", "monthly_payment": 37500000, "total_interest": 3012500000, "dti_percent": 93.75 },
    { "code": "giam_khoan_vay",     "amount": 1657000000, "years": 20, "method": "annuity",          "monthly_payment": 15990409, "total_interest": 2180698076, "dti_percent": 39.98 },
    { "code": "them_nguoi_cung_tra", "extra_monthly_income": 32376823 }
  ],
  "repayment_schedules": {
    "annuity": [
      { "year": 1,  "first_payment": 28950649, "total_paid": 347407788, "total_interest": 297765636, "balance": 2950357848 },
      ...
      { "year": 20, "first_payment": 28950649, "total_paid": 347407868, "total_interest": 18108388,  "balance": 0 }
    ],
    "reducing_balance": [
      { "year": 1,  "first_payment": 37500000, "total_paid": 443125000, "total_interest": 293125000, "balance": 2850000000 },
      ...
      { "year": 20, "first_payment": 13750000, "total_paid": 158125000, "total_interest": 8125000,   "balance": 0 }
    ]
  },
  "missing_fields": [],
  "assumptions": [
    { "code": "lai_gia_dinh", "value": 10.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-12-08" },
    { "code": "nguong_dti_an_toan", "value": 40.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-11-26" },
    { "code": "nguong_dti_toi_da", "value": 50.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-11-26" },
    ...
  ],
  "updated_at": "2026-12-08"
}
```

| Trường | Ghi chú |
|---|---|
| `input` | Đầu vào sau khi điền mặc định (`rate` đã điền lãi giả định nếu khách không nói). `ai_service` dùng để kiểm tra response đúng là của request mình gửi |
| `rating` | `"an_toan"`, `"can_can_nhac"`, `"rui_ro_cao"` hoặc `"chua_du_thong_tin"`. Quy tắc ở bảng dưới |
| `reasons` | Danh sách mã lý do (bảng dưới), theo thứ tự quan trọng. Giao diện và LLM dùng chung mã này |
| `rate_scenarios` | Luôn có 3 phần tử: `co_so`, `lai_tang_2`, `lai_tang_4` (mức tăng lấy từ `stress_test`). Lãi tăng áp vào lãi **sau** ưu đãi; lãi ưu đãi giữ nguyên. `max_payment` = `max(payment)` của `schedule()` như `/api/estimate`. `dti_percent` = (`max_payment` + `existing_monthly_debt`) / `monthly_income` × 100, làm tròn 2 chữ số; `null` nếu thiếu thu nhập |
| `income_scenarios` | Thu nhập giảm theo `income_drop` (#105), tính với lãi cơ sở. `[]` nếu thiếu thu nhập. `residual` `null` nếu thiếu chi tiêu |
| `residual_monthly` | Thu nhập − `max_payment` (cơ sở) − nợ khác − chi tiêu. `null` nếu thiếu thu nhập hoặc chi tiêu |
| `min_residual` | Tiền còn lại tối thiểu theo số người trong hộ (1 + `dependents`), từ `min_residual_income` (#105). Chưa có `dependents` mà đã tính được `residual_monthly` thì dùng mức cho một người (mức thấp nhất). `null` nếu thiếu cả hai hoặc thiếu dữ liệu |
| `ltv_percent` | `amount` / `property_value` × 100, làm tròn 2 chữ số. `null` nếu thiếu giá nhà |
| `age_at_maturity` | `age` + `years`. `null` nếu thiếu tuổi |
| `banks_age_exceeded` | `id` các ngân hàng có `eligibility.max_age_at_loan_end` nhỏ hơn `age_at_maturity`. Có `preferred_bank` thì chỉ xét ngân hàng đó. Ngân hàng có trường này `null` (chưa công bố) không nằm trong danh sách, điều đó không có nghĩa là chấp nhận mọi độ tuổi |
| `emergency_fund` | `months` = `emergency_fund.recommended_months`; `amount` = `months` × (`max_payment` + nợ khác + chi tiêu). `amount` `null` nếu thiếu chi tiêu. `current` = `emergency_savings`; `shortfall` = max(`amount` − `current`, 0), `null` nếu thiếu một trong hai |
| `existing_debt_end` | Khi có `existing_debt_months` và `existing_monthly_debt` > 0: `months`, `dti_percent` (chỉ còn `max_payment` cơ sở) và `residual_monthly` (cộng lại khoản nợ đã trả xong) sau khi hết nợ hiện có. Ngược lại `null`. Không đổi `rating` |
| `required.min_monthly_income` | Thu nhập tối thiểu để DTI (cơ sở) không vượt ngưỡng an toàn `dti.safe_range.max_percent` |
| `required.min_property_value` | `amount` / (`ltv.standard_secured.max_percent` / 100) |
| `required.min_own_capital` | `property_value` × `equity_ratio.recommended_min_percent` / 100. `null` nếu thiếu giá nhà |
| `upfront_costs` | Chi phí **người mua** thường trả khi mua nhà, từ `data/chi_phi_mua_nha.json` (không tính khoản người bán trả như thuế TNCN). Khoản chưa có mức chung thì `amount: null`; `total_known` chỉ cộng khoản có số. `null` cả object nếu thiếu giá nhà. File hiện chỉ có mô tả bằng chữ, nên #105 cần thêm trường số: `rate_percent` (lệ phí trước bạ 0,5%) và bậc phí công chứng theo Thông tư 257/2016/TT-BTC |
| `alternatives` | Có thể có các mã: `keo_dai_thoi_han` (thêm 5 năm, tối đa 35; có `age` thì không quá tuổi tối đa khi đáo hạn `max_age_at_loan_end` cao nhất trong các ngân hàng, hoặc của `preferred_bank`; không kéo dài được thì bỏ mã này, #143), `tra_goc_deu` (khi đang chọn trả đều; `monthly_payment` là tháng cao nhất), `giam_khoan_vay` (hạn mức theo DTI an toàn bằng `max_loan()`, làm tròn xuống triệu đồng), `them_nguoi_cung_tra` (thu nhập cần thêm để DTI về ngưỡng an toàn). Ba mã đầu có `total_interest` = tổng lãi cả kỳ của chính phương án đó. Thiếu thu nhập thì chỉ có 2 mã đầu, `dti_percent` `null` |
| `repayment_schedules` | Lịch trả nợ gộp theo năm của **cả hai** phương thức (`annuity`, `reducing_balance`) ở lãi cơ sở (có ưu đãi thì tính cả ưu đãi), mỗi năm: `year`, `first_payment` (khoản trả tháng đầu của năm), `total_paid`, `total_interest` (cộng 12 tháng của `schedule()`), `balance` (dư nợ cuối năm). Dùng khi khách hỏi chọn phương thức (#143, HS-10) |
| `missing_fields` | Trường còn thiếu, **theo thứ tự nên hỏi**: `monthly_income` → `monthly_expenses`, `dependents` → `property_value`, `own_capital` → `age`, `income_type`. Luồng chat hỏi tối đa 2 trường mỗi lượt |
| `assumptions` | Mọi giả định và ngưỡng đã dùng: `code`, `value`, `source`, `as_of` |
| `updated_at` | Ngày mới nhất trong các dữ liệu đã dùng |

**Mức đánh giá** (ngưỡng đọc từ `nguong_tham_khao.json`; xét từ trên xuống, gặp điều kiện đầu tiên thì dừng):

| `rating` | Khi nào |
|---|---|
| `chua_du_thong_tin` | Thiếu `monthly_income`. Không kết luận khả thi khi chưa biết thu nhập |
| `rui_ro_cao` | DTI cơ sở > `dti.acceptable_range.max_percent` (50), hoặc `residual_monthly` < 0, hoặc `banks_age_exceeded` có `preferred_bank` |
| `can_can_nhac` | DTI cơ sở > `dti.safe_range.max_percent` (40), hoặc DTI khi lãi +2% > 50, hoặc DTI khi thu nhập giảm 20% > 50, hoặc `residual_monthly` < `min_residual` |
| `an_toan` | Còn lại |

**Mã lý do:** `THIEU_THU_NHAP`, `THIEU_CHI_TIEU`, `DTI_VUOT_NGUONG_AN_TOAN`, `DTI_VUOT_NGUONG`, `DTI_VUOT_NGUONG_KHI_LAI_TANG_2`, `DTI_VUOT_NGUONG_KHI_LAI_TANG_4`, `DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_20`, `DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_30`, `TIEN_CON_LAI_AM`, `TIEN_CON_LAI_DUOI_TOI_THIEU`, `LTV_VUOT_NGUONG`, `VON_TU_CO_DUOI_KHUYEN_NGHI`, `TUOI_VUOT_KHI_DAO_HAN`, `THU_NHAP_KHONG_DEU`, `DU_PHONG_DUOI_KHUYEN_NGHI` (`emergency_fund.shortfall` > 0, không đổi `rating`). Thêm mã mới thì sửa bảng này trong cùng PR.

Lỗi: sai kiểu, thiếu `amount`/`years` hoặc ngoài khoảng → `422` danh sách lỗi; `calculator.py` từ chối (ví dụ ưu đãi dài hơn kỳ hạn) hoặc `preferred_bank` không có trong dữ liệu → `422` với `detail` là một câu tiếng Việt.

### 3.7. `POST /api/limit`

Tính hạn mức vay theo các giới hạn **khách tự nêu** (phần trăm giá trị tài sản, phần trăm thu nhập). Backend không tự thêm ngưỡng nào, nên kết quả chỉ đúng theo giả định của khách, không phải hạn mức ngân hàng duyệt. Code: `backend/finance/limits.py`. `ai_service` gọi khi khách hỏi hạn mức trong chat.

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `offers` | mảng, tối đa 5 | Không | Mỗi phần tử `{ "name": chuỗi hoặc null, "caps": [...] }`; `caps` có 1–4 giới hạn `{ "basis": "purchase_price" \| "appraised_value", "value": VND, "percent": % }` |
| `desired_amount`, `purchase_price`, `own_capital` | số nguyên VND | Không | Để tính phần vượt hạn mức, tiền tự trả và phần vốn còn thiếu |
| `monthly_income`, `max_dti_percent`, `years`, `rates` | | Không | Đủ cả bốn thì tính thêm hạn mức theo thu nhập ở từng mức lãi (tối đa 4 mức) |
| `existing_monthly_debt` | số nguyên VND | Không, mặc định `0` | |
| `method` | `annuity` \| `reducing_balance` | Không, mặc định `annuity` | |

Ví dụ: giá mua 3 tỷ, định giá 2,5 tỷ, cho vay tối đa 80% giá định giá, muốn vay 2,2 tỷ, có 800 triệu. Kết quả (kèm `input` chép lại dữ liệu gửi lên):

```json
{
  "offers": [
    {
      "name": null,
      "caps": [
        {
          "basis": "appraised_value",
          "value": 2500000000,
          "percent": 80.0,
          "amount": 2000000000
        }
      ],
      "by_asset": 2000000000,
      "by_rate": [],
      "max_loan": 2000000000,
      "over_desired": 200000000,
      "cash_needed": 1000000000,
      "cash_shortfall": 200000000
    }
  ],
  "best": null,
  "payment_capacity": null,
  "desired_ltv_percent": 73.33,
  "updated_at": "2026-10-31"
}
```

| Trường | Ý nghĩa |
|---|---|
| `offers[].by_asset` | Hạn mức theo tài sản: mức **nhỏ nhất** trong các `caps` |
| `offers[].by_rate` | Theo từng mức lãi: `by_income`, `max_loan` và `limited_by` (`asset` hoặc `income`) |
| `offers[].max_loan` | Hạn mức cuối; nhiều mức lãi thì lấy mức thấp nhất |
| `offers[].over_desired`, `cash_needed`, `cash_shortfall` | Phần muốn vay vượt hạn mức, phần giá mua phải tự trả, phần vốn còn thiếu; thiếu dữ liệu thì `null` |
| `best` | Khi có từ 2 đề nghị: tên đề nghị có hạn mức cao hơn và phần chênh; bằng nhau thì `null` |
| `payment_capacity` | Số tiền còn dành được mỗi tháng cho khoản vay mới |
| `desired_ltv_percent` | Số tiền muốn vay trên giá mua (%) |

Không đủ dữ liệu cho hạn mức nào thì trả `422` kèm một câu tiếng Việt.

### 3.8. `POST /api/interest`

Tiền lãi của **một kỳ** tính theo số ngày: `balance × rate / 100 × days / day_basis`, làm tròn đồng. Khác `POST /api/estimate`, nơi lãi tháng bằng lãi năm chia 12.

Gửi lên `{ "balance": 1200000000, "rate": 9, "days": 30, "day_basis": 365 }`; `days` từ 1 đến 366, `day_basis` là `365` (mặc định) hoặc `360`. Trả về các trường đó kèm `interest` và `updated_at`; với ví dụ trên `interest` = `8876712`.

## 4. AI service (`http://localhost:8001`)

Chi tiết nằm trong `ai_service/docs/chat-streaming-api.md` và `ai_service/docs/conversation-api.md`. Tóm tắt:

| Endpoint | Việc |
|---|---|
| `GET /health` | Kiểm tra service |
| `POST /api/v1/conversations` | Tạo cuộc trò chuyện (không bắt buộc, gửi tin nhắn đầu sẽ tự tạo) |
| `GET /api/v1/conversations/{conversation_id}` | Xem trạng thái |
| `GET /api/v1/conversations/{conversation_id}/messages` | Lịch sử tin nhắn |
| `DELETE /api/v1/conversations/{conversation_id}` | Xóa cuộc trò chuyện |
| `POST /api/v1/conversations/{conversation_id}/messages` | Gửi tin nhắn, trả về SSE (`delta`, `done`, `error`) |
| `POST /api/v1/knowledge/documents` | Tải tài liệu vào kho tri thức (multipart) |
| `GET /api/v1/knowledge/documents/{document_id}` | Trạng thái xử lý tài liệu |

Gửi tin nhắn:

```json
{ "client_request_id": "<uuid v4, mỗi tin nhắn một mã>", "text": "Hồ sơ vay mua nhà gồm gì?" }
```

`ai_service` gọi `POST {LOAN_BACKEND_BASE_URL}/api/estimate` khi khách nhờ tính khoản vay. `LOAN_BACKEND_BASE_URL` đặt trong `ai_service/.env`, mặc định `http://127.0.0.1:8000`. Bot hỏi đủ số tiền vay, thời hạn, phương thức trả nợ (`annuity` hoặc `reducing_balance`), có lãi ưu đãi hay không (nếu có: `promo_rate` và `promo_duration_months`) và lãi suất (`rate`; có ưu đãi thì là lãi sau ưu đãi). Khách xác nhận xong, bot gửi đủ `amount`, `years`, `rate`, `method`, `promo_rate`, `promo_duration_months`, rồi kiểm tra response trả lại đúng các giá trị này. Chưa hỗ trợ tính phí trả trước qua chat.

Khi khách hỏi hạn mức theo giới hạn tự nêu hoặc tiền lãi của một kỳ theo số ngày (ý định `limit`), `ai_service` gọi `POST /api/limit` (mục 3.7) hoặc `POST /api/interest` (mục 3.8) rồi dựng câu trả lời bằng mã, không qua mô hình ngôn ngữ. Event `done` của lượt này có `estimate` và `advice` bằng `null`.

Khi mô hình ngôn ngữ lỗi hoặc hết giờ ở luồng tư vấn và so sánh ngân hàng, số liệu đã có từ backend nên `ai_service` vẫn trả event `done` với bản trả lời do mã dựng, không trả `error`.

Khi khách xin tư vấn (luồng ADVICE, #111, #112), `ai_service` gọi `POST {LOAN_BACKEND_BASE_URL}/api/advise` (mục 3.6) và `/api/banks/rank` (mục 3.5), rồi đưa kết quả vào trường `advice` của event `done` theo mục 3.2. Mọi số trong `reply` phải có trong kết quả này (lớp kiểm tra số, #113).

Event SSE `done` chứa `estimate` có cấu trúc khi lượt chat hoàn tất phép tính thành công; nếu lượt chat không tạo estimate thì trường này là `null`. Ví dụ phần `data` của event:

```json
{
  "reply": "Khoản vay 1 tỷ đồng trong 20 năm, lãi suất 9.5%/năm...",
  "estimate": {
    "amount": 1000000000,
    "years": 20,
    "rate": 9.5,
    "method": "annuity",
    "promo_rate": null,
    "promo_duration_months": 0,
    "monthly_payment": 8770000,
    "total_interest": 1104800000,
    "updated_at": "2026-10-31"
  }
}
```

`estimate` dùng cùng cấu trúc phẳng với response `POST /api/estimate` (mục 3.3): đầu vào gồm `amount`, `years`, `rate`, `method`, `promo_rate`, `promo_duration_months`; kết quả gồm `monthly_payment`, `total_interest`, `updated_at`. `rate` là số. `method`, `promo_rate`, `promo_duration_months` là đúng giá trị khách đã xác nhận; không có ưu đãi thì `promo_rate` là `null` và `promo_duration_months` là `0`. Khi lượt chat không tạo kết quả estimate, trường này là `null`.

## 5. Nối backend với AI service

Mục tiêu: frontend **không đổi** gì, vẫn gọi `POST /api/chat`. Code nằm trong `backend/app/main.py` (phần "Nối /api/chat với ai_service").

1. Backend nhận `{ message, session_id }`.
2. Backend gọi `POST {AI_SERVICE_URL}/api/v1/conversations/{conversation_id}/messages` với `{ "client_request_id": <mã frontend gửi, không có thì tạo uuid v4 mới>, "text": message }`.
   - `conversation_id` = `session_id` nếu đó là UUID (frontend dùng `crypto.randomUUID()`). Nếu `session_id` là chuỗi khác thì backend đổi thành một UUID cố định theo chuỗi đó (uuid5), nên cùng `session_id` vẫn cùng cuộc trò chuyện. Không gửi `session_id` thì mỗi tin nhắn là một cuộc trò chuyện mới.
3. Backend đọc SSE đến event `done`, lấy `reply` và `estimate`, rồi trả `{ reply, updated_at, estimate }` cho frontend. Event `delta` bị bỏ qua.
   - `estimate`: backend kiểm tra các trường đầu vào (`amount`, `years`, `rate`, ...) bằng cùng quy tắc của `/api/estimate`. `monthly_payment`, `total_interest` phải là số nguyên ≥ 0; thiếu hoặc sai (số âm, số lẻ, chuỗi) thì backend tự tính lại bằng `calculator.py`. Đầu vào sai thì trả `estimate: null` nhưng vẫn trả `reply`. Trường lạ không có trong hợp đồng bị bỏ.
   - `grace_period_months` (không bắt buộc): lớn hơn 0 thì backend kiểm tra như `/api/estimate` (nhỏ hơn `years * 12`) và tự tính `grace_monthly_payment`, `after_grace_monthly_payment` bằng `calculator.py`. Ân hạn sai thì trả `estimate: null`, vẫn trả `reply`.
   - `advice` (không bắt buộc): kiểm tra theo mục 3.2 rồi chuyển tiếp nguyên vẹn; sai thì trả `advice: null`, vẫn trả `reply` (#107).
   - `updated_at` của response lấy theo `estimate.updated_at` nếu có; không có estimate mà có `advice` thì lấy `advice.updated_at`; không thì là ngày dữ liệu của backend.
4. Thử lại tối đa **3 lần** (tính cả lần đầu) với **cùng** `client_request_id` khi: event `error` có `retryable: true` (chờ `retry_after` giây nếu có), lỗi mạng, hết giờ, HTTP 5xx, hoặc luồng kết thúc mà không có `done`. Lỗi `retryable: false` hoặc HTTP 4xx thì dừng ngay. Hết số lần thì backend trả `502`. Tổng thời gian của mọi lần thử tối đa **110 giây**, ngắn hơn 120 giây chờ của giao diện; phần còn lại dưới 5 giây thì không thử lại nữa. Mã `MESSAGE_PROCESSING`, `CONVERSATION_BUSY` nghĩa là lượt trước còn chạy: backend chờ `retry_after` rồi hỏi lại cùng mã, không tính vào 3 lần thử. Phía `ai_service` giữ tổng thời gian một lượt dưới 55 giây (bước hiểu câu hỏi chậm thì bước viết bị rút ngắn), để backend không ngắt kết nối khi câu trả lời sắp xong.
5. Chưa đặt `AI_SERVICE_URL` thì backend giữ câu trả lời mẫu.

Biến môi trường của backend:

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `AI_SERVICE_URL` | (trống) | Ví dụ `http://127.0.0.1:8001`. Để trống thì dùng câu trả lời mẫu |
| `AI_SERVICE_TIMEOUT` | `60` | Số giây chờ `ai_service` trả lời mỗi lần gửi |

Còn mở: có cho frontend nhận chữ chạy dần (stream) không. Nếu có thì thêm endpoint `POST /api/chat/stream` riêng, giữ `POST /api/chat` như cũ.

## 6. Bảng tên trường dùng chung

| Ý nghĩa | `data/` + `docs/schema.md` | `calculator.py` | `/api/estimate` | Frontend | `ai_service` |
|---|---|---|---|---|---|
| Số tiền vay | `min_loan_amount`, `max_loan_amount` (hạn mức) | `principal` | `amount` | `estimate.amount` | `amount` |
| Thời hạn | `max_loan_term_years` | `months` | `years` | `estimate.years` | `years` |
| Lãi ưu đãi | `interest_rate.promo_rate` | `promo_rate` | `promo_rate` | | `promo_rate` |
| Số tháng ưu đãi | `interest_rate.promo_duration_months` | `promo_duration_months` | `promo_duration_months` | | `promo_duration_months` |
| Lãi sau ưu đãi | `floating_rate_estimated` hoặc lãi cơ sở + `floating_margin` | `annual_rate` | `rate` | `estimate.rate` | `rate` |
| Phương thức | `repayment_methods[]` | `method` | `method` | `estimate.method` | `method` |
| Tỷ lệ cho vay | `max_ltv_percent` (đơn vị %, 70 = 70%) | max_loan() nhận `max_ltv` theo % (80) còn `max_dti` theo tỷ lệ (0.5) | | | |
| Ngày cập nhật | `updated_at` (file), `last_updated` (từng gói) | | `updated_at` | `updated_at` | `updated_at` |
| Thu nhập ròng hằng tháng | | `monthly_income` (max_loan) | `monthly_income` (`/api/estimate`, `/api/advise`) | `advice.profile.monthly_income` | `monthly_income` |
| Nợ khác hằng tháng | | `existing_monthly_debt` | `existing_monthly_debt` | | `existing_monthly_debt` |
| Chi tiêu, người phụ thuộc, vốn tự có, tuổi, loại thu nhập | | | `monthly_expenses`, `dependents`, `own_capital`, `age`, `income_type` (`/api/advise`) | `advice.profile.*` | cùng tên |
| Mức đánh giá | `nguong_tham_khao.json` | `advice.py` | `rating`, `reasons` (`/api/advise`) | `advice.rating` | `rating` |

Lưu ý: `max_ltv_percent` tính theo **%** (70), còn `ltv()` trả về **tỷ lệ** (0.7). So sánh hai giá trị thì nhân hoặc chia cho 100.

## 7. Việc còn mở
- Chế độ mock của frontend tính bằng `schedule()` trong `frontend/src/lib/loan.js`, bản chép của `calculator.py`. Sửa công thức hay câu báo lỗi ở `calculator.py` thì sửa cả bản JS (Định, Sang).
- `DATA_UPDATED` đang khai báo hai nơi (`backend/app/main.py`, `frontend/src/config.js`). Đổi ngày thì sửa cả hai.




