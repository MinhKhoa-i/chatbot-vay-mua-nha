# chatbot-vay-mua-nha

Chatbot tư vấn vay mua nhà (đồ án nhóm, IUH). Người dùng hỏi về thủ tục, điều kiện vay, lãi suất và ước tính số tiền phải trả mỗi tháng; câu trả lời dựa trên tài liệu có nguồn, số liệu do công cụ tính toán của backend tính, chỉ mang tính tham khảo.

| Thành phần | Thư mục | Cổng |
|---|---|---|
| Giao diện (React + Vite) | `frontend/` | 5173 |
| Backend (FastAPI): chat, tính khoản vay, dữ liệu ngân hàng | `backend/` | 8000 |
| Dịch vụ AI (FastAPI, LLM + RAG) | `ai_service/` | 8001 |
| Database (PostgreSQL + pgvector, Docker) | `ai_service/docker-compose.yaml` | 5433 |

Hợp đồng API giữa các phần: `docs/api.md`.

## Chạy demo

### Cần cài sẵn
- **Docker Desktop**
- **Python 3.12** và **[uv](https://docs.astral.sh/uv/)**
- **Node.js**
- **Git Bash** (Windows) để chạy script
- Có **Internet**: LLM và embedding được gọi qua mạng

### Cài đặt lần đầu (mỗi máy một lần)
1. Tạo file cấu hình cho dịch vụ AI:
   ```bash
   cp ai_service/.env.example ai_service/.env
   ```
   Điền các giá trị trong `ai_service/.env`: mật khẩu PostgreSQL và `DATABASE_URL`, `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `EMBEDDING_BASE_URL`, `EMBEDDING_MODEL`, `DATA_ENCRYPTION_KEY_BASE64`. Xin trưởng nhóm các giá trị này. **Không commit file `.env`** (repo công khai).
2. Tạo khóa quản trị, dùng khi nạp tài liệu vào kho tri thức, rồi điền vào `ADMIN_API_KEY` trong `ai_service/.env`. Mỗi máy tự tạo một khóa:
   ```bash
   uv run --no-project --python 3.12 python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
3. Nạp kho tri thức khi database còn trống. Lúc nạp, dịch vụ AI và đúng một worker phải đang chạy.
   - Cửa sổ thứ nhất, từ thư mục gốc repo: chạy `bash scripts/chay-demo.sh` và chờ dòng "Demo đã chạy". Script đã lo database, migration và dịch vụ AI.
   - Cửa sổ thứ hai, cũng từ thư mục gốc repo:
     ```bash
     cd ai_service
     mkdir -p data/snapshots
     docker compose up -d --build worker
     uv run --python 3.12 python scripts/ingest_faq.py --reviewed-by "<tên người duyệt>" --wait
     uv run --python 3.12 python scripts/ingest_banks.py --reviewed-by "<tên người duyệt>" --wait
     docker compose stop worker
     ```

   `ingest_faq.py` nạp các câu hỏi trong `data/faq.json`. `ingest_banks.py` nạp 8 ngân hàng, quy trình vay và chi phí mua nhà. Cả hai tự đọc `ADMIN_API_KEY` từ `.env`. Chi tiết: mục 5 trong `ai_service/README.md`.

**Nạp lại khi dữ liệu thay đổi** (kể cả sau khi kéo code mới về): làm lại bước 3, chỉ cần chạy script ứng với tệp đã đổi.

| Tệp thay đổi | Script cần chạy lại |
|---|---|
| `data/faq.json` | `ingest_faq.py` |
| `data/banks_sample.json`, `docs/quy-trinh-vay.md`, `data/chi_phi_mua_nha.json` | `ingest_banks.py` |

### Chạy (mỗi lần demo)
Từ thư mục gốc repo:
```bash
bash scripts/chay-demo.sh
```
Script tự làm lần lượt: mở Docker Desktop nếu chưa chạy → bật database → chạy migration → bật dịch vụ AI → bật backend (đã nối dịch vụ AI) → bật giao diện ở chế độ gọi backend thật → mở trình duyệt tại http://localhost:5173. Lần đầu chạy sẽ tự `npm install` cho giao diện.

Bấm **Ctrl + C** để tắt tất cả. Tùy chọn:
- `--giu-db`: khi tắt vẫn để database chạy, lần sau khởi động nhanh hơn;
- `--khong-mo`: không tự mở trình duyệt.

Log của từng dịch vụ nằm trong `.demo-logs/`.

Demo đang chạy thì **không chạy script lần hai**: script thấy cổng 8001, 8000 hoặc 5173 đang bận sẽ báo lỗi và thoát, không đụng tới demo đang chạy. Muốn chạy lại thì bấm Ctrl + C ở cửa sổ đang chạy trước.

### Lỗi hay gặp
| Hiện tượng | Nguyên nhân và cách xử lý |
|---|---|
| Script báo cổng 8001, 8000 hoặc 5173 đang bận | Còn demo cũ hoặc chương trình khác đang chạy; tắt nó rồi chạy lại |
| Bot trả "Mình chưa có câu trả lời mẫu cho câu hỏi này..." | Giao diện đang chạy chế độ mock (`npm run dev`), không gọi backend. Dùng script này hoặc `npm run dev:backend` |
| Câu trả lời có chữ "(dữ liệu mẫu)" | Backend chạy thiếu `AI_SERVICE_URL` (script đã đặt sẵn) |
| Bản tư vấn ngắn, chỉ có số và gạch đầu dòng | Mô hình lỗi, quá giờ hoặc viết số lạ, hệ thống dùng bản dựng sẵn từ kết quả backend; tìm `MODEL_FAILED_USING_CODE_ANSWER` hoặc `ADVICE_NUMBER_MISMATCH` trong `.demo-logs/ai_service.log` |
| Thẻ lỗi "Máy chủ chưa trả lời được" (502) | Dịch vụ AI lỗi hoặc máy mất mạng; xem `.demo-logs/ai_service.log` |
| Bot trả "chưa có thông tin" cho mọi câu hỏi | Kho tri thức chưa được nạp (bước 3 của "Cài đặt lần đầu") |
| Sửa `data/banks_sample.json` mà giao diện vẫn hiện số cũ | Backend giữ dữ liệu trong bộ nhớ; tắt và chạy lại script |
| Câu trả lời trong chat dẫn số ngân hàng cũ | Kho tri thức còn bản cũ; chạy lại `ingest_banks.py` |
| Script nạp báo "Thiếu ADMIN_API_KEY" | Chưa điền `ADMIN_API_KEY` trong `ai_service/.env` (bước 2 của "Cài đặt lần đầu"), hoặc không chạy từ thư mục `ai_service/` |

### Chạy riêng từng phần (khi phát triển)
- Backend: `cd backend && pip install -r requirements.txt && AI_SERVICE_URL=http://127.0.0.1:8001 uvicorn app.main:app --reload --port 8000` (không đặt `AI_SERVICE_URL` thì `/api/chat` trả câu mẫu); test: `pip install -r requirements-dev.txt && python -m pytest`
- Dịch vụ AI: `ai_service/README.md`
- Giao diện: `cd frontend && npm run dev` (mock, không cần backend) hoặc `npm run dev:backend`
- Cài backend đúng phiên bản đã kiểm thử: `pip install -r backend/requirements.lock` (có cả pytest). Đổi `requirements.txt` thì tạo lại tệp khóa theo lệnh ghi ở đầu tệp.

### Kiểm tra tự động (CI)
`.github/workflows/ci.yml` chạy khi mở PR vào `dev`, `main` hoặc push lên hai nhánh này: kiểm tra dữ liệu và test backend, test dịch vụ AI (có PostgreSQL pgvector), build giao diện.

### Đánh giá câu trả lời
- `python scripts/run_eval.py`: chạy bộ câu hỏi trong `docs/eval-questions.md` qua `/api/chat`, chấm tay sau đó.
- `scripts/eval_retrieval.py`: đo Recall@k của bước tìm tài liệu với nhãn trong `docs/retrieval-gold.json`; kết quả ở `docs/eval-retrieval.md`.

Thông tin trong chatbot chỉ mang tính tham khảo, vui lòng xác nhận trực tiếp với ngân hàng.
