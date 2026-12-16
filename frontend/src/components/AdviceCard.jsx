import { fmtDate, shortVnd, vnd } from "../lib/loan.js";

// Thẻ tư vấn (issue #115): hiện kết quả POST /api/advise mà /api/chat gửi kèm (docs/api.md mục 3.2, 3.6).
// Mọi số hiện đúng như server gửi, giao diện không tự tính. Trường nào null hoặc thiếu thì ẩn phần đó.

const RATING = {
  an_toan: { label: "An toàn", className: "bg-[#e3f5e8] text-[#1d6b3a] border-[#b9e2c5]" },
  can_can_nhac: { label: "Cần cân nhắc", className: "bg-[#fdf3dc] text-[#7a5300] border-[#f0d9a0]" },
  rui_ro_cao: { label: "Rủi ro cao", className: "bg-[#fdecea] text-[#a3302b] border-[#f1c9c6]" },
  chua_du_thong_tin: { label: "Chưa đủ thông tin", className: "bg-soft text-ink border-line" },
};

const SCENARIO = {
  co_so: "Lãi giả định",
  lai_tang_2: "Lãi tăng 2%",
  lai_tang_4: "Lãi tăng 4%",
  thu_nhap_giam_20: "Thu nhập giảm 20%",
  thu_nhap_giam_30: "Thu nhập giảm 30%",
};

// Mã trong missing_fields -> nhãn chip và câu điền sẵn vào ô chat
export const MISSING = {
  monthly_income: ["Thu nhập hằng tháng", "Thu nhập hằng tháng của tôi là "],
  monthly_expenses: ["Chi tiêu hằng tháng", "Chi tiêu hằng tháng của tôi khoảng "],
  dependents: ["Số người phụ thuộc", "Số người phụ thuộc của tôi là "],
  property_value: ["Giá nhà", "Giá căn nhà tôi định mua là "],
  own_capital: ["Vốn tự có", "Vốn tự có của tôi là "],
  age: ["Tuổi", "Năm nay tôi "],
  income_type: ["Loại thu nhập", "Thu nhập của tôi là "],
  existing_monthly_debt: ["Nợ khác đang trả", "Mỗi tháng tôi đang trả nợ khác "],
};

const ASSUMPTION = {
  lai_gia_dinh: (v) => `lãi giả định ${pct(v)}/năm`,
  nguong_dti_an_toan: (v) => `trả nợ / thu nhập an toàn đến ${pct(v)}`,
  nguong_dti_toi_da: (v) => `tối đa ${pct(v)}`,
  nguong_ltv_toi_da: (v) => `vay tối đa ${pct(v)} giá nhà`,
  tien_con_lai_toi_thieu: (v) => `tiền còn lại tối thiểu ${vnd(v)}/tháng`,
  so_thang_du_phong: (v) => `dự phòng ${v} tháng`,
};

const pct = (v) => `${String(v).replace(".", ",")}%`;
// Số âm dùng dấu trừ "−" cho dễ đọc: -950729 -> "−950.729 đ"
const signedVnd = (n) => (n < 0 ? `−${vnd(-n)}` : vnd(n));
const num = (v) => typeof v === "number" && Number.isFinite(v);

function alternativeText(a) {
  switch (a.code) {
    case "keo_dai_thoi_han":
      return num(a.monthly_payment) && `Kéo dài lên ${a.years} năm: ${vnd(a.monthly_payment)}/tháng`;
    case "tra_goc_deu":
      return num(a.monthly_payment) && `Trả gốc đều: tháng cao nhất ${vnd(a.monthly_payment)}`;
    case "giam_khoan_vay":
      return num(a.amount) && `Giảm khoản vay còn ${shortVnd(a.amount)}${num(a.monthly_payment) ? `: ${vnd(a.monthly_payment)}/tháng` : ""}`;
    case "them_nguoi_cung_tra":
      return num(a.extra_monthly_income) && `Thêm người cùng trả, thu nhập thêm ${vnd(a.extra_monthly_income)}/tháng`;
    default:
      return null;
  }
}

function Section({ title, children }) {
  return (
    <section className="flex flex-col gap-2">
      <h4 className="text-[13px] font-medium text-muted">{title}</h4>
      {children}
    </section>
  );
}

function Table({ head, rows }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-[13px] sm:text-sm">
        <thead>
          <tr>{head.map((h, i) => <th key={h} scope="col" className={`border-b border-line px-1.5 py-1.5 align-bottom font-medium text-muted sm:px-2 ${i ? "text-right" : "text-left"}`}>{h}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r[0]}>{r.map((c, i) => <td key={i} className={`border-b border-line/60 px-1.5 py-1.5 sm:px-2 ${i ? "whitespace-nowrap text-right" : ""}`}>{c}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function AdviceCard({ advice, onFill }) {
  if (!advice || typeof advice !== "object") return null;
  const rating = RATING[advice.rating];
  const rates = Array.isArray(advice.rate_scenarios) ? advice.rate_scenarios : [];
  const incomes = Array.isArray(advice.income_scenarios) ? advice.income_scenarios : [];
  const options = Array.isArray(advice.alternatives) ? advice.alternatives : [];
  // Gốc trả đều giảm tổng lãi nhưng tháng đầu cao hơn, nên không nằm trong nhóm phương án nhẹ hơn
  const lighter = options.filter((a) => a.code !== "tra_goc_deu").map(alternativeText).filter(Boolean);
  const lessInterest = options.filter((a) => a.code === "tra_goc_deu").map(alternativeText).filter(Boolean);
  const banks = Array.isArray(advice.ranked_banks) ? advice.ranked_banks.slice(0, 3) : [];
  const missing = (Array.isArray(advice.missing_fields) ? advice.missing_fields : []).filter((f) => MISSING[f]);
  const assumptions = (Array.isArray(advice.assumptions) ? advice.assumptions : [])
    .filter((a) => ASSUMPTION[a.code] && a.value != null).map((a) => ASSUMPTION[a.code](a.value));

  return (
    <div className="flex flex-col gap-5 rounded-[18px] border border-line bg-white p-4 sm:p-6">
      <div className="flex flex-wrap items-center gap-3">
        <p className="text-[13px] text-muted">Đánh giá khoản vay</p>
        {rating && (
          <span className={`rounded-full border px-3 py-1 text-sm font-medium ${rating.className}`}>{rating.label}</span>
        )}
      </div>

      {num(advice.residual_monthly) && (
        <p className="flex flex-wrap items-end gap-x-2.5">
          <span className="text-[13px] text-muted">Tiền còn lại mỗi tháng</span>
          <span className={`text-[28px] font-light leading-none ${advice.residual_monthly < 0 ? "text-[#a3302b]" : ""}`}>{signedVnd(advice.residual_monthly)}</span>
          {num(advice.min_residual) && <span className="text-[13px] text-muted">(tối thiểu nên giữ {vnd(advice.min_residual)})</span>}
        </p>
      )}

      {rates.length > 0 && (
        <Section title="Khi lãi suất thay đổi">
          <Table head={["Lãi", "Trả tháng cao nhất", "Trả nợ / thu nhập"]} rows={rates.map((s) => [
            `${SCENARIO[s.code] ?? s.code}${num(s.rate) ? ` (${pct(s.rate)})` : ""}`,
            num(s.max_payment) ? vnd(s.max_payment) : "—",
            num(s.dti_percent) ? pct(s.dti_percent) : "—",
          ])} />
        </Section>
      )}

      {incomes.length > 0 && (
        <Section title="Khi thu nhập giảm">
          <Table head={["Thu nhập", "Trả nợ / thu nhập", "Tiền còn lại"]} rows={incomes.map((s) => [
            `${SCENARIO[s.code] ?? s.code}${num(s.monthly_income) ? ` (${vnd(s.monthly_income)})` : ""}`,
            num(s.dti_percent) ? pct(s.dti_percent) : "—",
            num(s.residual) ? signedVnd(s.residual) : "—",
          ])} />
        </Section>
      )}

      {lighter.length > 0 && (
        <Section title="Phương án nhẹ hơn">
          <ul className="list-disc space-y-1 pl-5 text-sm">{lighter.map((t) => <li key={t}>{t}</li>)}</ul>
        </Section>
      )}

      {lessInterest.length > 0 && (
        <Section title="Phương án giảm tổng lãi (tháng đầu cao hơn)">
          <ul className="list-disc space-y-1 pl-5 text-sm">{lessInterest.map((t) => <li key={t}>{t}</li>)}</ul>
        </Section>
      )}

      {banks.length > 0 && (
        <Section title="Ngân hàng phù hợp">
          <ul className="flex flex-col gap-2">
            {banks.map((b) => (
              <li key={b.id} className="flex flex-wrap items-baseline justify-between gap-x-3 rounded-xl bg-mint px-3.5 py-2.5 text-sm">
                <span className="font-medium">{b.short_name ?? b.id}</span>
                {num(b.first_payment) && (
                  <span className="text-muted">
                    Trả tháng đầu <span className="font-medium text-ink">{vnd(b.first_payment)}</span>
                    {b.floating_rate_assumed && " (lãi giả định)"}
                  </span>
                )}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {missing.length > 0 && (
        <Section title="Còn thiếu (bấm để điền)">
          <div className="flex flex-wrap gap-2">
            {missing.map((f) => (
              <button key={f} type="button" onClick={() => onFill?.(MISSING[f][1])}
                className="rounded-full border border-line bg-white px-3.5 py-1.5 text-sm max-sm:min-h-11 hover:border-brand focus-visible:outline-2 focus-visible:outline-brand">
                {MISSING[f][0]}
              </button>
            ))}
          </div>
        </Section>
      )}

      <p className="text-xs leading-relaxed text-muted">
        {assumptions.length > 0 && `Giả định: ${assumptions.join("; ")}. `}
        Kết quả chỉ để tham khảo, không phải quyết định cho vay; vui lòng xác nhận trực tiếp với ngân hàng.
        {typeof advice.updated_at === "string" && advice.updated_at && ` Dữ liệu cập nhật ${fmtDate(advice.updated_at)}.`}
      </p>
    </div>
  );
}
