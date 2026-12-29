# Thiết kế cơ sở dữ liệu hệ thống SoiTin

## 1. Tổng quan

Hệ thống SoiTin sử dụng PostgreSQL làm hệ quản trị
cơ sở dữ liệu chính, kết hợp với extension pgvector
để lưu trữ và tìm kiếm vector ngữ nghĩa.

Cơ sở dữ liệu được thiết kế nhằm phục vụ các nghiệp vụ:

- Quản lý nguồn tin báo chí.
- Thu thập và lưu trữ dữ liệu bài báo.
- Quản lý các đoạn văn bản phục vụ truy xuất.
- Lưu trữ vector embedding.
- Hỗ trợ tìm kiếm theo từ khóa và ngữ nghĩa.
- Quản lý yêu cầu và kết quả kiểm chứng.
- Quản lý bằng chứng kiểm chứng.
- Tiếp nhận phản hồi của người dùng.
- Theo dõi quá trình thu thập dữ liệu.

## 2. Công nghệ sử dụng

| Thành phần | Công nghệ | Mục đích |
|---|---|---|
| Database Management System | PostgreSQL 16 | Quản lý dữ liệu quan hệ |
| Vector Extension | pgvector | Lưu trữ và tìm kiếm vector |
| Full-Text Search | PostgreSQL FTS | Tìm kiếm theo từ khóa |
| ORM | SQLAlchemy | Ánh xạ đối tượng Python với CSDL |
| Database Migration | Alembic | Quản lý phiên bản cấu trúc CSDL |
| Database Driver | Psycopg | Kết nối Python với PostgreSQL |
| Embedding Model | multilingual-e5-small | Chuyển văn bản thành vector |
| Vector Dimension | 384 | Số chiều của vector embedding |

Các công nghệ trên thuộc kiến trúc dự kiến của hệ thống
và sẽ được triển khai theo từng giai đoạn.

## 3. Danh sách các bảng dữ liệu

Hệ thống được thiết kế với 8 bảng dữ liệu chính.

| STT | Tên bảng | Chức năng |
|---|---|---|
| 1 | sources | Quản lý các nguồn báo chí |
| 2 | articles | Quản lý bài báo được thu thập |
| 3 | chunks | Lưu trữ các đoạn văn bản |
| 4 | embeddings | Lưu trữ vector ngữ nghĩa |
| 5 | pipeline_runs | Theo dõi lịch sử thu thập dữ liệu |
| 6 | requests | Quản lý yêu cầu và kết quả kiểm chứng |
| 7 | evidence | Quản lý bằng chứng của từng yêu cầu |
| 8 | feedback | Quản lý phản hồi của người dùng |

## 4. Nguyên tắc thiết kế cơ sở dữ liệu

- Mỗi bảng có khóa chính để định danh bản ghi.
- Sử dụng khóa ngoại để đảm bảo toàn vẹn dữ liệu.
- Hạn chế dư thừa dữ liệu.
- Kiểm soát tình trạng trùng lặp bài báo.
- Đảm bảo khả năng truy xuất nguồn gốc bằng chứng.
- Hỗ trợ quản lý phiên bản mô hình AI.
- Hỗ trợ mở rộng nguồn dữ liệu trong tương lai.
- Không lưu nội dung thô do người dùng nhập theo mặc định.
- Tách biệt dữ liệu huấn luyện với dữ liệu vận hành.

## 5. Thiết kế chi tiết các bảng dữ liệu
### 5.1. Bảng sources — Quản lý nguồn báo chí
#### 5.1.1. Mục đích

Bảng sources được sử dụng để quản lý thông tin các nguồn
báo chí phục vụ quá trình thu thập, lưu trữ và truy xuất
bằng chứng của hệ thống SoiTin.

Bảng hỗ trợ các chức năng:

- Quản lý danh sách nguồn báo chí.
- Lưu trữ địa chỉ website và đường dẫn RSS.
- Kiểm soát trạng thái thu thập dữ liệu.
- Theo dõi điều khoản sử dụng dữ liệu của từng nguồn.
- Xác định nguồn đăng tải của các bài viết.

#### 5.1.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh nguồn báo |
| 2 | name | VARCHAR(255) | NOT NULL | Tên nguồn báo |
| 3 | website_url | TEXT | NOT NULL, UNIQUE | Địa chỉ trang chủ |
| 4 | feed_url | TEXT | UNIQUE, NULL | Đường dẫn RSS |
| 5 | policy_url | TEXT | NULL | Đường dẫn điều khoản sử dụng |
| 6 | enabled | BOOLEAN | NOT NULL, DEFAULT FALSE | Trạng thái thu thập dữ liệu |
| 7 | created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian tạo bản ghi |

#### 5.1.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Trường id được PostgreSQL tự động sinh.
- Tên nguồn báo không được để trống.
- Địa chỉ website phải duy nhất sau khi chuẩn hóa.
- Đường dẫn RSS không được trùng lặp nếu có giá trị.
- Nguồn báo mới mặc định có trạng thái enabled = FALSE.
- Chỉ kích hoạt thu thập khi đã cấu hình RSS hợp lệ
  và rà soát điều kiện sử dụng dữ liệu.
- Cho phép lưu nguồn báo chưa có RSS để hỗ trợ
  dữ liệu được nhập từ ViFactCheck.
- Khi enabled = TRUE, trường feed_url phải có giá trị
  và không được chứa chuỗi rỗng hoặc chỉ khoảng trắng.
- Backend chịu trách nhiệm kiểm tra tính hợp lệ và
  khả năng truy cập của đường dẫn RSS trước khi kích hoạt.

#### 5.1.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| articles | 1:N | Một nguồn báo có thể cung cấp nhiều bài viết |
| pipeline_runs | 1:N | Một nguồn báo có thể có nhiều lần thu thập dữ liệu |

#### 5.1.5. Dữ liệu minh họa

| id | name | website_url | enabled |
|---|---|---|---|
| 1 | VnExpress | https://vnexpress.net | FALSE |
| 2 | Thanh Niên | https://thanhnien.vn | FALSE |
| 3 | Tuổi Trẻ | https://tuoitre.vn | FALSE |

#### 5.1.6. Quy tắc nghiệp vụ

- Hệ thống chỉ thực hiện thu thập RSS đối với các nguồn
  có trạng thái enabled = TRUE.
- Khi ngừng thu thập một nguồn báo, hệ thống chuyển
  trạng thái enabled thành FALSE để bảo toàn dữ liệu lịch sử.
- Mỗi nguồn báo được cấu hình tối đa một đường dẫn RSS
  trong phiên bản MVP.
- Khi cần hỗ trợ nhiều RSS trên cùng một nguồn báo,
  hệ thống có thể mở rộng bằng bảng source_feeds.
- Việc xác định nhóm nguồn độc lập được thực hiện
  ở cấp bài viết nhằm hạn chế đếm trùng các bài đăng lại.

  ### 5.2. Bảng articles — Quản lý bài báo

#### 5.2.1. Mục đích

Bảng articles được sử dụng để quản lý thông tin các bài báo
được thu thập từ RSS hoặc nhập từ các bộ dữ liệu có sẵn
như ViFactCheck.

Bảng đóng vai trò cung cấp dữ liệu đầu vào cho quá trình
xử lý văn bản, lập chỉ mục, truy xuất bằng chứng và kiểm chứng
thông tin.

Các chức năng chính:

- Lưu trữ thông tin bài báo.
- Quản lý nguồn đăng tải bài báo.
- Quản lý nội dung và chủ đề bài viết.
- Theo dõi thời gian xuất bản và thu thập.
- Hỗ trợ phát hiện và xử lý dữ liệu trùng lặp.
- Hỗ trợ xác định nguồn gốc thông tin.
- Cung cấp dữ liệu cho quá trình chia đoạn văn bản.

#### 5.2.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh bài báo |
| 2 | source_id | BIGINT | FK, NOT NULL | Mã nguồn báo |
| 3 | title | TEXT | NULL | Tiêu đề bài báo |
| 4 | canonical_url | TEXT | NOT NULL | Đường dẫn bài báo đã chuẩn hóa |
| 5 | content | TEXT | NULL | Nội dung bài báo được phép lưu |
| 6 | topic | VARCHAR(100) | NULL | Chủ đề bài báo |
| 7 | published_at | TIMESTAMPTZ | NULL | Thời gian xuất bản |
| 8 | collected_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian thu thập |
| 9 | content_hash | VARCHAR(64) | NOT NULL | Mã băm nội dung SHA-256 |
| 10 | source_group_id | VARCHAR(100) | NULL | Mã nhóm nguồn gốc thông tin |
| 11 | is_current | BOOLEAN | NOT NULL, DEFAULT TRUE | Đánh dấu phiên bản hiện hành của bài báo |

#### 5.2.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Khóa ngoại (Foreign Key) là source_id, tham chiếu
  đến trường id của bảng sources.
- Mỗi bản ghi bài báo phải thuộc một nguồn báo hợp lệ.
- Trường canonical_url không được để trống.
- Trường content_hash có độ dài 64 ký tự hexadecimal.
- Sử dụng ràng buộc UNIQUE(canonical_url, content_hash)
  để ngăn việc lưu trùng cùng một phiên bản bài báo.
- Không cho phép xóa nguồn báo khi vẫn còn bài báo
  tham chiếu đến nguồn đó.
- Cho phép source_group_id nhận giá trị NULL khi chưa
  xác định được nguồn gốc thông tin.

#### 5.2.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| sources | N:1 | Nhiều bài báo thuộc một nguồn báo |
| chunks | 1:N | Một bài báo có thể được chia thành nhiều đoạn văn bản |

#### 5.2.5. Dữ liệu minh họa

| id | source_id | title | topic | source_group_id |
|---|---|---|---|---|
| 1 | 1 | Giá xăng trong nước giảm mạnh | Kinh tế | GROUP_001 |
| 2 | 2 | Giá xăng tiếp tục được điều chỉnh | Kinh tế | GROUP_001 |
| 3 | 3 | Thị trường xăng dầu trong nước | Kinh tế | GROUP_002 |

Dữ liệu trên là ví dụ giả lập nhằm minh họa cơ chế
quản lý bài báo và gom nhóm nguồn độc lập.

#### 5.2.6. Quy tắc nghiệp vụ

- Mỗi bài báo phải được liên kết với một nguồn đăng tải.
- URL bài báo phải được chuẩn hóa trước khi lưu.
- Nội dung bài báo được làm sạch trước khi tạo mã băm.
- Chỉ lưu nội dung trong phạm vi được phép sử dụng.
- Khi URL và mã băm nội dung trùng với phiên bản
  hiện hành, hệ thống bỏ qua bản ghi trùng lặp.
- Khi cùng một URL có nội dung thay đổi, hệ thống
  có thể lưu một phiên bản bài báo mới.
- Các bài báo đăng lại từ cùng một nguồn gốc thông tin
  được gán chung source_group_id.
- Các bài báo chưa xác định được nhóm nguồn gốc
  chưa được tính vào số nguồn độc lập để kết luận.
- Nội dung bài báo được sử dụng để tạo các đoạn văn bản
  phục vụ quá trình truy xuất bằng chứng.
- Thời gian xuất bản được sử dụng để đánh giá mức độ
  phù hợp về thời gian của bằng chứng.
- Mỗi URL bài báo đã chuẩn hóa chỉ được có tối đa
  một phiên bản hiện hành.
- Khi nội dung bài báo thay đổi, hệ thống lưu phiên bản
  mới và chuyển phiên bản trước đó sang is_current = FALSE.
- Nếu bài báo quay lại nội dung của một phiên bản đã
  tồn tại, hệ thống kích hoạt lại phiên bản tương ứng.
- Việc thay đổi phiên bản hiện hành phải được thực hiện
  trong cùng một giao dịch cơ sở dữ liệu.
- Quá trình truy xuất bằng chứng hiện tại chỉ sử dụng
  các phiên bản có is_current = TRUE.
- Các phiên bản cũ được giữ lại nhằm bảo toàn khả năng
  truy xuất nguồn gốc của kết quả kiểm chứng trước đây.
- Mã băm content_hash được tạo từ nội dung đã làm sạch
  trước khi quyết định lưu trữ nội dung bài báo.
- Trường content có thể nhận giá trị NULL khi hệ thống
  được phép xử lý nhưng không lưu toàn bộ nội dung.
- Không tạo bản ghi bài báo nếu không thu thập được
  nội dung hợp lệ để tính mã băm.

#### 5.2.7. Cơ chế khử trùng lặp dữ liệu

Hệ thống dự kiến sử dụng kết hợp URL Normalization
và mã băm nội dung SHA-256 để phát hiện các bản ghi
trùng lặp.

| Điều kiện | Cách xử lý |
|---|---|
| URL chưa tồn tại | Lưu bài báo mới |
| Cùng URL và cùng mã băm với phiên bản hiện hành | Bỏ qua bản ghi trùng |
| Cùng URL và cùng mã băm với phiên bản cũ | Kích hoạt lại phiên bản tương ứng và vô hiệu hóa phiên bản hiện hành |
| Cùng URL và mã băm chưa tồn tại | Lưu phiên bản mới và vô hiệu hóa phiên bản hiện hành trước đó |
| Khác URL và cùng mã băm | Kiểm tra quan hệ đăng lại trước khi phân nhóm nguồn |

#### 5.2.8. Chỉ mục dự kiến

| Tên chỉ mục | Trường dữ liệu | Mục đích |
|---|---|---|
| idx_articles_source_id | source_id | Tìm bài báo theo nguồn |
| idx_articles_published_at | published_at | Lọc bài báo theo thời gian |
| idx_articles_content_hash | content_hash | Hỗ trợ phát hiện nội dung trùng |
| idx_articles_source_group_id | source_group_id | Hỗ trợ truy vấn nhóm nguồn gốc |

Các chỉ mục sẽ được đánh giá hiệu quả trong quá trình
triển khai và kiểm thử cơ sở dữ liệu.

### 5.3. Bảng chunks — Quản lý đoạn văn bản

#### 5.3.1. Mục đích

Bảng chunks được sử dụng để lưu trữ các đoạn văn bản
được tạo ra từ quá trình chia nhỏ nội dung bài báo
(Chunking).

Việc chia nhỏ bài báo giúp hệ thống truy xuất bằng chứng
ở cấp đoạn văn, hạn chế xử lý những nội dung không liên quan
và đáp ứng giới hạn đầu vào của mô hình AI.

Các chức năng chính:

- Lưu trữ các đoạn văn bản được tách từ bài báo.
- Quản lý thứ tự các đoạn văn bản.
- Quản lý phiên bản thuật toán chia đoạn.
- Hỗ trợ tìm kiếm toàn văn (Full-Text Search).
- Cung cấp dữ liệu đầu vào cho mô hình Embedding.
- Cung cấp ứng viên bằng chứng cho mô hình phân loại.
- Hỗ trợ truy xuất nguồn gốc bằng chứng.

#### 5.3.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh đoạn văn bản |
| 2 | article_id | BIGINT | FK, NOT NULL | Mã bài báo gốc |
| 3 | chunk_index | INTEGER | NOT NULL, CHECK >= 0 | Vị trí đoạn trong bài báo |
| 4 | content | TEXT | NOT NULL | Nội dung đoạn văn bản |
| 5 | token_count | INTEGER | NOT NULL, CHECK > 0 | Số lượng token |
| 6 | chunk_version | VARCHAR(50) | NOT NULL, DEFAULT 'v1' | Phiên bản thuật toán chia đoạn |
| 7 | search_vector | TSVECTOR | GENERATED STORED | Dữ liệu tìm kiếm toàn văn |
| 8 | created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian tạo đoạn văn bản |

#### 5.3.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Khóa ngoại (Foreign Key) là article_id, tham chiếu
  đến trường id của bảng articles.
- Mỗi đoạn văn bản phải thuộc một bản ghi bài báo hợp lệ.
- Trường chunk_index bắt đầu từ 0 và không được âm.
- Nội dung đoạn văn bản không được rỗng hoặc chỉ chứa
  khoảng trắng.
- Trường token_count phải lớn hơn 0.
- Sử dụng ràng buộc
  UNIQUE(article_id, chunk_version, chunk_index)
  để ngăn việc tạo trùng đoạn văn bản tại cùng một vị trí
  trong cùng phiên bản chia đoạn.
- Trường search_vector được PostgreSQL tự động tạo
  từ nội dung của trường content.

#### 5.3.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| articles | N:1 | Nhiều đoạn văn bản thuộc một bài báo |
| embeddings | 1:N | Một đoạn có thể có nhiều embedding tương ứng với các phiên bản mô hình |
| evidence | 1:N | Một đoạn có thể được sử dụng trong nhiều bản ghi bằng chứng |

#### 5.3.5. Dữ liệu minh họa

| id | article_id | chunk_index | content | token_count | chunk_version |
|---|---|---|---|---|---|
| 1 | 1 | 0 | Thị trường năng lượng thế giới... | 180 | v1 |
| 2 | 1 | 1 | Giá xăng trong nước giảm... | 195 | v1 |
| 3 | 1 | 2 | Giá dầu diesel được giữ nguyên... | 146 | v1 |
| 4 | 2 | 0 | Giá xăng tiếp tục được điều chỉnh... | 172 | v1 |
| 5 | 2 | 1 | Mức giá bán lẻ xăng dầu trong nước... | 163 | v1 |

Dữ liệu trên mang tính minh họa. Nội dung được rút gọn
và số lượng token chưa phải kết quả đo thực tế.

#### 5.3.6. Chiến lược chia đoạn văn bản

Hệ thống dự kiến sử dụng phương pháp Sentence-based
Chunking, ưu tiên chia đoạn theo ranh giới câu nhằm
duy trì ngữ cảnh và hạn chế việc cắt ngang thông tin.

Các tham số thiết kế ban đầu:

| Tham số | Giá trị dự kiến |
|---|---|
| Chunking Strategy | Sentence-based Chunking |
| Chunk Size | Tối đa 200 token nội dung |
| Chunk Overlap | Tối đa 1 câu |
| Tokenizer | multilingual-e5-small |
| Chunk Version | v1 |
| Ngôn ngữ | Tiếng Việt |

Quy trình chia đoạn văn bản:

1. Tiếp nhận nội dung bài báo đã được làm sạch.
2. Chuẩn hóa khoảng trắng và ký tự.
3. Tách nội dung bài báo thành các câu.
4. Sử dụng tokenizer để xác định số lượng token.
5. Gom các câu liên tiếp thành đoạn trong giới hạn token.
6. Giữ lại tối đa một câu cuối của đoạn trước nếu
   đoạn tiếp theo vẫn chứa được nội dung mới.
7. Nếu một câu vượt giới hạn token, tiếp tục chia nhỏ
   câu theo ranh giới phù hợp hoặc theo token.
8. Gán thứ tự và phiên bản cho từng đoạn.
9. Lưu các đoạn văn bản vào bảng chunks.

Các tham số Chunk Size và Chunk Overlap sẽ được đánh giá
thông qua thực nghiệm để lựa chọn cấu hình phù hợp.

#### 5.3.7. Quy tắc nghiệp vụ

- Một bài báo có thể được chia thành nhiều đoạn văn bản.
- Mỗi đoạn văn bản chỉ thuộc một bản ghi bài báo.
- Thứ tự các đoạn văn bản phải được bảo toàn.
- Không tạo đoạn văn bản rỗng.
- Chỉ xử lý và lưu trữ nội dung trong phạm vi được phép.
- Các đoạn văn bản phải truy ngược được về bài báo gốc.
- Đảm bảo quá trình chạy lại pipeline không tạo trùng
  đoạn tại cùng vị trí và phiên bản.
- Khi thay đổi thuật toán chia đoạn, hệ thống sử dụng
  phiên bản mới để phân biệt dữ liệu.
- Khi truy xuất, hệ thống sử dụng đúng phiên bản
  chia đoạn được lựa chọn.
- Nhiều đoạn văn bản thuộc cùng một bài báo không
  được tính thành nhiều nguồn độc lập.
- Không cập nhật trực tiếp nội dung của đoạn văn bản
  đã được sử dụng làm bằng chứng kiểm chứng.
- Khi nội dung bài báo thay đổi, hệ thống tạo các đoạn
  văn bản thuộc phiên bản bài báo tương ứng.
- Khi thuật toán chia đoạn thay đổi, hệ thống tạo các
  đoạn văn bản với chunk_version mới.
- Các đoạn văn bản đã được sử dụng làm bằng chứng
  cần được bảo toàn để phục vụ truy xuất lịch sử.

#### 5.3.8. Cơ chế tìm kiếm toàn văn

Hệ thống sử dụng tính năng Full-Text Search của PostgreSQL
để hỗ trợ tìm kiếm các đoạn văn bản dựa trên từ khóa.

Trường search_vector sử dụng kiểu dữ liệu TSVECTOR
và được tạo tự động từ trường content thông qua hàm
to_tsvector với cấu hình simple.

Hệ thống dự kiến sử dụng chỉ mục GIN để hỗ trợ
tăng tốc quá trình tìm kiếm toàn văn.

Kết quả tìm kiếm từ khóa sẽ được kết hợp với kết quả
tìm kiếm ngữ nghĩa từ bảng embeddings thông qua
thuật toán Reciprocal Rank Fusion (RRF).

#### 5.3.9. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| uq_chunks_article_version_index | UNIQUE B-tree | article_id, chunk_version, chunk_index | Ngăn trùng vị trí và hỗ trợ truy vấn theo bài báo |
| idx_chunks_search_vector | GIN | search_vector | Hỗ trợ tìm kiếm toàn văn |

Hiệu quả của các chỉ mục sẽ được kiểm tra trong
giai đoạn triển khai và đánh giá hiệu năng hệ thống.

### 5.4. Bảng embeddings — Quản lý vector ngữ nghĩa

#### 5.4.1. Mục đích

Bảng embeddings được sử dụng để lưu trữ các vector
biểu diễn ngữ nghĩa được tạo ra từ nội dung của
các đoạn văn bản trong bảng chunks.

Hệ thống sử dụng extension pgvector của PostgreSQL
để lưu trữ và thực hiện các phép tính khoảng cách
giữa các vector.

Các chức năng chính:

- Lưu trữ vector embedding của từng đoạn văn bản.
- Hỗ trợ tìm kiếm theo độ tương đồng ngữ nghĩa.
- Quản lý thông tin mô hình Embedding.
- Quản lý phiên bản mô hình tạo vector.
- Hỗ trợ truy xuất bằng chứng phục vụ kiểm chứng.
- Hỗ trợ tìm kiếm kết hợp Hybrid Search.
- Hỗ trợ đánh giá và so sánh các mô hình Embedding.

#### 5.4.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh embedding |
| 2 | chunk_id | BIGINT | FK, NOT NULL | Mã đoạn văn bản |
| 3 | model_name | VARCHAR(255) | NOT NULL | Tên mô hình Embedding |
| 4 | model_revision | VARCHAR(100) | NOT NULL | Phiên bản mô hình |
| 5 | embedding | VECTOR(384) | NOT NULL | Vector biểu diễn ngữ nghĩa |
| 6 | created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian tạo vector |

#### 5.4.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Khóa ngoại (Foreign Key) là chunk_id, tham chiếu
  đến trường id của bảng chunks.
- Mỗi embedding phải thuộc một đoạn văn bản hợp lệ.
- Tên mô hình và phiên bản mô hình không được để trống.
- Vector embedding phải có đúng 384 chiều.
- Không sử dụng vector có toàn bộ phần tử bằng 0
  cho phép đo khoảng cách Cosine.
- Sử dụng ràng buộc
  UNIQUE(chunk_id, model_name, model_revision)
  để ngăn việc lưu trùng embedding của cùng một đoạn
  văn bản với cùng phiên bản mô hình.

#### 5.4.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| chunks | N:1 | Nhiều embedding có thể thuộc một đoạn văn bản tương ứng với các mô hình hoặc phiên bản khác nhau |

#### 5.4.5. Dữ liệu minh họa

| id | chunk_id | model_name | model_revision | embedding |
|---|---|---|---|---|
| 1 | 1 | intfloat/multilingual-e5-small | revision_A | [0.12, -0.35, ...] |
| 2 | 2 | intfloat/multilingual-e5-small | revision_A | [0.82, 0.14, ...] |
| 3 | 3 | intfloat/multilingual-e5-small | revision_A | [0.25, -0.63, ...] |
| 4 | 1 | intfloat/multilingual-e5-small | revision_B | [0.45, 0.18, ...] |

Các vector và mã phiên bản trên mang tính minh họa.
Mỗi vector thực tế bao gồm 384 phần tử.

#### 5.4.6. Cấu hình mô hình Embedding

Hệ thống dự kiến sử dụng mô hình multilingual-e5-small
để chuyển đổi văn bản thành vector ngữ nghĩa.

| Tham số | Giá trị dự kiến |
|---|---|
| Model Name | intfloat/multilingual-e5-small |
| Model Type | Multilingual Text Embedding |
| Vector Dimension | 384 |
| Maximum Input Length | 512 token |
| Query Prefix | query: |
| Passage Prefix | passage: |
| Vector Normalization | L2 Normalization |
| Distance Metric | Cosine Distance |
| Vector Storage | PostgreSQL + pgvector |
| Top K Vector Search | 20 |

Các thông số trên là cấu hình ban đầu và sẽ được
đánh giá trong quá trình thực nghiệm.

#### 5.4.7. Quy trình tạo vector embedding

1. Lấy nội dung đoạn văn bản từ bảng chunks.
2. Kiểm tra sự tồn tại của embedding theo đoạn văn bản,
   tên mô hình và phiên bản mô hình.
3. Chuẩn bị nội dung đầu vào theo yêu cầu của mô hình.
4. Thêm tiền tố passage cho đoạn văn bản.
5. Tokenize và kiểm tra giới hạn đầu vào.
6. Đưa dữ liệu vào mô hình Embedding.
7. Tạo vector biểu diễn ngữ nghĩa 384 chiều.
8. Chuẩn hóa vector bằng phương pháp L2 Normalization.
9. Lưu vector và thông tin mô hình vào bảng embeddings.

#### 5.4.8. Cơ chế tìm kiếm ngữ nghĩa

Khi người dùng thực hiện kiểm chứng, hệ thống tiến hành:

1. Tiếp nhận câu thông tin cần kiểm chứng.
2. Thêm tiền tố query vào câu truy vấn.
3. Tạo vector bằng cùng mô hình và phiên bản đã sử dụng
   để tạo embedding cho các đoạn văn bản.
4. Chuẩn hóa vector truy vấn.
5. Tính khoảng cách Cosine giữa vector truy vấn
   và các vector phù hợp trong cơ sở dữ liệu.
6. Sắp xếp kết quả theo khoảng cách tăng dần.
7. Lấy tối đa 20 đoạn văn bản gần nhất.
8. Kết hợp kết quả với Full-Text Search bằng thuật toán RRF.
9. Chuyển các ứng viên bằng chứng sang bước phân loại
   Claim–Evidence.

#### 5.4.9. Phương pháp tính độ tương đồng

Hệ thống sử dụng Cosine Similarity để đánh giá mức độ
tương đồng ngữ nghĩa giữa câu truy vấn và đoạn văn bản.

PostgreSQL kết hợp pgvector sử dụng toán tử
<=> để tính Cosine Distance.

Công thức chuyển đổi:

Cosine Similarity = 1 - Cosine Distance

Khoảng cách Cosine càng nhỏ thì độ tương đồng
giữa hai vector càng cao.

Điểm tương đồng được sử dụng để xếp hạng các đoạn
văn bản liên quan, không trực tiếp quyết định
tính đúng sai của thông tin.

#### 5.4.10. Quy tắc nghiệp vụ

- Mỗi đoạn văn bản có thể có nhiều embedding tương ứng
  với các phiên bản mô hình khác nhau.
- Không tạo lại embedding đã tồn tại nếu nội dung
  và cấu hình xử lý không thay đổi.
- Khi hệ thống tạo đoạn văn bản mới do thay đổi
  nội dung bài báo hoặc thuật toán chia đoạn,
  hệ thống tạo embedding tương ứng cho đoạn mới.
- Các embedding thuộc phiên bản cũ được quản lý
  theo chính sách lưu trữ và nhu cầu tái hiện thực nghiệm.
- Không so sánh trực tiếp các vector thuộc những
  không gian embedding không tương thích.
- Khi truy xuất, hệ thống phải sử dụng đúng tên mô hình,
  phiên bản mô hình và phiên bản chia đoạn.
- Khi thay đổi số chiều vector, hệ thống cần cập nhật
  cấu trúc lưu trữ và tạo lại các embedding tương ứng.
- Vector của câu truy vấn người dùng được xử lý
  trong quá trình kiểm chứng và không lưu mặc định.
- Khi có bài báo mới, hệ thống chỉ cần tạo embedding
  cho các đoạn văn bản mới mà không cần huấn luyện
  lại toàn bộ mô hình AI.

#### 5.4.11. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| uq_embeddings_chunk_model_revision | UNIQUE B-tree | chunk_id, model_name, model_revision | Ngăn trùng embedding |
| idx_embeddings_hnsw | HNSW | embedding | Tăng tốc tìm kiếm vector theo khoảng cách Cosine |

Trong giai đoạn đầu, hệ thống sử dụng Exact Search
để thiết lập kết quả truy xuất cơ sở.

Chỉ mục HNSW sẽ được thử nghiệm khi số lượng vector
tăng lên nhằm đánh giá sự cân bằng giữa tốc độ
truy vấn, mức tiêu thụ tài nguyên và khả năng truy
xuất các kết quả gần nhất.

### 5.5. Bảng pipeline_runs — Quản lý lịch sử thu thập dữ liệu

#### 5.5.1. Mục đích

Bảng pipeline_runs được sử dụng để lưu trữ lịch sử
thực thi của quy trình thu thập và xử lý dữ liệu
báo chí từ các nguồn RSS.

Mỗi bản ghi đại diện cho một lượt thực thi Pipeline
đối với một nguồn báo cụ thể.

Các chức năng chính:

- Theo dõi lịch sử thu thập dữ liệu.
- Quản lý trạng thái thực thi Pipeline.
- Ghi nhận thời gian bắt đầu và kết thúc.
- Thống kê số lượng bài báo tiếp nhận.
- Thống kê số lượng bài báo mới và cập nhật.
- Thống kê số lượng bài báo trùng lặp.
- Thống kê số lượng bài báo bị bỏ qua.
- Ghi nhận số lượng bài báo gặp lỗi.
- Hỗ trợ phát hiện và xử lý sự cố.
- Hỗ trợ đánh giá hiệu quả của quy trình thu thập.

#### 5.5.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh lượt chạy |
| 2 | source_id | BIGINT | FK, NOT NULL | Mã nguồn báo |
| 3 | trigger_type | VARCHAR(20) | NOT NULL | Hình thức kích hoạt |
| 4 | status | VARCHAR(20) | NOT NULL, DEFAULT 'RUNNING' | Trạng thái thực thi |
| 5 | started_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian bắt đầu |
| 6 | finished_at | TIMESTAMPTZ | NULL | Thời gian kết thúc |
| 7 | received_count | INTEGER | NOT NULL, DEFAULT 0 | Tổng số bài tiếp nhận |
| 8 | inserted_count | INTEGER | NOT NULL, DEFAULT 0 | Số bài báo mới |
| 9 | updated_count | INTEGER | NOT NULL, DEFAULT 0 | Số bài có phiên bản mới |
| 10 | duplicate_count | INTEGER | NOT NULL, DEFAULT 0 | Số bài trùng lặp |
| 11 | skipped_count | INTEGER | NOT NULL, DEFAULT 0 | Số bài chủ động bỏ qua |
| 12 | error_count | INTEGER | NOT NULL, DEFAULT 0 | Số bài xử lý thất bại |
| 13 | error_message | TEXT | NULL | Thông báo lỗi tổng hợp |

#### 5.5.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Khóa ngoại (Foreign Key) là source_id, tham chiếu
  đến trường id của bảng sources.
- Mỗi lượt chạy phải thuộc một nguồn báo hợp lệ.
- Trường trigger_type chỉ nhận các giá trị MANUAL,
  SCHEDULED và RETRY.
- Trường status chỉ nhận các giá trị RUNNING,
  SUCCESS, PARTIAL và FAILED.
- Các trường thống kê số lượng phải có giá trị
  lớn hơn hoặc bằng 0.
- Thời gian kết thúc phải lớn hơn hoặc bằng
  thời gian bắt đầu.
- Khi Pipeline đang chạy, finished_at có giá trị NULL.
- Khi Pipeline kết thúc, finished_at phải có giá trị.
- Không cho phép xóa nguồn báo khi vẫn còn lịch sử
  thu thập dữ liệu tham chiếu đến nguồn đó.
- Tổng số bài đã phân loại theo kết quả xử lý
  không được vượt quá số bài đã tiếp nhận.

#### 5.5.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| sources | N:1 | Nhiều lượt chạy Pipeline thuộc một nguồn báo |

#### 5.5.5. Hình thức kích hoạt Pipeline

| STT | Giá trị | Ý nghĩa |
|---|---|---|
| 1 | MANUAL | Pipeline được kích hoạt thủ công |
| 2 | SCHEDULED | Pipeline được kích hoạt theo lịch tự động |
| 3 | RETRY | Pipeline được kích hoạt lại sau sự cố |

#### 5.5.6. Trạng thái thực thi Pipeline

| STT | Trạng thái | Ý nghĩa |
|---|---|---|
| 1 | RUNNING | Pipeline đang thực thi |
| 2 | SUCCESS | Hoàn thành lượt thu thập không có lỗi |
| 3 | PARTIAL | Một phần dữ liệu được xử lý thành công, một phần gặp lỗi |
| 4 | FAILED | Lượt thu thập thất bại toàn bộ |

#### 5.5.7. Dữ liệu minh họa

| id | source_id | trigger_type | status | received_count | inserted_count | duplicate_count | error_count |
|---|---|---|---|---|---|---|---|
| 101 | 1 | SCHEDULED | SUCCESS | 100 | 70 | 30 | 0 |
| 102 | 2 | SCHEDULED | PARTIAL | 80 | 60 | 15 | 5 |
| 103 | 3 | SCHEDULED | FAILED | 0 | 0 | 0 | 0 |
| 104 | 3 | RETRY | SUCCESS | 50 | 40 | 10 | 0 |

Dữ liệu trên mang tính minh họa. Các bộ đếm cập nhật
và bỏ qua trong ví dụ đều có giá trị bằng 0.

Lượt chạy 103 gặp lỗi kết nối RSS trước khi tiếp nhận
được bài báo. Nguyên nhân lỗi được ghi trong
trường error_message.

#### 5.5.8. Quy trình quản lý lịch sử thực thi

1. Scheduler hoặc quản trị viên kích hoạt Pipeline.
2. Hệ thống lấy danh sách nguồn báo đang được bật.
3. Tạo bản ghi pipeline_runs cho từng nguồn báo
   với trạng thái RUNNING.
4. Ghi nhận thời gian bắt đầu thực thi.
5. Tiến hành thu thập dữ liệu RSS.
6. Tiếp nhận và xử lý từng bài báo.
7. Kiểm tra URL và mã băm nội dung.
8. Phân loại kết quả xử lý thành bài mới, bài cập nhật,
   bài trùng, bài bỏ qua hoặc bài lỗi.
9. Cập nhật các trường thống kê tương ứng.
10. Xác định trạng thái hoàn thành của lượt chạy.
11. Ghi nhận thời gian kết thúc và thông tin lỗi nếu có.
12. Lưu kết quả thực thi phục vụ theo dõi và đánh giá.

#### 5.5.9. Quy tắc nghiệp vụ

- Mỗi lần thu thập một nguồn báo phải tạo một bản ghi
  lịch sử thực thi riêng biệt.
- Chỉ thực hiện thu thập đối với nguồn báo có
  trạng thái enabled = TRUE.
- Một nguồn báo gặp lỗi không làm gián đoạn việc
  thu thập các nguồn báo khác.
- Bài báo đã tồn tại và không thay đổi nội dung
  được tính vào duplicate_count.
- Bài báo có URL đã tồn tại nhưng nội dung thay đổi
  được tính vào updated_count khi lưu thành công
  phiên bản mới.
- Bài báo có URL mới được tính vào inserted_count
  sau khi lưu thành công.
- Mỗi mục tin chỉ được tính vào một nhóm kết quả
  xử lý cuối cùng.
- Việc chạy lại Pipeline với cùng dữ liệu đầu vào
  không được tạo thêm bản ghi bài báo trùng lặp.
- Khi nguồn báo không có bài mới nhưng quá trình
  thu thập hoàn thành bình thường, trạng thái
  vẫn được xác định là SUCCESS.
- Khi thực hiện chạy lại sau sự cố, hệ thống tạo
  một bản ghi mới với trigger_type = RETRY.
- Thông báo lỗi không chứa thông tin xác thực,
  mật khẩu hoặc dữ liệu cá nhân nhạy cảm.
- Thời gian thực thi được tính bằng hiệu giữa
  finished_at và started_at.
- Bản ghi lịch sử thực thi Pipeline cần được khởi tạo
  và lưu trước khi bắt đầu xử lý dữ liệu bài báo.
- Việc ghi nhận trạng thái thất bại của Pipeline phải
  được thực hiện độc lập với giao dịch xử lý bài báo
  đã bị rollback.
- Khi lượt chạy kết thúc bất thường, hệ thống phải
  bảo toàn thông tin lịch sử thực thi đã ghi nhận.
- Khi kích hoạt lại một phiên bản bài báo cũ do
  nội dung nguồn thay đổi, hệ thống ghi nhận vào
  updated_count thay vì duplicate_count.

#### 5.5.10. Quy tắc kiểm tra dữ liệu thống kê

Khi toàn bộ mục tin đã được xử lý, tổng số bài
tiếp nhận phải bằng tổng số bài thuộc các nhóm
kết quả xử lý.

Công thức:

received_count = inserted_count + updated_count
+ duplicate_count + skipped_count + error_count

Nếu Pipeline bị gián đoạn trước khi xử lý hết các
mục tin, tổng số bài đã xử lý có thể nhỏ hơn
received_count.

Hệ thống cần ghi nhận nguyên nhân gián đoạn
để phục vụ kiểm tra và khôi phục quá trình thu thập.

#### 5.5.11. Cơ chế xử lý lỗi

| Trường hợp | Cách xử lý |
|---|---|
| Không kết nối được RSS | Ghi nhận FAILED và nguyên nhân lỗi |
| RSS sai định dạng, không thể đọc | Ghi nhận FAILED |
| Không tải được một bài báo | Tăng error_count và tiếp tục xử lý |
| Một số bài xử lý thất bại | Ghi nhận PARTIAL nếu các bài khác được xử lý thành công |
| Toàn bộ bài báo xử lý thất bại | Ghi nhận FAILED |
| Bài báo bị trùng lặp | Tăng duplicate_count |
| Bài báo ngoài phạm vi thu thập | Tăng skipped_count |
| Nguồn báo không có bài mới | Ghi nhận SUCCESS nếu không phát sinh lỗi |
| Tiến trình bị dừng bất thường | Kiểm tra lượt RUNNING quá hạn và cập nhật trạng thái khi xác nhận tiến trình đã dừng |

#### 5.5.12. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| idx_pipeline_runs_source_started | B-tree | source_id, started_at DESC | Truy vấn lịch sử thu thập theo nguồn |
| idx_pipeline_runs_status_started | B-tree | status, started_at DESC | Theo dõi các lượt chạy theo trạng thái và thời gian |

Hiệu quả của các chỉ mục sẽ được đánh giá
trong quá trình triển khai thực tế.

### 5.6. Bảng requests — Quản lý yêu cầu kiểm chứng

#### 5.6.1. Mục đích

Bảng requests được sử dụng để lưu trữ thông tin quản lý
và kết quả của từng lượt kiểm chứng thông tin trong
hệ thống SoiTin.

Mỗi bản ghi đại diện cho một lượt kiểm chứng đã được
hệ thống tiếp nhận và xử lý.

Các chức năng chính:

- Quản lý mã định danh yêu cầu kiểm chứng.
- Lưu trữ kết quả kiểm chứng cuối cùng.
- Quản lý nguyên nhân đưa ra kết luận.
- Thống kê số nhóm nguồn độc lập.
- Theo dõi thời gian xử lý yêu cầu.
- Quản lý phiên bản kho dữ liệu.
- Quản lý phiên bản mô hình AI.
- Quản lý phiên bản thuật toán truy xuất.
- Quản lý phiên bản luật kết luận.
- Liên kết kết quả với bằng chứng và phản hồi.
- Hỗ trợ thống kê và đánh giá hiệu năng hệ thống.

#### 5.6.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | request_id | VARCHAR(64) | PK | Mã định danh yêu cầu kiểm chứng |
| 2 | mode | VARCHAR(32) | NOT NULL | Chế độ hoạt động |
| 3 | verdict | VARCHAR(32) | NOT NULL | Nhãn kết luận cuối cùng |
| 4 | reason_code | VARCHAR(64) | NOT NULL | Mã lý do kết luận |
| 5 | supporting_sources | INTEGER | NOT NULL, DEFAULT 0 | Số nhóm nguồn ủng hộ |
| 6 | refuting_sources | INTEGER | NOT NULL, DEFAULT 0 | Số nhóm nguồn bác bỏ |
| 7 | latency_ms | NUMERIC(12,2) | NOT NULL | Thời gian xử lý tính bằng mili giây |
| 8 | corpus_version | VARCHAR(100) | NULL | Phiên bản kho dữ liệu |
| 9 | retrieval_version | VARCHAR(100) | NULL | Phiên bản cấu hình truy xuất |
| 10 | classifier_version | VARCHAR(255) | NULL | Phiên bản mô hình phân loại |
| 11 | policy_version | VARCHAR(50) | NOT NULL | Phiên bản luật kết luận |
| 12 | created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời điểm tạo yêu cầu |

#### 5.6.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là request_id.
- Mã request_id được Backend tự động sinh.
- Mỗi yêu cầu kiểm chứng có một mã định danh duy nhất.
- request_id không được rỗng và không vượt quá 64 ký tự.
- Trường verdict chỉ được nhận các giá trị thuộc
  bộ nhãn kết quả đã quy định.
- Trường reason_code không được để trống.
- supporting_sources phải lớn hơn hoặc bằng 0.
- refuting_sources phải lớn hơn hoặc bằng 0.
- latency_ms phải lớn hơn hoặc bằng 0.
- Các trường phiên bản mô hình và truy xuất có thể
  nhận giá trị NULL nếu bước tương ứng chưa được thực hiện.

#### 5.6.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| evidence | 1:N | Một yêu cầu có thể sử dụng nhiều bằng chứng |
| feedback | 1:N | Một yêu cầu có thể nhận nhiều bản ghi phản hồi |

Một yêu cầu kiểm chứng có thể không có bằng chứng
hoặc không có phản hồi từ người dùng.

#### 5.6.5. Bộ nhãn kết quả kiểm chứng

| STT | Giá trị | Ý nghĩa |
|---|---|---|
| 1 | SUPPORTED | Được hỗ trợ |
| 2 | REFUTED | Bị bác bỏ |
| 3 | INSUFFICIENT | Chưa đủ bằng chứng |
| 4 | CONFLICTING | Có bằng chứng trái chiều |
| 5 | UNVERIFIED_INPUT | Chưa thể kiểm chứng |
| 6 | SYSTEM_ERROR | Lỗi hệ thống |

#### 5.6.6. Danh sách mã lý do kết luận dự kiến

| STT | reason_code | verdict | Ý nghĩa |
|---|---|---|---|
| 1 | SUFFICIENT_SUPPORT | SUPPORTED | Đủ nhóm nguồn độc lập ủng hộ |
| 2 | SUFFICIENT_REFUTE | REFUTED | Đủ nhóm nguồn độc lập bác bỏ |
| 3 | NO_EVIDENCE | INSUFFICIENT | Không tìm thấy bằng chứng |
| 4 | NOT_ENOUGH_SOURCES | INSUFFICIENT | Chưa đủ nguồn độc lập |
| 5 | LOW_CONFIDENCE | INSUFFICIENT | Điểm tin cậy chưa đạt ngưỡng |
| 6 | NEUTRAL_EVIDENCE | INSUFFICIENT | Bằng chứng không xác định được quan hệ |
| 7 | CONFLICTING_EVIDENCE | CONFLICTING | Có bằng chứng trái chiều |
| 8 | OPINION | UNVERIFIED_INPUT | Ý kiến cá nhân |
| 9 | PREDICTION | UNVERIFIED_INPUT | Dự đoán tương lai |
| 10 | SENSITIVE_TOPIC | UNVERIFIED_INPUT | Chủ đề nhạy cảm |
| 11 | QUESTION | UNVERIFIED_INPUT | Câu hỏi không chứa khẳng định |
| 12 | SATIRE | UNVERIFIED_INPUT | Nội dung châm biếm |
| 13 | MODEL_ERROR | SYSTEM_ERROR | Lỗi mô hình AI |
| 14 | RETRIEVAL_ERROR | SYSTEM_ERROR | Lỗi truy xuất bằng chứng |
| 15 | SYSTEM_TIMEOUT | SYSTEM_ERROR | Quá thời gian xử lý |
| 16 | SCAFFOLD_MODE | INSUFFICIENT | Hệ thống đang ở chế độ khung |
| 17 | INTRA_GROUP_CONFLICT | CONFLICTING | Các bằng chứng trong cùng nhóm nguồn có nội dung trái chiều |

Danh sách mã lý do sẽ được hoàn thiện khi triển khai
các module xử lý nghiệp vụ và tích hợp API.

#### 5.6.7. Dữ liệu minh họa

| request_id | verdict | reason_code | supporting_sources | refuting_sources | latency_ms |
|---|---|---|---|---|---|
| REQ001 | SUPPORTED | SUFFICIENT_SUPPORT | 2 | 0 | 1250.45 |
| REQ002 | REFUTED | SUFFICIENT_REFUTE | 0 | 2 | 1480.30 |
| REQ003 | INSUFFICIENT | NOT_ENOUGH_SOURCES | 1 | 0 | 920.50 |
| REQ004 | CONFLICTING | CONFLICTING_EVIDENCE | 2 | 1 | 1630.75 |
| REQ005 | UNVERIFIED_INPUT | OPINION | 0 | 0 | 15.20 |
| REQ006 | UNVERIFIED_INPUT | SENSITIVE_TOPIC | 0 | 0 | 18.40 |
| REQ007 | SYSTEM_ERROR | MODEL_ERROR | 0 | 0 | 2500.00 |

Dữ liệu trên được tạo nhằm minh họa cấu trúc lưu trữ.
Các giá trị thời gian xử lý chưa phải kết quả thực nghiệm.

#### 5.6.8. Quy trình quản lý yêu cầu kiểm chứng

1. Người dùng gửi yêu cầu kiểm chứng thông tin.
2. Backend kiểm tra tính hợp lệ của dữ liệu đầu vào.
3. Hệ thống tạo mã định danh request_id.
4. Ghi nhận thời điểm bắt đầu xử lý.
5. Kiểm tra khả năng kiểm chứng của câu thông tin.
6. Nếu câu thuộc phạm vi, thực hiện truy xuất bằng chứng.
7. Phân loại các cặp câu và bằng chứng.
8. Tổng hợp bằng chứng theo nhóm nguồn độc lập.
9. Xác định nhãn kết luận và mã lý do.
10. Tính thời gian xử lý yêu cầu.
11. Lưu kết quả vào bảng requests.
12. Lưu các bằng chứng tương ứng vào bảng evidence.
13. Trả kết quả kiểm chứng cho người dùng.

Các yêu cầu bị từ chối do nằm ngoài phạm vi
có thể kết thúc sớm tại bước kiểm tra khả năng
kiểm chứng và chuyển sang bước ghi nhận kết quả.

#### 5.6.9. Quy tắc nghiệp vụ

- Mỗi lượt kiểm chứng có một request_id duy nhất.
- Các yêu cầu không hợp lệ về định dạng hoặc độ dài
  được xử lý bằng cơ chế kiểm tra đầu vào của API.
- Kết quả kiểm chứng phải tuân thủ Decision Policy
  được xác định trong tài liệu workflow.md.
- Số nguồn ủng hộ và bác bỏ được tính theo số nhóm
  nguồn độc lập sau khi lọc bằng chứng.
- Các bài viết đăng lại cùng nguồn gốc không được
  tính thành nhiều nguồn độc lập cùng phía.
- Các bằng chứng trung lập không làm tăng số nguồn
  ủng hộ hoặc bác bỏ.
- Kết quả và các bằng chứng liên quan cần được lưu
  trong cùng một giao dịch CSDL để đảm bảo tính nhất quán.
- Thời gian xử lý được ghi nhận theo đơn vị mili giây.
- Khi xảy ra lỗi kỹ thuật, hệ thống ghi nhận trạng thái
  SYSTEM_ERROR nếu cơ sở dữ liệu vẫn khả dụng.
- Khi không thể ghi vào CSDL, hệ thống sử dụng
  cơ chế ghi log lỗi phù hợp.
- Không sử dụng dữ liệu ở chế độ scaffold để đánh giá
  chất lượng thực tế của mô hình AI.
- Trường reason_code phải phù hợp với nhãn verdict
  theo danh sách mã lý do đã quy định.
- Số lượng nhóm nguồn ủng hộ và bác bỏ phải nhất quán
  với các bằng chứng đã được tổng hợp theo Decision Policy.
- Backend chịu trách nhiệm kiểm tra tính nhất quán
  giữa kết quả, mã lý do và số lượng nhóm nguồn
  trước khi lưu vào cơ sở dữ liệu.

#### 5.6.10. Quy tắc bảo vệ quyền riêng tư

Hệ thống áp dụng nguyên tắc giảm thiểu dữ liệu
được lưu trữ trong quá trình kiểm chứng.

- Không lưu mặc định nội dung văn bản người dùng nhập.
- Không lưu mặc định câu kiểm chứng của người dùng.
- Không lưu mặc định vector của câu truy vấn.
- Không lưu địa chỉ IP trong bảng requests.
- Không yêu cầu người dùng đăng nhập để kiểm chứng.
- Không ghi nội dung thô của người dùng vào log ứng dụng.
- Sử dụng request_id để liên kết kết quả kiểm chứng
  với bằng chứng và phản hồi.
- Chỉ xem xét lưu nội dung người dùng khi có sự đồng ý
  rõ ràng và có cơ chế quản lý dữ liệu phù hợp.
- Giới hạn quyền truy cập dữ liệu lịch sử kiểm chứng.

#### 5.6.11. Quản lý phiên bản hệ thống

Hệ thống dự kiến lưu thông tin phiên bản của các
thành phần tham gia vào quá trình kiểm chứng.

| Trường | Thành phần quản lý |
|---|---|
| corpus_version | Phiên bản kho dữ liệu báo chí |
| retrieval_version | Phiên bản cấu hình truy xuất |
| classifier_version | Phiên bản mô hình phân loại |
| policy_version | Phiên bản luật tổng hợp kết quả |

Mỗi mã phiên bản cần được liên kết với cấu hình
hoặc tài liệu mô tả tương ứng.

Việc quản lý phiên bản hỗ trợ quá trình phân tích
kết quả, phát hiện lỗi, so sánh các phương pháp
và tái hiện thực nghiệm trên bộ dữ liệu đánh giá.

#### 5.6.12. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| idx_requests_created_at | B-tree | created_at DESC | Truy vấn lịch sử theo thời gian |
| idx_requests_verdict_created | B-tree | verdict, created_at DESC | Thống kê kết quả theo nhãn và thời gian |

Các chỉ mục bổ sung sẽ được xem xét dựa trên
nhu cầu truy vấn và kết quả đo hiệu năng thực tế.

### 5.7. Bảng evidence — Quản lý bằng chứng kiểm chứng

#### 5.7.1. Mục đích

Bảng evidence được sử dụng để lưu trữ thông tin chi tiết
về các đoạn bằng chứng được truy xuất và phân loại trong
quá trình kiểm chứng thông tin.

Bảng evidence đóng vai trò là bảng trung gian giữa
bảng requests và bảng chunks, biểu diễn mối quan hệ
nhiều – nhiều giữa yêu cầu kiểm chứng và các đoạn
văn bản được sử dụng làm bằng chứng.

Các chức năng chính:

- Liên kết yêu cầu kiểm chứng với các đoạn văn bản.
- Lưu thứ hạng của các kết quả truy xuất.
- Lưu kết quả tìm kiếm từ khóa và tìm kiếm ngữ nghĩa
  dưới dạng thứ hạng.
- Lưu kết quả phân loại Claim–Evidence.
- Lưu điểm tin cậy của mô hình phân loại.
- Ghi nhận nhóm nguồn gốc tại thời điểm kiểm chứng.
- Hỗ trợ tổng hợp bằng chứng theo nguồn độc lập.
- Hỗ trợ truy xuất nguồn gốc bài báo.
- Hỗ trợ giải thích kết quả kiểm chứng.
- Hỗ trợ phân tích lỗi và đánh giá hệ thống.

#### 5.7.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | request_id | VARCHAR(64) | PK, FK, NOT NULL | Mã yêu cầu kiểm chứng |
| 2 | chunk_id | BIGINT | PK, FK, NOT NULL | Mã đoạn văn bản |
| 3 | retrieval_rank | INTEGER | NOT NULL, CHECK >= 1 | Thứ hạng truy xuất cuối cùng |
| 4 | fts_rank | INTEGER | NULL, CHECK >= 1 | Thứ hạng tìm kiếm từ khóa |
| 5 | vector_rank | INTEGER | NULL, CHECK >= 1 | Thứ hạng tìm kiếm ngữ nghĩa |
| 6 | source_group_id | VARCHAR(100) | NULL | Mã nhóm nguồn tại thời điểm kiểm chứng |
| 7 | relation | VARCHAR(20) | NOT NULL | Quan hệ giữa câu và bằng chứng |
| 8 | confidence | DOUBLE PRECISION | NOT NULL, CHECK từ 0 đến 1 | Điểm tin cậy của mô hình |

#### 5.7.3. Khóa và ràng buộc dữ liệu

- Sử dụng khóa chính kết hợp (Composite Primary Key)
  gồm request_id và chunk_id.
- Khóa ngoại request_id tham chiếu đến trường
  request_id của bảng requests.
- Khóa ngoại chunk_id tham chiếu đến trường id
  của bảng chunks.
- Sử dụng ON DELETE CASCADE đối với khóa ngoại request_id
  để xóa các bản ghi bằng chứng liên quan khi yêu cầu
  kiểm chứng bị xóa.
- Sử dụng ON DELETE RESTRICT đối với khóa ngoại chunk_id
  để bảo toàn khả năng truy xuất bằng chứng.
- Mỗi đoạn văn bản chỉ xuất hiện tối đa một lần
  trong cùng một yêu cầu kiểm chứng.
- Sử dụng ràng buộc UNIQUE(request_id, retrieval_rank)
  để đảm bảo thứ hạng cuối cùng không bị trùng lặp
  trong cùng một yêu cầu.
- retrieval_rank phải lớn hơn hoặc bằng 1.
- fts_rank và vector_rank phải lớn hơn hoặc bằng 1
  nếu có giá trị.
- Đối với các phương pháp truy xuất hiện tại, ít nhất
  một trong hai trường fts_rank và vector_rank phải
  có giá trị.
- Trường relation chỉ nhận các giá trị SUPPORT,
  REFUTE và NEUTRAL.
- Trường confidence phải nằm trong khoảng từ 0 đến 1.
- Cho phép source_group_id nhận giá trị NULL khi
  chưa xác định được nhóm nguồn độc lập.

#### 5.7.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| requests | N:1 | Nhiều bản ghi bằng chứng thuộc một yêu cầu kiểm chứng |
| chunks | N:1 | Một đoạn văn bản có thể được sử dụng trong nhiều lượt kiểm chứng |

Bảng evidence đóng vai trò trung gian biểu diễn
mối quan hệ nhiều – nhiều giữa requests và chunks.

Thông qua bảng chunks, hệ thống có thể truy xuất
thông tin bài báo và nguồn báo chí tương ứng
từ bảng articles và sources.

#### 5.7.5. Bộ nhãn quan hệ Claim–Evidence

| STT | Giá trị | Ý nghĩa |
|---|---|---|
| 1 | SUPPORT | Bằng chứng ủng hộ câu thông tin |
| 2 | REFUTE | Bằng chứng bác bỏ câu thông tin |
| 3 | NEUTRAL | Bằng chứng chưa đủ để xác định quan hệ |

Nhãn quan hệ được xác định bởi mô hình phân loại
Claim–Evidence đối với từng cặp câu thông tin
và đoạn bằng chứng.

#### 5.7.6. Dữ liệu minh họa

| request_id | chunk_id | retrieval_rank | fts_rank | vector_rank | source_group_id | relation | confidence |
|---|---|---|---|---|---|---|---|
| REQ001 | 205 | 1 | 2 | 1 | GROUP_001 | SUPPORT | 0.93 |
| REQ001 | 101 | 2 | 1 | 3 | GROUP_001 | SUPPORT | 0.96 |
| REQ001 | 415 | 3 | NULL | 2 | GROUP_002 | SUPPORT | 0.91 |
| REQ001 | 312 | 4 | 3 | NULL | GROUP_003 | NEUTRAL | 0.87 |
| REQ002 | 101 | 1 | 1 | 1 | GROUP_001 | REFUTE | 0.97 |
| REQ002 | 415 | 2 | 2 | 2 | GROUP_002 | REFUTE | 0.94 |

Dữ liệu trên là ví dụ giả lập nhằm minh họa quan hệ
giữa yêu cầu kiểm chứng, đoạn văn bản, thứ hạng
truy xuất và kết quả phân loại.

Một đoạn văn bản có thể nhận các nhãn quan hệ khác nhau
khi được sử dụng để kiểm chứng các câu khác nhau.

#### 5.7.7. Quy trình thu thập và lưu bằng chứng

1. Tiếp nhận yêu cầu kiểm chứng hợp lệ.
2. Truy xuất các đoạn văn bản bằng Full-Text Search.
3. Truy xuất các đoạn văn bản bằng Vector Search.
4. Ghi nhận thứ hạng của từng đoạn trong mỗi danh sách.
5. Kết hợp kết quả truy xuất bằng thuật toán RRF.
6. Gộp các ứng viên có cùng chunk_id.
7. Xác định thứ hạng truy xuất cuối cùng.
8. Lựa chọn các đoạn ứng viên để đưa vào mô hình
   phân loại Claim–Evidence.
9. Xác định nhãn quan hệ và điểm tin cậy.
10. Xác định nhóm nguồn gốc của từng bằng chứng.
11. Áp dụng Decision Policy để tổng hợp kết quả.
12. Lưu yêu cầu kiểm chứng và các bằng chứng
    đã phân loại trong cùng một giao dịch CSDL.
13. Truy xuất thông tin nguồn báo để hiển thị
    kết quả cho người dùng.

#### 5.7.8. Cơ chế xếp hạng bằng chứng

Hệ thống dự kiến sử dụng kết hợp hai phương pháp
truy xuất thông tin.

| Phương pháp | Trường lưu thứ hạng |
|---|---|
| Full-Text Search | fts_rank |
| Vector Search | vector_rank |
| Kết quả truy xuất cuối cùng | retrieval_rank |

Khi sử dụng Hybrid Search, hệ thống kết hợp thứ hạng
của các phương pháp truy xuất thông qua thuật toán
Reciprocal Rank Fusion (RRF).

Công thức tính điểm RRF với hai danh sách:

RRF(d) = 1 / (k + fts_rank) + 1 / (k + vector_rank)

Trong đó:

- d là đoạn văn bản cần tính điểm.
- k là hằng số RRF, dự kiến sử dụng giá trị 60.
- fts_rank là thứ hạng tìm kiếm từ khóa.
- vector_rank là thứ hạng tìm kiếm ngữ nghĩa.

Nếu đoạn văn bản không xuất hiện trong một danh sách
thì thành phần tương ứng đóng góp 0 điểm.

Hệ thống sắp xếp các ứng viên theo điểm RRF giảm dần
để xác định retrieval_rank.

Khi các ứng viên có cùng điểm, hệ thống sử dụng
chunk_id làm tiêu chí sắp xếp phụ để đảm bảo
kết quả có thứ tự ổn định.

#### 5.7.9. Cơ chế quản lý độ tin cậy

Mỗi cặp Claim–Evidence được mô hình phân loại
gán một nhãn quan hệ và một điểm tin cậy.

Điểm tin cậy nằm trong khoảng từ 0 đến 1.

Ngưỡng điểm tin cậy ban đầu được đề xuất là 0.5.

Các quy tắc xử lý:

- Bằng chứng có điểm tin cậy dưới ngưỡng quy định
  không được tính khi tổng hợp kết luận.
- Bằng chứng có nhãn NEUTRAL không làm tăng số nhóm
  nguồn ủng hộ hoặc bác bỏ.
- Bằng chứng có điểm tin cậy thấp vẫn có thể
  được lưu để phục vụ phân tích lỗi.
- Điểm tin cậy của mô hình phân loại không được
  diễn giải trực tiếp thành xác suất thông tin đúng
  hoặc sai trong thực tế.
- Ngưỡng điểm tin cậy sẽ được điều chỉnh và đánh giá
  thông qua thực nghiệm trên tập phát triển.

#### 5.7.10. Cơ chế quản lý nguồn độc lập

Trường source_group_id lưu giá trị nhóm nguồn gốc
thông tin tại thời điểm thực hiện kiểm chứng.

Việc lưu lại nhóm nguồn tại thời điểm xử lý giúp
hệ thống giữ được căn cứ của kết quả lịch sử ngay cả
khi thông tin phân nhóm trong bảng articles thay đổi.

Các quy tắc xử lý:

- Các bằng chứng thuộc cùng một nhóm nguồn và cùng
  hướng quan hệ chỉ được tính một lần.
- Nhiều đoạn văn bản trong cùng một bài báo không
  được tính thành nhiều nguồn độc lập.
- Các bài báo đăng lại từ cùng một nguồn gốc
  được xử lý theo cùng một nhóm nguồn.
- Bằng chứng chưa xác định được nhóm nguồn không
  được tính vào số lượng nguồn độc lập.
- Khi một nhóm nguồn có bằng chứng trái chiều,
  hệ thống cần xem xét khả năng bài báo có bản cập nhật
  hoặc đính chính và ghi nhận xung đột phù hợp.
- Trước khi tổng hợp kết luận, Backend phải loại khỏi
  quá trình đếm nguồn các bằng chứng có source_group_id
  bằng NULL, chuỗi rỗng hoặc chỉ chứa khoảng trắng.
- Các bằng chứng chưa xác định được nhóm nguồn vẫn
  có thể được lưu trữ để phục vụ phân tích lỗi.
- Không tự động coi các bài báo chưa xác định được
  nguồn gốc là những nguồn độc lập khác nhau.
- Khi cùng một nhóm nguồn chứa cả bằng chứng ủng hộ
  và bác bỏ đạt ngưỡng tin cậy, hệ thống cần kiểm tra
  phiên bản bài báo và khả năng đính chính.
- Nếu xung đột vẫn tồn tại sau khi kiểm tra phiên bản,
  hệ thống ghi nhận xung đột nội bộ nhóm nguồn.
- Không diễn giải hai hướng bằng chứng trong cùng
  một nhóm thành hai nguồn độc lập khác nhau.
#### 5.7.11. Quy tắc nghiệp vụ

- Mỗi bản ghi evidence phải thuộc một yêu cầu
  kiểm chứng và một đoạn văn bản hợp lệ.
- Không lưu trùng một đoạn văn bản trong cùng
  một yêu cầu kiểm chứng.
- Không sao chép toàn bộ nội dung đoạn văn bản
  vào bảng evidence.
- Nội dung bằng chứng được truy xuất thông qua chunk_id.
- Thông tin nguồn báo được truy xuất thông qua
  bảng articles và sources.
- Mỗi bằng chứng phải có kết quả phân loại
  và điểm tin cậy hợp lệ.
- Thứ hạng truy xuất được sử dụng để xác định
  mức độ ưu tiên của các đoạn văn bản liên quan.
- Điểm tương đồng ngữ nghĩa và thứ hạng truy xuất
  không trực tiếp quyết định tính đúng sai của thông tin.
- Kết luận cuối cùng được xác định thông qua
  Decision Policy.
- Các yêu cầu không tìm thấy bằng chứng hoặc
  bị từ chối trước bước truy xuất có thể không có
  bản ghi evidence.
- Bằng chứng chuẩn của bộ dữ liệu đánh giá
  được quản lý riêng để đảm bảo tính khách quan
  của quá trình thực nghiệm.

#### 5.7.12. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| pk_evidence | PRIMARY KEY B-tree | request_id, chunk_id | Định danh bản ghi và ngăn trùng bằng chứng |
| uq_evidence_request_rank | UNIQUE B-tree | request_id, retrieval_rank | Truy xuất bằng chứng theo thứ hạng |
| idx_evidence_chunk_id | B-tree | chunk_id | Tìm các lượt kiểm chứng đã sử dụng một đoạn văn bản |

Các chỉ mục được tạo bởi khóa chính và ràng buộc
duy nhất sẽ được tận dụng để tránh tạo chỉ mục
trùng lặp không cần thiết.

Các chỉ mục bổ sung sẽ được xem xét dựa trên
kết quả đo hiệu năng thực tế.

### 5.8. Bảng feedback — Quản lý phản hồi người dùng

#### 5.8.1. Mục đích

Bảng feedback được sử dụng để lưu trữ các phản hồi
của người dùng đối với kết quả kiểm chứng thông tin
do hệ thống SoiTin cung cấp.

Thông qua dữ liệu phản hồi, hệ thống có thể hỗ trợ
đánh giá trải nghiệm người dùng, phát hiện các trường
hợp cần cải thiện và theo dõi chất lượng hoạt động
trong quá trình vận hành.

Các chức năng chính:

- Tiếp nhận đánh giá của người dùng.
- Liên kết phản hồi với yêu cầu kiểm chứng.
- Quản lý trạng thái đồng ý lưu nội dung.
- Lưu trữ lịch sử thay đổi phản hồi.
- Thống kê mức độ hữu ích của kết quả kiểm chứng.
- Hỗ trợ phân tích các trường hợp bị phản ánh
  là chưa chính xác.
- Hỗ trợ cải thiện chất lượng hệ thống.
- Đảm bảo nguyên tắc bảo vệ quyền riêng tư của người dùng.

#### 5.8.2. Cấu trúc bảng

| STT | Tên trường | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | id | BIGINT | PK, IDENTITY | Mã định danh phản hồi |
| 2 | request_id | VARCHAR(64) | FK, NOT NULL | Mã yêu cầu kiểm chứng |
| 3 | rating | VARCHAR(20) | NOT NULL | Đánh giá của người dùng |
| 4 | consent | BOOLEAN | NOT NULL, DEFAULT FALSE | Trạng thái đồng ý lưu nội dung |
| 5 | created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Thời gian ghi nhận phản hồi |

#### 5.8.3. Khóa và ràng buộc dữ liệu

- Khóa chính (Primary Key) là id.
- Trường id được PostgreSQL tự động sinh.
- Khóa ngoại (Foreign Key) là request_id, tham chiếu
  đến trường request_id của bảng requests.
- Sử dụng ON DELETE CASCADE đối với khóa ngoại
  request_id để xóa các phản hồi liên quan khi
  yêu cầu kiểm chứng bị xóa.
- Mỗi phản hồi phải thuộc một yêu cầu kiểm chứng
  đã tồn tại trong cơ sở dữ liệu.
- Trường rating chỉ nhận hai giá trị helpful
  và inaccurate.
- Trường consent có giá trị mặc định là FALSE.
- Trường created_at được tự động ghi nhận
  khi tạo bản ghi.

#### 5.8.4. Mối quan hệ với các bảng khác

| Bảng liên kết | Quan hệ | Mô tả |
|---|---|---|
| requests | N:1 | Nhiều bản ghi phản hồi có thể thuộc cùng một yêu cầu kiểm chứng |

Một yêu cầu kiểm chứng có thể không nhận được
phản hồi hoặc có nhiều bản ghi phản hồi tương ứng
với lịch sử thay đổi đánh giá.

Thông qua request_id, hệ thống có thể truy xuất
kết quả kiểm chứng, thông tin mô hình và các bằng
chứng đã sử dụng trong quá trình kiểm chứng.

#### 5.8.5. Các loại phản hồi

| STT | Giá trị | Nội dung hiển thị | Ý nghĩa |
|---|---|---|---|
| 1 | helpful | Có, hữu ích | Người dùng đánh giá kết quả có ích |
| 2 | inaccurate | Chưa chính xác | Người dùng cho rằng kết quả cần được xem xét lại |

Các loại phản hồi có thể được mở rộng trong
những phiên bản tiếp theo của hệ thống.

#### 5.8.6. Dữ liệu minh họa

| id | request_id | rating | consent | created_at |
|---|---|---|---|---|
| 1 | REQ001 | helpful | FALSE | 2026-12-29 10:00:15+07 |
| 2 | REQ002 | inaccurate | FALSE | 2026-12-29 10:01:20+07 |
| 3 | REQ003 | helpful | FALSE | 2026-12-29 10:02:30+07 |
| 4 | REQ004 | inaccurate | FALSE | 2026-12-29 10:03:45+07 |
| 5 | REQ002 | helpful | FALSE | 2026-12-29 10:05:00+07 |

Dữ liệu trên mang tính minh họa.

Yêu cầu REQ002 có hai bản ghi phản hồi do người dùng
thay đổi đánh giá từ inaccurate sang helpful.

Khi thống kê kết quả phản hồi hiện tại, hệ thống
sử dụng bản ghi mới nhất của từng request_id.

#### 5.8.7. Quy trình tiếp nhận phản hồi

1. Người dùng thực hiện kiểm chứng thông tin.
2. Hệ thống trả về kết quả kèm request_id.
3. Giao diện hiển thị các lựa chọn phản hồi.
4. Người dùng lựa chọn mức đánh giá.
5. Frontend gửi yêu cầu đến API POST /api/v1/feedback.
6. Backend kiểm tra tính hợp lệ của dữ liệu đầu vào.
7. Backend kiểm tra sự tồn tại của request_id.
8. Hệ thống kiểm tra phản hồi gần nhất của yêu cầu.
9. Hệ thống ghi nhận phản hồi mới nếu có thay đổi.
10. Dữ liệu phản hồi được lưu vào PostgreSQL.
11. Backend trả về trạng thái xử lý.
12. Frontend thông báo kết quả gửi phản hồi.

#### 5.8.8. Ánh xạ dữ liệu API

| Trường API | Trường CSDL | Mô tả |
|---|---|---|
| request_id | request_id | Mã yêu cầu kiểm chứng |
| verdict | rating | Đánh giá do người dùng gửi |
| consent | consent | Trạng thái đồng ý lưu nội dung |

Trường verdict trong API FeedbackRequest được ánh xạ
sang trường rating trong bảng feedback nhằm phân biệt
với trường verdict của bảng requests.

Trường verdict trong bảng requests đại diện cho kết luận
của hệ thống, trong khi rating trong bảng feedback
đại diện cho đánh giá của người dùng.

#### 5.8.9. Quy tắc nghiệp vụ

- Người dùng có thể gửi phản hồi mà không cần đăng nhập.
- Phản hồi phải được liên kết với một yêu cầu
  kiểm chứng hợp lệ.
- Không cho phép tạo phản hồi đối với request_id
  không tồn tại.
- Người dùng có thể thay đổi đánh giá đối với
  kết quả kiểm chứng hiện tại.
- Khi chưa có phản hồi, hệ thống tạo bản ghi mới.
- Khi đánh giá và trạng thái đồng ý giống với
  bản ghi gần nhất, hệ thống không tạo thêm
  bản ghi trùng lặp.
- Khi đánh giá hoặc trạng thái đồng ý thay đổi,
  hệ thống tạo một bản ghi phản hồi mới.
- Hệ thống cần xử lý các yêu cầu gửi đồng thời
  để hạn chế việc ghi nhận phản hồi trùng lặp.
- Khi thống kê, hệ thống sử dụng phản hồi mới nhất
  của từng request_id.
- Phản hồi của người dùng không trực tiếp thay đổi
  nhãn kết luận của bảng requests.
- Phản hồi chưa được xác minh không được sử dụng
  trực tiếp làm nhãn huấn luyện mô hình AI.

#### 5.8.10. Quy tắc bảo vệ quyền riêng tư

Hệ thống áp dụng nguyên tắc giảm thiểu dữ liệu
trong quá trình tiếp nhận phản hồi.

- Mặc định consent có giá trị FALSE.
- Không lưu nội dung thô của người dùng
  trong bảng feedback.
- Không yêu cầu cung cấp họ tên, số điện thoại,
  email hoặc thông tin tài khoản.
- Không lưu địa chỉ IP trong bảng feedback.
- Không tự động sử dụng nội dung người dùng
  để huấn luyện mô hình AI.
- Chỉ xem xét lưu nội dung khi có sự đồng ý
  rõ ràng của người dùng và có cơ chế quản lý
  dữ liệu phù hợp.
- Việc đồng ý lưu nội dung và việc thực tế
  lưu nội dung phải được quản lý riêng biệt.
- Dữ liệu phản hồi cần được giới hạn quyền truy cập
  và thời gian lưu trữ phù hợp.
- Khi yêu cầu kiểm chứng bị xóa, các phản hồi
  liên quan cũng được xóa theo.

Trong phiên bản MVP hiện tại, hệ thống chỉ ghi nhận
đánh giá và trạng thái đồng ý, chưa triển khai
lưu nội dung thô của người dùng.

#### 5.8.11. Cơ chế sử dụng dữ liệu phản hồi

Dữ liệu phản hồi dự kiến được sử dụng để hỗ trợ:

- Thống kê tỷ lệ lượt kiểm chứng có phản hồi.
- Thống kê tỷ lệ phản hồi hữu ích.
- Thống kê tỷ lệ phản hồi chưa chính xác.
- Phân tích phản hồi theo từng nhãn kết luận.
- So sánh phản hồi giữa các phiên bản hệ thống.
- Xác định các trường hợp cần kiểm tra lại.
- Cải thiện trải nghiệm người dùng.
- Đề xuất cải tiến thuật toán và nguồn dữ liệu.

Dữ liệu phản hồi mang tính đánh giá chủ quan
của người sử dụng.

Việc đánh giá độ chính xác của mô hình AI vẫn
cần được thực hiện trên bộ dữ liệu có đáp án chuẩn
và phương pháp thực nghiệm phù hợp.

#### 5.8.12. Chỉ mục dự kiến

| Tên chỉ mục | Loại | Trường dữ liệu | Mục đích |
|---|---|---|---|
| idx_feedback_request_created | B-tree | request_id, created_at DESC, id DESC | Truy xuất phản hồi mới nhất của từng yêu cầu |
| idx_feedback_created_at | B-tree | created_at DESC | Thống kê phản hồi theo thời gian |

Hiệu quả của các chỉ mục sẽ được đánh giá trong
quá trình triển khai và kiểm thử thực tế.

## 6. Sơ đồ quan hệ thực thể (Entity Relationship Diagram)

### 6.1. Tổng quan

Cơ sở dữ liệu của hệ thống SoiTin được thiết kế theo
mô hình cơ sở dữ liệu quan hệ, sử dụng PostgreSQL
kết hợp với extension pgvector để hỗ trợ lưu trữ
và truy xuất vector ngữ nghĩa.

Hệ thống bao gồm 8 bảng dữ liệu chính, 70 trường
dữ liệu và 7 mối quan hệ khóa ngoại.

Các bảng dữ liệu được chia thành hai nhóm nghiệp vụ.

#### Nhóm quản lý dữ liệu và truy xuất thông tin

- sources — Quản lý nguồn báo chí.
- articles — Quản lý bài báo.
- chunks — Quản lý đoạn văn bản.
- embeddings — Quản lý vector ngữ nghĩa.
- pipeline_runs — Quản lý lịch sử thu thập dữ liệu.

#### Nhóm quản lý hoạt động kiểm chứng

- requests — Quản lý yêu cầu kiểm chứng.
- evidence — Quản lý bằng chứng kiểm chứng.
- feedback — Quản lý phản hồi người dùng.

### 6.2. Sơ đồ ERD tổng thể

```mermaid
erDiagram

    sources ||..o{ articles : "cung cấp"
    sources ||..o{ pipeline_runs : "có lịch sử thu thập"
    articles ||..o{ chunks : "được chia thành"
    chunks ||..o{ embeddings : "được vector hóa"
    chunks ||--o{ evidence : "làm bằng chứng"
    requests ||--o{ evidence : "sử dụng"
    requests ||..o{ feedback : "nhận phản hồi"

    sources {
        BIGINT id PK
        VARCHAR(255) name
        TEXT website_url UK
        TEXT feed_url UK
        TEXT policy_url
        BOOLEAN enabled
        TIMESTAMPTZ created_at
    }

    articles {
        BIGINT id PK
        BIGINT source_id FK
        TEXT title
        TEXT canonical_url
        TEXT content
        VARCHAR(100) topic
        TIMESTAMPTZ published_at
        TIMESTAMPTZ collected_at
        VARCHAR(64) content_hash
        VARCHAR(100) source_group_id
        BOOLEAN is_current
    }

    chunks {
        BIGINT id PK
        BIGINT article_id FK
        INTEGER chunk_index
        TEXT content
        INTEGER token_count
        VARCHAR(50) chunk_version
        TSVECTOR search_vector
        TIMESTAMPTZ created_at
    }

    embeddings {
        BIGINT id PK
        BIGINT chunk_id FK
        VARCHAR(255) model_name
        VARCHAR(100) model_revision
        VECTOR(384) embedding
        TIMESTAMPTZ created_at
    }

    pipeline_runs {
        BIGINT id PK
        BIGINT source_id FK
        VARCHAR(20) trigger_type
        VARCHAR(20) status
        TIMESTAMPTZ started_at
        TIMESTAMPTZ finished_at
        INTEGER received_count
        INTEGER inserted_count
        INTEGER updated_count
        INTEGER duplicate_count
        INTEGER skipped_count
        INTEGER error_count
        TEXT error_message
    }

    requests {
        VARCHAR(64) request_id PK
        VARCHAR(32) mode
        VARCHAR(32) verdict
        VARCHAR(64) reason_code
        INTEGER supporting_sources
        INTEGER refuting_sources
        NUMERIC latency_ms "NUMERIC(12,2)"
        VARCHAR(100) corpus_version
        VARCHAR(100) retrieval_version
        VARCHAR(255) classifier_version
        VARCHAR(50) policy_version
        TIMESTAMPTZ created_at
    }

    evidence {
        VARCHAR(64) request_id PK, FK
        BIGINT chunk_id PK, FK
        INTEGER retrieval_rank
        INTEGER fts_rank
        INTEGER vector_rank
        VARCHAR(100) source_group_id
        VARCHAR(20) relation
        FLOAT8 confidence "DOUBLE PRECISION"
    }

    feedback {
        BIGINT id PK
        VARCHAR(64) request_id FK
        VARCHAR(20) rating
        BOOLEAN consent
        TIMESTAMPTZ created_at
    }
```

### 6.3. Giải thích các ký hiệu trong sơ đồ

| Ký hiệu | Ý nghĩa |
|---|---|
| PK | Primary Key — Khóa chính |
| FK | Foreign Key — Khóa ngoại |
| UK | Unique Key — Khóa duy nhất |
| PK, FK | Trường vừa thuộc khóa chính vừa là khóa ngoại |
| 1:1 | Quan hệ một – một |
| 1:N | Quan hệ một – nhiều |
| N:N | Quan hệ nhiều – nhiều |
| Đường nét liền | Quan hệ định danh |
| Đường nét đứt | Quan hệ không định danh |

### 6.4. Danh sách các mối quan hệ

| STT | Bảng cha | Bảng con | Quan hệ | Khóa ngoại |
|---|---|---|---|---|
| 1 | sources | articles | 1:N | articles.source_id |
| 2 | sources | pipeline_runs | 1:N | pipeline_runs.source_id |
| 3 | articles | chunks | 1:N | chunks.article_id |
| 4 | chunks | embeddings | 1:N | embeddings.chunk_id |
| 5 | chunks | evidence | 1:N | evidence.chunk_id |
| 6 | requests | evidence | 1:N | evidence.request_id |
| 7 | requests | feedback | 1:N | feedback.request_id |

Trong các mối quan hệ trên, mỗi bản ghi của bảng cha
có thể chưa có bản ghi con hoặc có nhiều bản ghi con.

Mỗi bản ghi con phải tham chiếu đến một bản ghi cha
hợp lệ thông qua khóa ngoại tương ứng.

### 6.5. Quan hệ nhiều – nhiều

Bảng requests và bảng chunks có mối quan hệ nhiều – nhiều.

- Một yêu cầu kiểm chứng có thể sử dụng nhiều đoạn
  văn bản làm bằng chứng.
- Một đoạn văn bản có thể được sử dụng cho nhiều
  yêu cầu kiểm chứng khác nhau.

Hệ thống sử dụng bảng trung gian evidence để biểu diễn
mối quan hệ này.

```mermaid
erDiagram
    requests ||--o{ evidence : "sử dụng"
    chunks ||--o{ evidence : "cung cấp"

    requests {
        VARCHAR(64) request_id PK
    }

    evidence {
        VARCHAR(64) request_id PK, FK
        BIGINT chunk_id PK, FK
        INTEGER retrieval_rank
        VARCHAR(20) relation
        FLOAT8 confidence
    }

    chunks {
        BIGINT id PK
        TEXT content
    }
```

Bảng evidence sử dụng khóa chính kết hợp gồm
request_id và chunk_id.

Thiết kế này giúp ngăn việc lưu trùng một đoạn
bằng chứng trong cùng một yêu cầu kiểm chứng,
đồng thời hỗ trợ lưu kết quả phân loại và thứ hạng
truy xuất của từng cặp câu và bằng chứng.

### 6.6. Danh sách các ràng buộc duy nhất

| STT | Bảng | Trường hoặc nhóm trường | Mục đích |
|---|---|---|---|
| 1 | sources | website_url | Ngăn trùng địa chỉ trang chủ |
| 2 | sources | feed_url | Ngăn trùng đường dẫn RSS |
| 3 | articles | canonical_url, content_hash | Ngăn trùng phiên bản bài báo |
| 4 | chunks | article_id, chunk_version, chunk_index | Ngăn trùng vị trí đoạn văn bản |
| 5 | embeddings | chunk_id, model_name, model_revision | Ngăn trùng embedding |
| 6 | evidence | request_id, retrieval_rank | Ngăn trùng thứ hạng trong cùng yêu cầu |

Ngoài các ràng buộc UNIQUE, bảng evidence sử dụng
khóa chính kết hợp (request_id, chunk_id) để đảm bảo
mỗi đoạn bằng chứng chỉ xuất hiện một lần trong
cùng một yêu cầu kiểm chứng.

Ngoài các ràng buộc UNIQUE thông thường, bảng articles
sử dụng Partial Unique Index trên trường canonical_url
với điều kiện is_current = TRUE nhằm đảm bảo mỗi URL
chỉ có tối đa một phiên bản bài báo hiện hành.

### 6.7. Tổng hợp cấu trúc cơ sở dữ liệu

| STT | Tên bảng | Số trường | Khóa chính | Số khóa ngoại |
|---|---|---|---|---|
| 1 | sources | 7 | id | 0 |
| 2 | articles | 11 | id | 1 |
| 3 | chunks | 8 | id | 1 |
| 4 | embeddings | 6 | id | 1 |
| 5 | pipeline_runs | 13 | id | 1 |
| 6 | requests | 12 | request_id | 0 |
| 7 | evidence | 8 | request_id, chunk_id | 2 |
| 8 | feedback | 5 | id | 1 |
| | Tổng cộng | 70 | 8 khóa chính | 7 khóa ngoại |

### 6.8. Khả năng truy xuất nguồn gốc bằng chứng

Hệ thống hỗ trợ truy xuất nguồn gốc thông tin thông qua
mối quan hệ giữa các bảng requests, evidence, chunks,
articles và sources.

```mermaid
flowchart LR
    A[requests] --> B[evidence]
    B --> C[chunks]
    C --> D[articles]
    D --> E[sources]
```

Quy trình truy xuất:

1. Xác định yêu cầu kiểm chứng thông qua request_id.
2. Lấy danh sách bằng chứng từ bảng evidence.
3. Truy xuất nội dung đoạn văn bản từ bảng chunks.
4. Xác định bài báo gốc từ bảng articles.
5. Truy xuất thông tin nguồn báo từ bảng sources.
6. Hiển thị kết quả kiểm chứng kèm bằng chứng
   và đường dẫn bài báo gốc cho người dùng.

Thiết kế này hỗ trợ tính minh bạch, khả năng giải thích
kết quả và khả năng truy vết nguồn gốc thông tin
trong hệ thống SoiTin.