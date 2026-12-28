# Tài liệu kỹ thuật SoiTin

Thư mục này lưu tài liệu kiến trúc, báo cáo khả thi dữ liệu, source register và kết quả benchmark theo từng giai đoạn.

## Tập nhãn chính thức

| Nhãn | Ý nghĩa |
|---|---|
| `SUPPORTED` | Có bằng chứng từ ít nhất 2 nhóm nguồn độc lập ủng hộ |
| `REFUTED` | Có bằng chứng từ ít nhất 2 nhóm nguồn độc lập bác bỏ |
| `CONFLICTING` | Có bằng chứng đáng chú ý ở cả hai phía |
| `INSUFFICIENT` | Chưa đủ bằng chứng độc lập (không đồng nghĩa với claim sai) |
| `UNVERIFIED_INPUT` | Ý kiến, dự đoán, câu hỏi hoặc chủ đề ngoài phạm vi |
| `SYSTEM_ERROR` | Lỗi kỹ thuật khi xử lý yêu cầu |

## Lộ trình giai đoạn

- **G0:** Chốt đề tài, phạm vi MVP và tiêu chí nghiệm thu
- **G1 (hiện tại — `v0.1.0-scaffold`):** Khởi tạo repository, môi trường, API health và khung ứng dụng chạy được
- **G2:** Kiểm tra khả thi dữ liệu (audit ViFactCheck, chọn nguồn RSS)
- **G3:** Cơ sở dữ liệu PostgreSQL + pgvector và migration Alembic
- **G4:** Pipeline thu thập RSS, làm sạch, khử trùng và chia đoạn
- **G5–G6:** Embedding, chỉ mục FTS/vector và benchmark hybrid retrieval (RRF)
- **G7:** Mô hình phân loại claim–evidence và baseline
- **G8–G9:** Hoàn thiện backend policy và giao diện web
- **G10–G12:** Kiểm thử end-to-end, đóng gói Docker/CI, demo và báo cáo
