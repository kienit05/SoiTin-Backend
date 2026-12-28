# SoiTin Backend

Kho giao diện đi kèm là [SoiTin-Frontend](https://github.com/kienit05/SoiTin-Frontend). Hai ứng dụng trao đổi qua HTTP và có thể chạy trên hai máy khác nhau.

API FastAPI phục vụ tách câu, kiểm chứng và nhận phản hồi. Bản `scaffold` chạy được độc lập với giao diện và PostgreSQL. API kiểm chứng hiện luôn trả `INSUFFICIENT` vì chưa có kho bằng chứng và mô hình phân loại.

## Chạy bằng Python 3.10 trở lên

Mở terminal trong thư mục chứa tệp này. Tạo môi trường riêng bằng `python -m venv .venv`, sau đó kích hoạt bằng `.\.venv\Scripts\Activate.ps1` trên PowerShell hoặc `source .venv/bin/activate` trên macOS và Linux.

```sh
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Mở [Swagger UI](http://127.0.0.1:8000/docs) để gọi API hoặc xem [trạng thái dịch vụ](http://127.0.0.1:8000/health/live).

## Cấu hình

Khi cần thay đổi mặc định, sao chép `.env.example` thành `.env`. Đặt `CORS_ORIGINS` theo địa chỉ trang web mà người dùng mở, gồm giao thức, tên miền và cổng nếu có. Phân cách nhiều địa chỉ bằng dấu phẩy, không thêm đường dẫn hoặc dấu gạch chéo cuối.

```dotenv
CORS_ORIGINS=http://127.0.0.1:3000,http://localhost:3000
```

Khởi động lại API sau khi sửa cấu hình.

## Chạy bằng Docker

Chạy `docker compose up --build` tại thư mục gốc của kho để khởi động API cùng PostgreSQL và pgvector. Nếu chỉ cần API ở chế độ scaffold, dùng hai lệnh sau.

```sh
docker build -t soitin-backend .
docker run --rm -p 8000:8000 soitin-backend
```

Nếu đã tạo `.env`, thêm `--env-file .env` trước tên image trong lệnh `docker run`.

## Phát triển

| Thư mục | Vai trò |
|---|---|
| `app/api/` | Khai báo đường dẫn HTTP và cấu trúc dữ liệu Pydantic |
| `app/services/` | Xử lý yêu cầu tách câu, kiểm chứng và phản hồi |
| `app/policy/` | Tách câu tiếng Việt, định nghĩa nhãn và tổng hợp nguồn độc lập |
| `app/core/` | Đọc cấu hình môi trường và giới hạn đầu vào |

Khi thay đổi dữ liệu gửi hoặc nhận, cập nhật [schemas.py](app/api/schemas.py). FastAPI công bố đặc tả cho phía giao diện qua [OpenAPI](http://127.0.0.1:8000/openapi.json).

Cài `requirements-dev.txt` để dùng pytest và Ruff. Xem [tài liệu kỹ thuật](docs/README.md) để tra cứu các nhãn kết quả và lộ trình.
