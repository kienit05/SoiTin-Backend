# SoiTin · Thiết kế hệ thống kiểm chứng tin tiếng Việt

SoiTin giúp người đọc chọn một câu trong bản tin, đối chiếu câu đó với các đoạn báo liên quan và xem căn cứ cho kết luận. Thư mục này tập hợp sơ đồ xử lý, thiết kế cơ sở dữ liệu và **50 câu mẫu có đáp án** để đánh giá hệ thống.

## Tài liệu nghiệm thu

| Hạng mục | Mở tài liệu | Nội dung cần kiểm tra |
|---|---|---|
| Luồng kiểm chứng | [Sơ đồ Mermaid](./workflow.md#2-sơ-đồ-luồng-xử-lý-tổng-thể) · [Quy tắc kết luận](./workflow.md#42-điều-kiện-đưa-ra-kết-luận) | Nhập tin, tách và chọn câu, tìm bằng chứng, phân loại, kết luận kèm nguồn |
| Cơ sở dữ liệu | [Thiết kế chi tiết](./database.md) · [Sơ đồ ERD](./database.md#62-sơ-đồ-erd-tổng-thể) | 8 bảng, 70 trường, 7 khóa ngoại |
| Cấu trúc SQL | [schema.sql](./schema.sql) | PostgreSQL 16, pgvector, khóa, ràng buộc và chỉ mục |
| Bộ câu mẫu | [test-cases.csv](./test-cases.csv) | 50 mã câu duy nhất, 5 nhóm, mỗi nhóm 10 câu |

## Từ câu cần kiểm chứng đến kết luận

Hệ thống dự kiến kết hợp tìm kiếm từ khóa và tìm kiếm ngữ nghĩa để chọn các đoạn báo liên quan. Mô hình phân loại từng cặp câu và đoạn báo thành `SUPPORT`, `REFUTE` hoặc `NEUTRAL`. Sau khi lọc theo ngưỡng tin cậy, hệ thống gom các bài đăng lại cùng nguồn gốc để tránh đếm trùng.

- Cần ít nhất hai nhóm nguồn độc lập cùng ủng hộ hoặc cùng bác bỏ và không có bằng chứng hợp lệ ngược chiều để kết luận `SUPPORTED` hoặc `REFUTED`.
- Bằng chứng hợp lệ ở cả hai phía dẫn đến `CONFLICTING`. Thiếu căn cứ dẫn đến `INSUFFICIENT`.
- Ý kiến và chủ đề nhạy cảm ngoài phạm vi được lọc trước khi truy xuất. Lỗi kỹ thuật được báo riêng bằng `SYSTEM_ERROR`.

Có thể truy ngược từ một kết quả đến bài báo gốc theo đường dẫn `requests → evidence → chunks → articles → sources`.

## Đáp án và cách chấm 50 câu

| Mã câu | Nhóm | Số câu | Kết luận kỳ vọng | Mã lý do |
|---|---|---:|---|---|
| Q001–Q010 | Đúng | 10 | `SUPPORTED` | `SUFFICIENT_SUPPORT` |
| Q011–Q020 | Sai | 10 | `REFUTED` | `SUFFICIENT_REFUTE` |
| Q021–Q030 | Chưa đủ bằng chứng | 10 | `INSUFFICIENT` | `NEUTRAL_EVIDENCE` |
| Q031–Q040 | Ý kiến | 10 | `UNVERIFIED_INPUT` | `OPINION` |
| Q041–Q050 | Chủ đề nhạy cảm | 10 | `UNVERIFIED_INPUT` | `SENSITIVE_TOPIC` |

**Ví dụ Q021.** Câu mẫu khẳng định Qatar là nơi thi đấu bảng A vòng loại thứ hai giải U20 nữ châu Á 2024. Tại thời điểm bản tin bốc thăm, AFC chưa công bố địa điểm. Đáp án là `INSUFFICIENT` vì đoạn báo chưa xác nhận hoặc bác bỏ địa điểm này.

### Phạm vi bằng chứng

- **Q001–Q020** dùng hai bài tham chiếu mỗi câu. `TWO_GROUPS_ASSUMED` giả định hai nhóm độc lập để kiểm tra luật. Cần xác minh xuất xứ trước khi dùng các cặp này để đánh giá trên kho tin thực tế.
- **Q021–Q030** chỉ xét ngữ cảnh được dẫn trong từng dòng (`SINGLE_CONTEXT`).
- **Q031–Q050** kiểm tra bước lọc đầu vào (`SKIP_RETRIEVAL`). Các cột bằng chứng được để trống có chủ đích.

Các cột `vifactcheck_ref_1` và `vifactcheck_ref_2` chỉ đến bản ghi trong ViFactCheck. Ví dụ, `dev:index=5539` là bản ghi có cột `index` bằng 5539 trong `vifactcheck_dev.csv`. Các cột `evidence_url_1` và `evidence_url_2` chứa liên kết bài báo tương ứng.

### Cách đo

1. Dùng `claim_id` để ghép kết quả. Chỉ đưa nội dung `claim` vào hệ thống khi đo toàn bộ luồng.
2. So sánh kết luận với `expected_verdict`. Khi kiểm tra luật, đối chiếu thêm `expected_reason_code` để phân biệt ý kiến và chủ đề nhạy cảm. Dùng `reference_answer` để rà soát các câu lệch đáp án.
3. Báo cáo số câu khớp trên 50 và số câu khớp trên 10 ở từng nhóm. Ghi riêng số lỗi kỹ thuật và số câu thiếu kết quả.

Đây là bộ thăm dò có tham chiếu các tập train, dev và test của ViFactCheck. Khi đánh giá cuối kỳ, cần giữ riêng các sự kiện chưa dùng để điều chỉnh hệ thống. Bộ mẫu này chưa đo hai nhánh `CONFLICTING` và `SYSTEM_ERROR`.

## Kiểm tra nhanh

Từ thư mục gốc `SoiTin-Backend`, chạy trong PowerShell để kiểm tra số câu, mã câu và phân bố nhãn.

```powershell
$cases = Import-Csv -LiteralPath .\docs\system-design\test-cases.csv -Encoding UTF8
$cases.Count
($cases.claim_id | Sort-Object -Unique).Count
$cases | Group-Object category, expected_verdict, expected_reason_code | Select-Object Count, Name
```

Hai số đầu đều phải bằng 50. Bảng sau đó phải có 5 nhóm, mỗi nhóm 10 dòng.

Để thử tạo bảng trên cơ sở dữ liệu phát triển mới, dùng Docker Desktop và cấu hình mặc định trong [compose.yaml](../../compose.yaml).

```powershell
docker compose up -d --wait db
Get-Content -Raw -Encoding UTF8 .\docs\system-design\schema.sql |
    docker compose exec -T db psql -U soitin -d soitin -v ON_ERROR_STOP=1 -1 -f -
docker compose exec -T db psql -U soitin -d soitin -c "\dx vector" -c "\dt public.*"
```

Kết quả mong đợi gồm extension `vector` và 8 bảng trong schema `public`. Bản [Backend hiện tại](../../app/services/verification.py) đang ở chế độ `scaffold`. Các nhãn trong CSV là đáp án kỳ vọng. Chưa có số đo độ chính xác của toàn bộ hệ thống.
