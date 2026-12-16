// Cấu hình chung. Đổi qua file .env (xem .env.example).
// `npm run dev:backend` (Vite mode "backend") luôn gọi backend thật, không cần sửa .env.
export const USE_MOCK = import.meta.env.MODE !== "backend" && import.meta.env.VITE_USE_MOCK !== "false";
export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
export const DATA_UPDATED = "2026-10-31"; // ngày cập nhật dữ liệu mặc định
// Hủy /api/chat sau 120 giây. Backend tự dừng ở 110 giây (AI_TOTAL_BUDGET trong main.py) và trả lỗi 502,
// nên giữ số này lớn hơn 110 giây để khách thấy thông báo của máy chủ
export const CHAT_TIMEOUT_MS = 120_000;
export const FEATURES = { attach: false }; // bật khi backend hỗ trợ tải tài liệu

export const ADVICE_SUGGESTION = "Mình muốn vay 3 tỷ trong 20 năm, cho mình lời khuyên";

export const SUGGESTIONS = [
  { icon: "chat", text: ADVICE_SUGGESTION, wide: true }, // luồng tư vấn (issue #115), chiếm 2 cột
  { icon: "house", text: "Tôi muốn tìm hiểu vay mua nhà" },
  { icon: "calc", text: "Tính khoản vay cho tôi", form: true }, // mở form nhập thông tin thay vì gửi tin nhắn
  { icon: "bars", text: "So sánh lãi suất ngân hàng" },
  { icon: "help", text: "Điều kiện để được vay là gì?" },
];
