import { API_URL, CHAT_TIMEOUT_MS, DATA_UPDATED, USE_MOCK } from "../config.js";
import { ltv, maxLoan, prepayFee, schedule, shortVnd, vnd } from "./loan.js";

// Lỗi có câu tiếng Việt để hiện thẳng cho người dùng (422 từ backend hoặc kiểm tra ở mock)
export class ApiError extends Error {}
// Lỗi khi hỏi /api/chat, `code` hiện trên thẻ lỗi: NETWORK_ERROR (không tới được backend),
// TIMEOUT (quá CHAT_TIMEOUT_MS chưa có trả lời) hoặc HTTP_<mã>
export class ChatError extends Error {
  constructor(code) { super(code); this.code = code; }
}

async function request(path, init) {
  const res = await fetch(`${API_URL}${path}`, init);
  if (res.ok) return res.json();
  if (res.status === 422) {
    const body = await res.json().catch(() => null);
    throw new ApiError(typeof body?.detail === "string" ? body.detail : "Thông tin nhập chưa hợp lệ, vui lòng kiểm tra lại.");
  }
  throw new Error("HTTP " + res.status);
}

const delay = (ms) => new Promise((r) => setTimeout(r, ms));

/* Hợp đồng API (khớp docs/api.md, mục 3.2):
   POST {API_URL}/api/chat  { message, session_id, client_request_id? }
   ->   { reply, updated_at, estimate?: { amount, years, rate, method?, monthly_payment?, total_interest? },
          advice?: kết quả /api/advise (mục 3.6) kèm profile, ranked_banks }
   Thiếu monthly_payment thì EstimateCard gọi estimateLoan() để backend tính. */
// requestId: gửi lại cùng mã khi thử lại sau TIMEOUT/NETWORK_ERROR thì không bị ghi trùng câu hỏi
export async function getReply({ message, sessionId, requestId }) {
  if (!USE_MOCK) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), CHAT_TIMEOUT_MS);
    try {
      let res;
      try {
        res = await fetch(`${API_URL}/api/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message, session_id: sessionId, client_request_id: requestId }),
          signal: controller.signal,
        });
      } catch {
        throw new ChatError(controller.signal.aborted ? "TIMEOUT" : "NETWORK_ERROR");
      }
      if (!res.ok) throw new ChatError("HTTP_" + res.status);
      // Đọc body cũng nằm trong thời gian chờ: bị hủy giữa chừng vẫn là TIMEOUT
      return await res.json().catch(() => {
        throw new ChatError(controller.signal.aborted ? "TIMEOUT" : "HTTP_" + res.status);
      });
    } finally {
      clearTimeout(timer);
    }
  }
  await new Promise((r) => setTimeout(r, 1400));
  return mockReply(message);
}

// DELETE /api/chat/{session_id} (docs/api.md, mục 3.2.1): xóa cuộc trò chuyện trên máy chủ. Lỗi thì ném ngoại lệ.
export async function deleteChat(sessionId) {
  if (USE_MOCK) return;
  const res = await fetch(`${API_URL}/api/chat/${encodeURIComponent(sessionId)}`, {
    method: "DELETE", signal: AbortSignal.timeout(CHAT_TIMEOUT_MS),
  });
  if (!res.ok) throw new Error("HTTP " + res.status);
}

// GET /api/banks (docs/api.md, mục 3.4) -> { banks[], updated_at, is_sample }
export async function getBanks() {
  if (!USE_MOCK) return request("/api/banks");
  const { default: data } = await import("../../../data/banks_sample.json");
  await delay(300);
  return { banks: data.banks, updated_at: data.updated_at, is_sample: true };
}

// POST /api/estimate (docs/api.md, mục 3.3)
// params: { amount, years, rate, method, promo_rate?, promo_duration_months?, grace_period_months?,
//           property_value?, monthly_income?, existing_monthly_debt?, max_ltv_percent?, max_dti_percent?,
//           prepay_amount?, prepay_fee_percent? }
// Có property_value thì response có ltv_percent; gửi cả property_value và monthly_income thì có max_loan
// (hạn mức vay tối đa); gửi cả prepay_amount và prepay_fee_percent thì có prepay. Không gửi thì null.
// Luôn có max_monthly_payment, max_payment_month (tháng trả cao nhất, bug #81); có grace_period_months > 0
// thì có grace_monthly_payment, after_grace_monthly_payment (issue #87), không thì null.
export async function estimateLoan(params) {
  const body = { method: "annuity", promo_rate: null, promo_duration_months: 0, ...params };
  if (!USE_MOCK) {
    return request("/api/estimate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  }
  await delay(500);
  return mockEstimate(body);
}

// POST /api/banks/rank (docs/api.md, mục 3.5)
// params: { amount, years, method?, grace_period_months?, prepay_month?, property_value?, base_rate?, assumed_floating_rate? }
// -> { ranked[], excluded[], assumptions, updated_at, is_sample }. Dữ liệu ngân hàng chưa có lãi thả nổi,
// nên phải gửi assumed_floating_rate, nếu không cả 8 ngân hàng nằm trong excluded.
export async function rankBanks(params) {
  const body = { method: "annuity", ...params };
  if (!USE_MOCK) {
    return request("/api/banks/rank", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  }
  // Mock không chép thuật toán xếp hạng sang JS: trả kết quả thật đã lưu (1,5 tỷ, 20 năm, lãi giả định 10%)
  const { default: sample } = await import("./mock/rank_sample.json");
  await delay(500);
  const { _ghi_chu, ...result } = sample;
  return result;
}

// ---- Dữ liệu mẫu (chỉ dùng khi VITE_USE_MOCK=true) ----
// Giống backend/app/main.py: cùng trường trả về, cùng câu báo lỗi
function mockEstimate(body) {
  const { amount, years, rate, method, promo_rate, promo_duration_months, grace_period_months = 0 } = body;
  if (!Number.isInteger(years) || years < 1 || years > 35) throw new ApiError("Thời hạn vay phải từ 1 đến 35 năm");
  let rows;
  let limit = null;
  let prepay = null;
  try {
    rows = schedule(amount, years * 12, rate, method, promo_rate, promo_duration_months, grace_period_months);
    limit = mockMaxLoan(body);
    prepay = mockPrepay(body);
  } catch (e) {
    throw new ApiError(e.message);
  }
  const highest = rows.reduce((a, r) => (r.payment > a.payment ? r : a)); // bằng nhau giữ tháng sớm nhất
  return {
    amount, years, rate, method, promo_rate, promo_duration_months, grace_period_months,
    monthly_payment: rows[0].payment,
    max_monthly_payment: highest.payment,
    max_payment_month: highest.month,
    grace_monthly_payment: grace_period_months ? rows[0].payment : null,
    after_grace_monthly_payment: grace_period_months ? rows[grace_period_months].payment : null,
    total_interest: rows.reduce((t, r) => t + r.interest, 0),
    max_loan: limit,
    ltv_percent: mockLtvPercent(body),
    prepay,
    updated_at: DATA_UPDATED,
  };
}

// _ltv_percent() trong main.py: ltv() trả tỷ lệ (0,5 = 50%) nên nhân 100, làm tròn 2 chữ số
function mockLtvPercent(body) {
  if (body.property_value == null) return null;
  return Math.round(ltv(body.amount, body.property_value) * 100 * 100) / 100;
}

// _prepay() trong main.py: cần cả hai trường, số trả trước không lớn hơn số vay
function mockPrepay(body) {
  const { prepay_amount: prepaid = null, prepay_fee_percent: percent = null } = body;
  if (prepaid == null && percent == null) return null;
  if (prepaid == null || percent == null) throw new RangeError("Cần nhập cả số tiền trả trước và tỷ lệ phí trả trước hạn");
  if (prepaid > body.amount) throw new RangeError("Số tiền trả trước không được lớn hơn số tiền vay");
  return { amount: prepaid, fee_percent: percent, fee: prepayFee(prepaid, percent) };
}

// _max_loan() trong main.py: chỉ có giá trị nhà thì không báo lỗi (vẫn có ltv_percent), max_loan = null
function mockMaxLoan(body) {
  const { property_value: value = null, monthly_income: income = null } = body;
  if (income == null) return null;
  if (value == null) throw new RangeError("Cần nhập cả giá trị nhà và thu nhập hằng tháng để tính hạn mức vay tối đa");
  const ltv = body.max_ltv_percent ?? 80;
  const dti = body.max_dti_percent ?? 50;
  const result = maxLoan(value, income, body.years * 12, body.rate, body.method, body.promo_rate,
    body.promo_duration_months, body.grace_period_months ?? 0, body.existing_monthly_debt ?? 0, ltv, dti / 100);
  return { ...result, max_ltv_percent: ltv, max_dti_percent: dti };
}

function parseLoan(text) {
  const m = text.match(/(\d+(?:[.,]\d+)?)\s*(tỷ|tỉ|triệu|tr)(?![\p{L}])/iu);
  const y = text.match(/(\d+)\s*năm/i);
  if (!m || !y) return null;
  const num = parseFloat(m[1].replace(",", "."));
  const amount = /^tr/i.test(m[2]) ? num * 1e6 : num * 1e9;
  return { amount: Math.round(amount), years: parseInt(y[1], 10), rate: 8.5 };
}

const RULES = [
  [/quy trình|các bước|thủ tục|tìm hiểu/i, "Quy trình vay mua nhà gồm 5 giai đoạn:\n1. Chuẩn bị hồ sơ vay vốn\n2. Thẩm định tín dụng và định giá tài sản bảo đảm\n3. Phê duyệt và thông báo kết quả\n4. Ký hợp đồng, đăng ký bảo đảm và giải ngân\n5. Trả nợ định kỳ hoặc tất toán trước hạn"],
  [/điều kiện/i, "Để được xét duyệt, bạn thường cần: đủ độ tuổi theo sản phẩm, mục đích vay hợp pháp, chứng minh được nguồn thu nhập trả nợ và có tài sản bảo đảm nếu sản phẩm yêu cầu. Chỉ có CCCD là chưa đủ để được duyệt."],
  [/hồ sơ/i, "Hồ sơ thường gồm giấy tờ nhân thân, giấy tờ chứng minh thu nhập, hồ sơ pháp lý của nhà hoặc tài sản và phương án vay. Mỗi ngân hàng có thể yêu cầu thêm tùy sản phẩm."],
  [/thả nổi|ưu đãi|lãi suất/i, "Lãi suất thường có giai đoạn ưu đãi cố định, sau đó chuyển sang thả nổi theo lãi suất tham chiếu cộng biên độ. Hết ưu đãi, số tiền trả hàng tháng có thể tăng, nên hãy hỏi kỹ ngân hàng về biên độ và kỳ điều chỉnh."],
  [/trả nợ trước hạn|tất toán/i, "Nhiều ngân hàng thu phí trả nợ trước hạn theo tỷ lệ phần trăm số tiền tất toán, thường giảm dần theo số năm đã vay. Mức phí cụ thể do từng ngân hàng quy định."],
  [/bảo hiểm/i, "Bảo hiểm khoản vay là sản phẩm đi kèm, có thể bắt buộc hoặc tùy chọn tùy ngân hàng. Bạn nên hỏi rõ phạm vi bảo hiểm và mức phí trước khi ký."],
  [/so sánh|ngân hàng/i, "Tính năng so sánh và gợi ý ngân hàng đang được phát triển. Dữ liệu lãi suất, ưu đãi và hạn mức sẽ kèm ngày cập nhật."],
];

// Mock tư vấn (issue #115): trả kết quả thật đã lưu của /api/advise (mock/advice_sample.json, ví dụ mục 3.6),
// không chép công thức sang JS. Câu chưa nói thu nhập thì bỏ các phần cần thu nhập (để null/rỗng như server
// làm khi thiếu monthly_income) để thẻ hiện "Chưa đủ thông tin" và chip "Còn thiếu"; không tính số mới.
async function mockAdvice(message) {
  const { default: sample } = await import("./mock/advice_sample.json");
  const advice = structuredClone(sample);
  if (/thu nhập/i.test(message)) {
    const { input, rate_scenarios: [base], residual_monthly: residual } = advice;
    const reply = `Với thu nhập ${shortVnd(input.monthly_income)} và chi tiêu ${shortVnd(input.monthly_expenses)} mỗi tháng, `
      + `khoản vay ${shortVnd(input.amount)} trong ${input.years} năm đang ở mức rủi ro cao: tiền trả chiếm `
      + `${String(base.dti_percent).replace(".", ",")}% thu nhập và mỗi tháng thiếu ${vnd(-residual)}. `
      + "Xem chi tiết và phương án nhẹ hơn ở thẻ bên trên.";
    return { reply, updated_at: advice.updated_at, advice };
  }
  advice.rating = "chua_du_thong_tin";
  advice.reasons = [];
  advice.rate_scenarios = advice.rate_scenarios.map((s) => ({ ...s, dti_percent: null }));
  advice.income_scenarios = [];
  advice.residual_monthly = null;
  advice.emergency_fund = { ...advice.emergency_fund, amount: null };
  advice.alternatives = advice.alternatives
    .filter((a) => a.code === "keo_dai_thoi_han" || a.code === "tra_goc_deu")
    .map((a) => ({ ...a, dti_percent: null }));
  advice.missing_fields = ["monthly_income", "monthly_expenses", "dependents"];
  advice.profile = { amount: advice.profile.amount, years: advice.profile.years };
  const reply = `Mình cần biết thu nhập hằng tháng để đánh giá khoản vay ${shortVnd(advice.input.amount)} trong `
    + `${advice.input.years} năm có vừa sức không. Bạn cho mình biết thu nhập và chi tiêu hằng tháng nhé.`;
  return { reply, updated_at: advice.updated_at, advice };
}

function mockReply(message) {
  if (/lời khuyên|có nên vay|thu nhập hằng tháng của tôi/i.test(message)) return mockAdvice(message);
  const loan = parseLoan(message);
  if (loan) {
    const t = loan.amount >= 1e9 ? `${loan.amount / 1e9} tỷ`.replace(".", ",") : `${loan.amount / 1e6} triệu`;
    const reply = `Với khoản vay ${t} đồng trong ${loan.years} năm, bạn có thể tham khảo ước tính bên dưới.`;
    try {
      return { reply, updated_at: DATA_UPDATED, estimate: mockEstimate(loan) };
    } catch (e) {
      return { reply: e.message + ".", updated_at: DATA_UPDATED };
    }
  }
  if (/tính|ước tính|trả hàng tháng|mỗi tháng/i.test(message)) {
    return { reply: "Bạn cho mình biết số tiền muốn vay và thời hạn vay nhé, ví dụ: \"Mình cần vay 1,5 tỷ trong 20 năm\".", updated_at: DATA_UPDATED };
  }
  const hit = RULES.find(([re]) => re.test(message));
  return {
    reply: hit ? hit[1] : "Mình chưa có câu trả lời mẫu cho câu hỏi này. Bạn thử hỏi về quy trình vay, điều kiện vay hoặc nhờ mình tính khoản vay.",
    updated_at: DATA_UPDATED,
  };
}
