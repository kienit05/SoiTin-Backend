# Luồng hoạt động của hệ thống SoiTin

## 1. Mục tiêu

Hệ thống SoiTin hỗ trợ người dùng kiểm chứng thông tin tiếng Việt
bằng cách tìm kiếm bằng chứng từ các nguồn báo chí, phân loại
mối quan hệ giữa câu cần kiểm chứng và bằng chứng, sau đó
đưa ra kết luận kèm nguồn tham khảo.

## 2. Sơ đồ luồng xử lý tổng thể

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Người dùng nhập văn bản]

    B --> C{Văn bản hợp lệ?}
    C -->|Không| D[Thông báo lỗi]
    D --> B

    C -->|Có| E[Tách văn bản thành từng câu]

    E --> F[Người dùng chọn câu cần kiểm chứng]

    F --> G{Câu có thể kiểm chứng?}

    G -->|Không| H[Chưa thể kiểm chứng]
    G -->|Có| I[Tìm kiếm bằng chứng]

    DB[(Cơ sở dữ liệu báo chí)] --> I

    I --> J{Tìm thấy bằng chứng?}

    J -->|Không| K[Chưa đủ bằng chứng]
    J -->|Có| L[Phân loại câu và bằng chứng]

    L --> M[Tổng hợp theo nguồn độc lập]

    M --> N{Có bằng chứng trái chiều?}

    N -->|Có| O[Bằng chứng trái chiều]
    N -->|Không| P{Đủ 2 nguồn độc lập cùng phía?}

    P -->|Không| K
    P -->|Có| Q{Hướng bằng chứng}

    Q -->|Ủng hộ| R[Được hỗ trợ]
    Q -->|Bác bỏ| S[Bị bác bỏ]

    H --> T[Hiển thị kết quả và giải thích]
    K --> T
    O --> T
    R --> T
    S --> T
    I -.->|Lỗi truy xuất| V[Lỗi hệ thống]
    L -.->|Lỗi mô hình| V
    V --> T

    T --> U([Kết thúc])
```
## 3. Mô tả chi tiết các bước xử lý

### Bước 1 — Tiếp nhận và kiểm tra dữ liệu đầu vào

Người dùng nhập hoặc dán văn bản tiếng Việt cần kiểm chứng.

Hệ thống thực hiện kiểm tra:

- Văn bản không được để trống.
- Độ dài văn bản không vượt quá 2.000 ký tự.
- Loại bỏ khoảng trắng dư thừa.
- Thông báo lỗi nếu dữ liệu không hợp lệ.

### Bước 2 — Tách câu và lựa chọn thông tin cần kiểm chứng

Hệ thống sử dụng bộ tách câu tiếng Việt để chia văn bản
thành các câu riêng biệt.

Các yêu cầu xử lý:

- Nhận diện dấu kết thúc câu.
- Hạn chế tách sai các từ viết tắt và số thập phân.
- Hiển thị danh sách câu sau khi tách.
- Cho phép người dùng lựa chọn một câu cần kiểm chứng.
- Giới hạn mỗi câu tối đa 500 ký tự.

### Bước 3 — Kiểm tra khả năng kiểm chứng

Hệ thống xác định câu được lựa chọn có phù hợp với
phạm vi kiểm chứng hay không.

Các trường hợp nằm ngoài phạm vi:

- Ý kiến và cảm nhận cá nhân.
- Dự đoán về tương lai.
- Câu hỏi không chứa khẳng định cần kiểm chứng.
- Nội dung châm biếm.
- Chủ đề nhạy cảm theo phạm vi dự án, bao gồm chính trị,
  bầu cử, vụ án đang xét xử và y tế cá nhân.

Nếu câu không phù hợp, hệ thống trả về trạng thái
UNVERIFIED_INPUT kèm lý do và dừng quá trình kiểm chứng.

### Bước 4 — Truy xuất bằng chứng (Evidence Retrieval)

Hệ thống tìm kiếm các đoạn văn bản liên quan đến câu
cần kiểm chứng trong cơ sở dữ liệu báo chí.

Ba phương pháp truy xuất dự kiến được sử dụng:

| Phương pháp | Chức năng |
|---|---|
| Full-Text Search (FTS) | Tìm kiếm dựa trên từ khóa |
| Vector Search | Tìm kiếm dựa trên sự tương đồng ngữ nghĩa |
| Hybrid Search | Kết hợp kết quả tìm kiếm từ khóa và ngữ nghĩa |

Hệ thống sử dụng Reciprocal Rank Fusion (RRF) để
kết hợp thứ hạng kết quả từ hai phương pháp truy xuất.

Nếu không tìm thấy bằng chứng phù hợp, hệ thống trả về
trạng thái INSUFFICIENT.

### Bước 5 — Phân loại mối quan hệ giữa câu và bằng chứng

Hệ thống sử dụng mô hình phân loại ngôn ngữ tự nhiên
để đánh giá mối quan hệ giữa câu cần kiểm chứng (Claim)
và từng đoạn bằng chứng (Evidence).

Mỗi cặp Claim–Evidence được phân loại thành một trong
ba nhãn sau.

| Nhãn | Ý nghĩa |
|---|---|
| SUPPORT | Bằng chứng ủng hộ thông tin |
| REFUTE | Bằng chứng bác bỏ thông tin |
| NEUTRAL | Bằng chứng không đủ thông tin để xác định quan hệ |

Kết quả phân loại đi kèm điểm tin cậy (Confidence Score)
nằm trong khoảng từ 0 đến 1.

### Bước 6 — Tổng hợp và đưa ra kết luận

Hệ thống thực hiện:

- Loại bỏ các kết quả có điểm tin cậy dưới ngưỡng quy định.
- Xác định các bài viết có cùng nguồn gốc thông tin.
- Gom nhóm bằng chứng theo nguồn độc lập.
- Thống kê số nhóm nguồn ủng hộ và bác bỏ.
- Kiểm tra sự mâu thuẫn giữa các bằng chứng.
- Áp dụng quy tắc đưa ra kết luận cuối cùng.

Các bài viết đăng lại từ cùng một nguồn gốc
chỉ được tính là một nhóm nguồn độc lập.

### Bước 7 — Hiển thị kết quả

Hệ thống hiển thị kết quả kiểm chứng cho người dùng.

Thông tin hiển thị bao gồm:

- Câu thông tin đã kiểm chứng.
- Nhãn kết luận.
- Lý do đưa ra kết luận.
- Số lượng nhóm nguồn ủng hộ và bác bỏ.
- Trích đoạn bằng chứng liên quan.
- Tên nguồn báo chí.
- Ngày đăng bài nếu có.
- Đường dẫn đến bài viết gốc.
- Giới hạn của kết quả kiểm chứng.
- Chức năng gửi phản hồi.

## 4. Quy tắc đưa ra kết luận (Decision Policy)

### 4.1. Bộ nhãn kết quả

| STT | Nhãn hệ thống | Ý nghĩa |
|---|---|---|
| 1 | SUPPORTED | Được hỗ trợ |
| 2 | REFUTED | Bị bác bỏ |
| 3 | INSUFFICIENT | Chưa đủ bằng chứng |
| 4 | CONFLICTING | Có bằng chứng trái chiều |
| 5 | UNVERIFIED_INPUT | Chưa thể kiểm chứng |
| 6 | SYSTEM_ERROR | Lỗi hệ thống |

### 4.2. Điều kiện đưa ra kết luận

| Điều kiện | Kết quả |
|---|---|
| Câu không thuộc phạm vi kiểm chứng | UNVERIFIED_INPUT |
| Không tìm thấy bằng chứng phù hợp | INSUFFICIENT |
| Chỉ có một nhóm nguồn ủng hộ hoặc bác bỏ | INSUFFICIENT |
| Có ít nhất 2 nhóm nguồn ủng hộ và không có nhóm bác bỏ | SUPPORTED |
| Có ít nhất 2 nhóm nguồn bác bỏ và không có nhóm ủng hộ | REFUTED |
| Có bằng chứng hợp lệ ở cả hai phía | CONFLICTING |
| Xảy ra lỗi kỹ thuật trong quá trình xử lý | SYSTEM_ERROR |

### 4.3. Các tham số thiết kế ban đầu

| Tham số | Giá trị |
|---|---|
| Độ dài văn bản tối đa | 2.000 ký tự |
| Độ dài câu kiểm chứng tối đa | 500 ký tự |
| Số nhóm nguồn độc lập tối thiểu | 2 |
| Ngưỡng điểm tin cậy phân loại | 0.5 |
| Số ứng viên truy xuất FTS | 20 |
| Số ứng viên truy xuất Vector | 20 |
| Hằng số RRF | 60 |

Các tham số liên quan đến truy xuất và phân loại
có thể được điều chỉnh sau quá trình thực nghiệm.

## 5. Các trường hợp ngoại lệ

| STT | Trường hợp | Cách xử lý |
|---|---|---|
| 1 | Văn bản rỗng | Yêu cầu nhập lại |
| 2 | Văn bản vượt quá 2.000 ký tự | Thông báo vượt giới hạn |
| 3 | Câu vượt quá 500 ký tự | Yêu cầu chọn hoặc chỉnh sửa câu |
| 4 | Người dùng chưa chọn câu | Yêu cầu lựa chọn câu |
| 5 | Câu mang tính chủ quan | Trả về UNVERIFIED_INPUT |
| 6 | Chủ đề nhạy cảm ngoài phạm vi | Trả về UNVERIFIED_INPUT |
| 7 | Không tìm thấy bằng chứng | Trả về INSUFFICIENT |
| 8 | Bài báo bị đăng lại | Gom nhóm theo nguồn gốc |
| 9 | Bằng chứng mâu thuẫn | Trả về CONFLICTING |
| 10 | Mất kết nối cơ sở dữ liệu | Trả về SYSTEM_ERROR |
| 11 | Mô hình AI gặp lỗi | Trả về SYSTEM_ERROR |
| 12 | Quá thời gian xử lý | Thông báo lỗi và cho phép thử lại |

## 6. Phạm vi triển khai hiện tại

Tài liệu mô tả luồng hoạt động dự kiến của hệ thống
SoiTin khi hoàn thiện.

Phiên bản hiện tại đã xây dựng khung ứng dụng, chức năng
tách câu, kiểm tra độ dài đầu vào và các quy tắc tổng hợp
bằng chứng cơ bản.

Các chức năng thu thập dữ liệu báo chí, truy xuất bằng chứng,
phân loại bằng mô hình AI và tích hợp toàn bộ quy trình
sẽ được triển khai trong các giai đoạn tiếp theo.

