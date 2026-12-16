# Schema dữ liệu Gói vay mua nhà của các Ngân hàng

> **Tài liệu phục vụ Dự án:** Chatbot Tư vấn Vay Mua Nhà  
> **Người thực hiện:** Vương (Nhóm Dữ liệu)  
> **Ngày ban hành:** 31/10/2026  
> **Tập tin mẫu áp dụng:** `data/banks_sample.json`  
> **Trạng thái:** Hoàn thành thiết kế schema (Task 12)

---

## 1. Mục đích và phạm vi thiết kế

Schema này định nghĩa cấu trúc dữ liệu chuẩn hóa cho các sản phẩm/gói vay mua nhà cá nhân tại các ngân hàng thương mại Việt Nam.

Cấu trúc schema được thiết kế nhằm đáp ứng:
1. **Chatbot Retrieval & Prompt Context:** Cung cấp thông tin chính xác về lãi suất, hạn mức, điều kiện để chatbot trả lời các thắc mắc của người dùng.
2. **Công cụ so sánh & Tính toán khoản vay:** Cung cấp các thông số định lượng (`promo_rate`, `floating_margin`, `max_ltv_percent`, `max_loan_term_years`) để tính toán lịch trả nợ (niên kim hoặc gốc đều lãi giảm dần) và so sánh giữa các ngân hàng.
3. **Tính minh bạch & Tra cứu nguồn gốc:** Bắt buộc có thông tin nguồn (`source_url`) và ngày cập nhật (`last_updated`) để đảm bảo người dùng nắm rõ tính thời điểm của dữ liệu.

---

## 2. Đặc tả các trường dữ liệu (Field Dictionary)

Một bản ghi gói vay ngân hàng (`BankLoanPackage`) bao gồm 6 nhóm trường dữ liệu chính:

### 2.1. Nhóm Thông tin Ngân hàng (`bank_info`)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `id` | `string` | **Có** | Mã định danh duy nhất (kebab-case) dùng làm khóa định danh. | `"vietcombank"`, `"bidv"` |
| `code` | `string` | **Có** | Mã viết tắt/giao dịch của ngân hàng (chữ in hoa). | `"VCB"`, `"BIDV"` |
| `name` | `string` | **Có** | Tên đầy đủ có dấu của ngân hàng. | `"Ngân hàng TMCP Ngoại thương Việt Nam"` |
| `short_name` | `string` | **Có** | Tên thương mại phổ biến ngắn gọn. | `"Vietcombank"`, `"Techcombank"` |
| `logo_url` | `string` | Không | Đường dẫn URL hoặc asset icon/logo của ngân hàng. | `"/assets/banks/vcb.svg"` |
| `website` | `string` | **Có** | Địa chỉ website chính thức của ngân hàng. | `"https://www.vietcombank.com.vn"` |
| `source_url` | `string` | **Có** | Địa chỉ URL trang sản phẩm vay mua nhà làm nguồn đối soát. | `"https://www.vietcombank.com.vn/vi-VN/KHCN/SPDV/Vay/Vay-mua-nha-dat"` |
| `package_name` | `string` | **Có** | Tên sản phẩm hoặc gói tín dụng nhà ở cụ thể. | `"Vay mua nhà ở, đất ở (Gói Nhà Mới Thành Đạt)"` |

---

### 2.2. Nhóm Lãi suất (`interest_rate`)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `promo_rate` | `number` hoặc `null` | **Có** (cho phép `null`) | Lãi suất ưu đãi tiêu chuẩn năm (%/năm) áp dụng trong kỳ đầu. Để `null` nếu trang nguồn không công bố. | `5.2`, `6.8`, `null` |
| `promo_duration_months` | `integer` hoặc `null` | **Có** (cho phép `null`) | Thời gian cố định lãi suất ưu đãi (số tháng). Phải cùng có giá trị hoặc cùng `null` với `promo_rate`. | `12`, `24`, `null` |
| `floating_margin` | `number` hoặc `null` | **Có** (cho phép `null`) | Biên độ lãi suất cộng thêm sau khi hết thời gian ưu đãi (%/năm). Để `null` nếu trang nguồn không công bố. | `3.5`, `null` |
| `floating_rate_estimated` | `number` hoặc `null` | Không | Mức lãi suất thả nổi ước tính hiện tại (%/năm = Lãi suất cơ sở + Biên độ). | `9.5`, `10.2`, `null` |
| `reference_rate_type` | `string` | **Có** | Tên loại lãi suất tham chiếu dùng để tính lãi suất thả nổi. | `"LSTK 12T trả sau"`, `"Lãi suất cơ sở Techcombank"` |
| `adjustment_frequency_months` | `integer` | **Có** | Chu kỳ điều chỉnh lãi suất thả nổi (thường 3 hoặc 6 tháng). | `3`, `6` |
| `rate_options` | `array[object]`| Không | Danh sách các phương án lựa chọn lãi suất ưu đãi khác nhau của gói vay. | Xem mục 2.2.1 |
| `floating_reference` | `object` | Không | Thông tin lãi suất tham chiếu và biên độ phục vụ tính lãi sau ưu đãi. | Xem mục 2.2.2 |

#### 2.2.1. Cấu trúc một phần tử trong `rate_options`:
* `duration_months` (`integer`): Số tháng ưu đãi (ví dụ: `6`, `12`, `24`, `36`).
* `rate` (`number`): Lãi suất tương ứng (%/năm, ví dụ: `5.5`, `6.5`, `7.5`).
* `conditions` (`string`): Điều kiện đi kèm (ví dụ: *"Yêu cầu thời gian vay tối thiểu bằng 2 lần thời gian ưu đãi"*).

#### 2.2.2. Cấu trúc `floating_reference` (Phần B):
* `reference_name` (`string`): Tên nguồn/loại lãi suất tham chiếu (ví dụ: LSTK 12T hoặc Lãi suất cơ sở).
* `reference_rate_percent` (`number` hoặc `null`): Mức lãi suất tham chiếu hiện tại (%/năm).
* `margin_min_percent` (`number` hoặc `null`): Biên độ cộng tối thiểu (%/năm).
* `margin_max_percent` (`number` hoặc `null`): Biên độ cộng tối đa (%/năm). Nếu nguồn chỉ công bố mức "từ X%" thì trường này để `null`.
* `formula_description` (`string`): Diễn giải công thức tính lãi thả nổi.
* `as_of` (`string`): Ngày hiệu lực hoặc ngày ngân hàng công bố lãi suất tham chiếu/biểu lãi suất (`YYYY-MM-DD`).
* `source_url` (`string`): Đường dẫn trực tiếp tra cứu biểu lãi suất tham chiếu chính thức của ngân hàng.
* **Quy tắc tính lãi sau ưu đãi tham khảo (thống nhất cho Backend và Chatbot):**
  * Lãi tham khảo = `reference_rate_percent` + `margin_min_percent`.
  * Thiếu một trong hai trường (`null`) thì **không tính được** (hệ thống không tự suy đoán, cần dựa vào giả định do người dùng cung cấp hoặc thông báo chưa đủ dữ liệu).
  * Nếu có cả `margin_max_percent`, khoảng lãi sau ưu đãi tham khảo là từ (`reference_rate_percent` + `margin_min_percent`) đến (`reference_rate_percent` + `margin_max_percent`).

---

### 2.3. Nhóm Ưu đãi & Chính sách (`promotions`)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `summary` | `string` | **Có** | Tóm tắt các điểm nổi bật của chính sách ưu đãi. | `"Lãi suất ưu đãi 5.2% trong 12 tháng, ân hạn gốc 12 tháng"` |
| `grace_period_months` | `integer` hoặc `null` | **Có** | Thời gian ân hạn trả nợ gốc tối đa (số tháng). Nhập `0` nếu ngân hàng không cho ân hạn, `null` nếu chưa công bố. | `12`, `24` |
| `early_repayment_penalty` | `object` | **Có** | Quy định mức phí phạt khi tất toán hoặc trả nợ trước hạn. | Xem mục 2.3.1 |
| `special_offers` | `array[string]`| Không | Các quà tặng, giảm phí dịch vụ hoặc chương trình kết nối đối tác. | `["Tặng tài khoản số đẹp", "Miễn phí thẩm định giá"]` |
| `offers` | `array[object]` | Không | Danh sách các chương trình ưu đãi chi tiết kèm ngày công bố và nguồn. | Xem mục 2.3.2 |

#### 2.3.1. Cấu trúc `early_repayment_penalty`:
* `fee_published` (`boolean`): Bắt buộc. `true` nếu nguồn ngân hàng công bố biểu phí theo năm, đủ để điền `tiers`; `false` nếu chưa công bố (khi đó `tiers` phải là danh sách rỗng `[]`, người dùng hoặc consumer hiểu là "chưa rõ phí", không đồng nghĩa với miễn phí).
* `rate_is_upper_bound` (`boolean`): Bắt buộc. `true` nếu các mức `rate_percent` trong `tiers` là mức trần của khoảng phí công bố (kết quả tính phí phải ghi nhận là "tối đa"); `false` nếu là mức thu cố định. Lưu ý: trường này chỉ được mang giá trị `true` khi `fee_published` là `true`.
* `description` (`string`): Diễn giải tổng quan phí phạt và nguồn đối soát.
* `tiers` (`array[object]`): Chi tiết mức phí theo từng năm vay (bắt buộc rỗng nếu `fee_published` là `false`):
  * `from_year` (`integer`): Từ năm thứ.
  * `to_year` (`integer`): Đến năm thứ.
  * `rate_percent` (`number`): Tỷ lệ phí tính trên số tiền nợ gốc trả trước (%): `1.5`, `1.0`, `0.5`, hoặc `0.0` (miễn phí). Nếu nguồn chỉ công bố khoảng phí, lưu mức trần trong trường này và ghi rõ mức đó là trần trong `description`; kết quả ranking phải đánh dấu phí là mức trần (`rate_is_upper_bound: true`).

#### 2.3.2. Cấu trúc một phần tử trong `promotions.offers` (Phần B):
* `name` (`string`): Tên gói / chương trình ưu đãi.
* `rate` (`number` hoặc `null`): Lãi suất ưu đãi (%/năm). Để `null` nếu nguồn không công bố con số cụ thể.
* `months` (`integer` hoặc `null`): Số tháng cố định lãi suất ưu đãi. Để `null` nếu nguồn không ghép mức lãi với kỳ hạn cụ thể.
* `conditions` (`string`): Điều kiện áp dụng chi tiết.
* `target` (`string`): Đối tượng khách hàng mục tiêu (ví dụ: người trẻ dưới 35 tuổi, nhà đầu tiên...).
* `as_of` (`string`): Ngày hiệu lực hoặc ngày công bố số liệu (`YYYY-MM-DD`).
* `source_url` (`string`): Đường dẫn trực tiếp tới trang thông báo/sản phẩm chính thức.

---

### 2.4. Nhóm Hạn mức & Thời hạn (`loan_limit`)
> **Quy tắc `null` (từ phiên bản 1.6.0):** số nào không chỉ ra được trên trang của ngân hàng thì để `null`, không điền mức "thường gặp". `null` nghĩa là **chưa có số công bố**, không phải là không giới hạn. Nơi dùng dữ liệu bỏ qua điều kiện đó hoặc ghi "Chưa công bố"; riêng ân hạn gốc, `/api/banks/rank` loại ngân hàng có `null` khi người dùng yêu cầu ân hạn.

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `max_ltv_percent` | `number` hoặc `null` | **Có** | Tỷ lệ cho vay tối đa so với giá trị tài sản bảo đảm (Loan-to-Value %). | `70.0`, `80.0`, `100.0` |
| `max_ltv_note` | `string` | Không | Ghi chú điều kiện đạt được LTV tối đa (ví dụ nếu bổ sung BĐS khác). | `"Tối đa 100% nếu có TSBĐ độc lập bổ sung, 70% nếu TSBĐ là chính ngôi nhà"` |
| `max_loan_term_years` | `integer` hoặc `null` | **Có** | Thời hạn vay vốn tối đa (số năm). | `30`, `35`, `45` |
| `min_loan_term_years` | `integer` hoặc `null` | Không | Thời hạn vay vốn tối thiểu (số năm). | `3`, `5` |
| `max_loan_amount` | `number` hoặc `null` | Không | Hạn mức số tiền vay tối đa (VND). Để `null` nếu chưa công bố. | `50000000000` (50 tỷ VND) |
| `min_loan_amount` | `number` hoặc `null` | Không | Số tiền cho vay tối thiểu (VND). | `100000000` (100 triệu VND) |

---

### 2.5. Nhóm Điều kiện Vay (`eligibility`)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `min_age` | `integer` hoặc `null` | **Có** | Độ tuổi tối thiểu của khách hàng tại thời điểm vay (năm). | `18` |
| `max_age_at_loan_end` | `integer` hoặc `null` | **Có** | Độ tuổi tối đa của khách hàng khi **kết thúc** thời hạn vay (năm). Nguồn chỉ nêu tuổi tại thời điểm vay thì để `null` và ghi vào `borrower_scope`. | `70`, `75` |
| `borrower_scope` | `string` | **Có** | Đối tượng khách hàng được vay vốn. | `"Công dân Việt Nam, vay mua nhà cho bản thân hoặc người thân"` |
| `min_monthly_income` | `number` hoặc `null` | Không | Mức thu nhập tối thiểu hàng tháng được khuyến nghị (VND). | `10000000` (10 triệu VND) |
| `accepted_collateral` | `array[string]`| **Có** | Các loại tài sản được ngân hàng chấp nhận làm tài sản bảo đảm. | `["BĐS có Sổ đỏ/Sổ hồng", "HĐMB nhà ở dự án"]` |
| `processing_time_days` | `string` hoặc `null` | Không | Thời gian xử lý & phê duyệt hồ sơ tham khảo. | `"05 ngày làm việc kể từ khi nhận đủ hồ sơ"` |
| `general_requirements` | `array[string]`| **Có** | Danh sách các điều kiện tiên quyết cần đáp ứng. | `["Lịch sử CIC không có nợ xấu nhóm 2 trở lên", "Nguồn thu nhập ổn định"]` |
| `required_documents` | `array[string]` | Không | Danh sách giấy tờ hồ sơ cần chuẩn bị theo công bố riêng của ngân hàng (`[]` nếu trang nguồn không liệt kê chi tiết). | `["CCCD/Hộ chiếu", "Hợp đồng lao động"]` |
| `documents_note` | `string` | Không | Ghi chú nguồn hoặc lý do nếu `required_documents` để rỗng. | `"Trang sản phẩm không liệt kê danh sách hồ sơ chi tiết"` |

---

### 2.6. Nhóm Chi phí & Bảo hiểm (`fees` - Phần B)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ |
|:---|:---:|:---:|:---|
| `valuation_fee` | `object` | Không | Phí thẩm định tài sản (`amount_description`, `amount_vnd`, `as_of`, `source_url`). |
| `late_payment_fee` | `object` | Không | Phí/lãi suất phạt trả chậm (`rate_description`, `rate_percent`, `as_of`, `source_url`). |
| `insurance` | `object` | Không | Chính sách bảo hiểm (`mandatory`, `optional`, `rate_description`, `as_of`, `source_url`). |

---

### 2.7. Nhóm Phương thức Trả nợ & Metadata (`repayment_methods` & `metadata`)
| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả & Ý nghĩa nghiệp vụ | Ví dụ |
|:---|:---:|:---:|:---|:---|
| `repayment_methods` | `array[string]`| **Có** | Các phương thức trả nợ hỗ trợ: `"annuity"` (niên kim cố định gốc + lãi), `"reducing_balance"` (gốc đều, lãi giảm dần). | `["reducing_balance", "annuity"]` |
| `last_updated` | `string` | **Có** | Ngày rà soát & cập nhật thông số theo định dạng chuẩn `YYYY-MM-DD`. | `"2026-10-31"` |
| `disclaimer` | `string` | **Có** | Lời khuyến cáo pháp lý và tính chất tham khảo của dữ liệu. | `"Thông tin mang tính tham khảo..."` |

---

## 3. JSON Schema định dạng chuẩn (JSON Schema Draft-07)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "BankLoanPackageList",
  "description": "Schema định dạng danh sách sản phẩm vay mua nhà của các ngân hàng thương mại",
  "type": "object",
  "required": ["version", "updated_at", "banks"],
  "properties": {
    "version": { "type": "string" },
    "updated_at": { "type": "string", "format": "date" },
    "description": { "type": "string" },
    "banks": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "id",
          "code",
          "name",
          "short_name",
          "website",
          "source_url",
          "package_name",
          "interest_rate",
          "promotions",
          "loan_limit",
          "eligibility",
          "repayment_methods",
          "last_updated",
          "disclaimer"
        ],
        "properties": {
          "id": { "type": "string" },
          "code": { "type": "string" },
          "name": { "type": "string" },
          "short_name": { "type": "string" },
          "logo_url": { "type": ["string", "null"] },
          "website": { "type": "string", "format": "uri" },
          "source_url": { "type": "string", "format": "uri" },
          "package_name": { "type": "string" },
          "interest_rate": {
            "type": "object",
            "required": [
              "promo_rate",
              "promo_duration_months",
              "floating_margin",
              "reference_rate_type",
              "adjustment_frequency_months"
            ],
            "properties": {
              "promo_rate": { "type": ["number", "null"], "minimum": 0 },
              "promo_duration_months": { "type": ["integer", "null"], "minimum": 1 },
              "floating_margin": { "type": ["number", "null"], "minimum": 0 },
              "floating_rate_estimated": { "type": ["number", "null"] },
              "reference_rate_type": { "type": "string" },
              "adjustment_frequency_months": { "type": "integer", "minimum": 1 },
              "rate_options": {
                "type": "array",
                "items": {
                  "type": "object",
                  "required": ["duration_months", "rate"],
                  "properties": {
                    "duration_months": { "type": "integer" },
                    "rate": { "type": "number" },
                    "conditions": { "type": "string" }
                  }
                }
              },
              "floating_reference": {
                "type": "object",
                "required": [
                  "reference_name",
                  "reference_rate_percent",
                  "margin_min_percent",
                  "margin_max_percent",
                  "formula_description",
                  "as_of",
                  "source_url"
                ],
                "properties": {
                  "reference_name": { "type": "string" },
                  "reference_rate_percent": { "type": ["number", "null"], "minimum": 0 },
                  "margin_min_percent": { "type": ["number", "null"], "minimum": 0 },
                  "margin_max_percent": { "type": ["number", "null"], "minimum": 0 },
                  "formula_description": { "type": "string" },
                  "as_of": { "type": "string" },
                  "source_url": { "type": "string" }
                }
              }
            }
          },
          "promotions": {
            "type": "object",
            "required": ["summary", "grace_period_months", "early_repayment_penalty"],
            "properties": {
              "summary": { "type": "string" },
              "grace_period_months": { "type": ["integer", "null"], "minimum": 0 },
              "early_repayment_penalty": {
                "type": "object",
                "required": ["fee_published", "rate_is_upper_bound", "description", "tiers"],
                "properties": {
                  "fee_published": { "type": "boolean" },
                  "rate_is_upper_bound": { "type": "boolean" },
                  "description": { "type": "string" },
                  "tiers": {
                    "type": "array",
                    "items": {
                      "type": "object",
                      "required": ["from_year", "to_year", "rate_percent"],
                      "properties": {
                        "from_year": { "type": "integer" },
                        "to_year": { "type": "integer" },
                        "rate_percent": { "type": "number" }
                      }
                    }
                  }
                }
              },
              "special_offers": {
                "type": "array",
                "items": { "type": "string" }
              },
              "offers": {
                "type": "array",
                "items": {
                  "type": "object",
                  "required": ["name", "rate", "months", "conditions", "target", "as_of", "source_url"],
                  "properties": {
                    "name": { "type": "string" },
                    "rate": { "type": ["number", "null"], "minimum": 0 },
                    "months": { "type": ["integer", "null"], "minimum": 1 },
                    "conditions": { "type": "string" },
                    "target": { "type": "string" },
                    "as_of": { "type": "string" },
                    "source_url": { "type": "string" }
                  }
                }
              }
            }
          },
          "loan_limit": {
            "type": "object",
            "required": ["max_ltv_percent", "max_loan_term_years"],
            "properties": {
              "max_ltv_percent": { "type": ["number", "null"], "minimum": 1, "maximum": 100 },
              "max_ltv_note": { "type": "string" },
              "max_loan_term_years": { "type": ["integer", "null"], "minimum": 1, "maximum": 50 },
              "min_loan_term_years": { "type": ["integer", "null"], "minimum": 1 },
              "max_loan_amount": { "type": ["number", "null"] },
              "min_loan_amount": { "type": ["number", "null"] }
            }
          },
          "eligibility": {
            "type": "object",
            "required": [
              "min_age",
              "max_age_at_loan_end",
              "borrower_scope",
              "accepted_collateral",
              "general_requirements"
            ],
            "properties": {
              "min_age": { "type": ["integer", "null"], "minimum": 18 },
              "max_age_at_loan_end": { "type": ["integer", "null"], "maximum": 80 },
              "borrower_scope": { "type": "string" },
              "min_monthly_income": { "type": ["number", "null"] },
              "accepted_collateral": {
                "type": "array",
                "items": { "type": "string" }
              },
              "processing_time_days": { "type": ["string", "null"] },
              "general_requirements": {
                "type": "array",
                "items": { "type": "string" }
              },
              "required_documents": {
                "type": "array",
                "items": { "type": "string" }
              },
              "documents_note": { "type": "string" }
            }
          },
          "fees": {
            "type": "object",
            "required": ["valuation_fee", "late_payment_fee", "insurance"],
            "properties": {
              "valuation_fee": {
                "type": "object",
                "required": ["amount_description", "amount_vnd", "as_of", "source_url"],
                "properties": {
                  "amount_description": { "type": "string" },
                  "amount_vnd": { "type": ["number", "null"], "minimum": 0 },
                  "as_of": { "type": "string" },
                  "source_url": { "type": "string" }
                }
              },
              "late_payment_fee": {
                "type": "object",
                "required": ["rate_description", "rate_percent", "as_of", "source_url"],
                "properties": {
                  "rate_description": { "type": "string" },
                  "rate_percent": { "type": ["number", "null"], "minimum": 0 },
                  "as_of": { "type": "string" },
                  "source_url": { "type": "string" }
                }
              },
              "insurance": {
                "type": "object",
                "required": ["mandatory", "optional", "rate_description", "as_of", "source_url"],
                "properties": {
                  "mandatory": { "type": "string" },
                  "optional": { "type": "string" },
                  "rate_description": { "type": "string" },
                  "as_of": { "type": "string" },
                  "source_url": { "type": "string" }
                }
              }
            }
          },
          "repayment_methods": {
            "type": "array",
            "items": { "type": "string", "enum": ["annuity", "reducing_balance"] }
          },
          "last_updated": { "type": "string", "format": "date" },
          "disclaimer": { "type": "string" }
        }
      }
    }
  }
}
```

---

## 4. Ví dụ cấu trúc dữ liệu JSON mẫu

```json
{
  "id": "vietcombank",
  "code": "VCB",
  "name": "Ngân hàng TMCP Ngoại thương Việt Nam",
  "short_name": "Vietcombank",
  "website": "https://www.vietcombank.com.vn",
  "source_url": "https://www.vietcombank.com.vn/vi-VN/KHCN/SPDV/Vay/Vay-mua-nha-dat",
  "package_name": "Vay mua nhà ở, đất ở (Gói Nhà Mới Thành Đạt)",
  "interest_rate": {
    "promo_rate": 5.2,
    "promo_duration_months": 12,
    "floating_margin": 3.5,
    "floating_rate_estimated": 9.2,
    "reference_rate_type": "Lãi suất tiết kiệm 12 tháng trả sau",
    "adjustment_frequency_months": 3,
    "rate_options": [
      { "duration_months": 12, "rate": 5.2, "conditions": "Áp dụng năm đầu" },
      { "duration_months": 24, "rate": 6.5, "conditions": "Thời hạn vay tối thiểu 48 tháng" }
    ]
  },
  "promotions": {
    "summary": "Lãi suất chỉ từ 5.2%/năm, thời hạn vay đến 30 năm, hạn mức 50 tỷ đồng",
    "grace_period_months": 12,
    "early_repayment_penalty": {
      "fee_published": true,
      "rate_is_upper_bound": false,
      "description": "Phí phạt giảm dần từ năm 1 đến năm 5, miễn phí từ năm thứ 6",
      "tiers": [
        { "from_year": 1, "to_year": 1, "rate_percent": 1.5 },
        { "from_year": 2, "to_year": 3, "rate_percent": 1.0 },
        { "from_year": 4, "to_year": 5, "rate_percent": 0.5 },
        { "from_year": 6, "to_year": 30, "rate_percent": 0.0 }
      ]
    },
    "special_offers": [
      "Miễn phí duy trì dịch vụ VCB Digibank",
      "Tặng tài khoản số đẹp theo ngày sinh/số điện thoại"
    ]
  },
  "loan_limit": {
    "max_ltv_percent": 70.0,
    "max_ltv_note": "Tối đa 70% giá trị TSBĐ là chính ngôi nhà, lên đến 100% nếu có TSBĐ độc lập bổ sung",
    "max_loan_term_years": 30,
    "min_loan_term_years": 3,
    "max_loan_amount": 50000000000,
    "min_loan_amount": 100000000
  },
  "eligibility": {
    "min_age": 18,
    "max_age_at_loan_end": 75,
    "borrower_scope": "Công dân Việt Nam, vay mua nhà cho bản thân hoặc người thân (vợ/chồng/bố/mẹ/con)",
    "min_monthly_income": 10000000,
    "accepted_collateral": [
      "Nhà ở, đất ở có Giấy chứng nhận (Sổ đỏ/Sổ hồng)",
      "Căn hộ chung cư hình thành trong tương lai thuộc dự án hợp tác",
      "Giấy tờ có giá, sổ tiết kiệm do VCB phát hành"
    ],
    "processing_time_days": "3 - 5 ngày làm việc",
    "general_requirements": [
      "Có nguồn thu nhập ổn định và đủ năng lực trả nợ gốc, lãi",
      "Không có lịch sử nợ xấu tại CIC tại thời điểm thẩm định"
    ]
  },
  "repayment_methods": ["reducing_balance", "annuity"],
  "last_updated": "2026-10-31",
  "disclaimer": "Thông tin chỉ mang tính tham khảo, chi tiết phụ thuộc phê duyệt tín dụng của Vietcombank."
}
```

---

## 5. Schema cho `data/chi_phi_mua_nha.json` (Chi phí mua nhà ngoài ngân hàng)

* Trường gốc bắt buộc: `version` (`string`), `updated_at` (`YYYY-MM-DD`), `description` (`string`), `cost_groups` (`array[object]`).
* Mỗi phần tử trong `cost_groups` gồm: `group_id` (`string`), `group_name` (`string`), `items` (`array[object]`).
* Mỗi phần tử trong `items` gồm:
  * `code` (`string`), `name` (`string`), `rate_description` (`string`), `payer_typical` (`string`).
  * `legal_basis` (`string`): Căn cứ pháp lý (hoặc `"theo biểu phí từng ngân hàng"`).
  * `as_of` (`string`): Ngày đối soát/hiệu lực (`YYYY-MM-DD`).
  * `source_url` (`string` hoặc `null`): Đường dẫn văn bản pháp luật cụ thể (hoặc `null` nếu thuộc biểu phí riêng của ngân hàng/địa phương).

---

## 6. Schema cho `data/nguong_tham_khao.json` (Ngưỡng tài chính & Stress-test)

* Trường gốc bắt buộc: `version` (`string`), `updated_at` (`YYYY-MM-DD`), `description` (`string`), `thresholds` (`object`).
* Các khóa bắt buộc trong `thresholds`: `dti`, `ltv`, `equity_ratio`, `emergency_fund`, `stress_test`.
* Mỗi ngưỡng phải có `name` (`string`), `unit` (`string`), `basis` (`string`, ví dụ `"quy ước của nhóm"`), `as_of` (`YYYY-MM-DD`), `source_url` (`string` hoặc `null`).
* Riêng `stress_test` phải có danh sách `scenarios` với tối thiểu 2 kịch bản thử lãi suất tăng `+2%` và `+4%`.
