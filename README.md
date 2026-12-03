# PharmaScope – Pharmaceutical Market Intelligence

Dự án Mini Data Engineering và Business Intelligence đầu tay, xây dựng quy trình thu thập, chuẩn hóa và phân tích danh mục sản phẩm từ website nhà thuốc Long Châu bằng Python, Playwright và Power BI.

## Mục tiêu

- Thu thập dữ liệu sản phẩm từ 10 từ khóa tìm kiếm.
- Chuẩn hóa JSON lồng nhau thành dữ liệu dạng bảng, loại bỏ trùng SKU và bổ sung thông tin còn thiếu.
- Phân tích danh mục, xuất xứ thương hiệu, thương hiệu và phân khúc giá.

## Kiến trúc

```mermaid
flowchart LR
 A[Website Long Châu] --> B[Python / Playwright]
 B --> C[JSON response]
 C --> D[Extraction và normalization]
 D --> E[Deduplication và enrichment theo SKU]
 E --> F[CSV]
 F --> G[Power BI]
```

Script `src/crawl4.py` sử dụng Playwright bất đồng bộ để nhận JSON response, xử lý các cấu trúc giá và danh mục khác nhau, thu thập thêm kết quả qua giao diện, hợp nhất theo SKU và xuất CSV UTF-8 BOM. Các từ khóa được xử lý tuần tự. Đây là pipeline batch chạy thủ công, chưa có orchestration hay data warehouse.

## Dữ liệu

File tổng `output/longchau_TAT_CA_SAN_PHAM_1229sp.csv` có 1.229 dòng, 1.229 SKU duy nhất và 10 cột. Grain: một dòng trên mỗi SKU trong file tổng.

| Trường | Ý nghĩa |
|---|---|
| Từ khóa | Từ khóa tìm kiếm được giữ lại khi hợp nhất |
| SKU | Mã sản phẩm, cần đọc dưới dạng chuỗi |
| Tên sản phẩm | Tên hiển thị |
| Thương hiệu | Nhãn hiệu |
| Xuất xứ | Xuất xứ thương hiệu theo trường nguồn |
| Giá bán (VNĐ) | Giá trích xuất; 0 có thể là giá chưa xác định |
| Quy cách | Đóng gói hoặc đơn vị |
| Thành phần | Thông tin thành phần |
| Danh mục | Nhóm sản phẩm |
| Đường dẫn | URL sản phẩm |

## Business Insights

### 1. Cơ cấu xuất xứ thương hiệu

![Xuất xứ](assets/origin.png)

Việt Nam có 539 SKU (43,86%); Nhật Bản 115 và Pháp 109. Kết quả mô tả độ phủ danh mục trong mẫu thu thập, không phải thị phần doanh thu.

### 2. Cơ cấu thương hiệu

![Thương hiệu](assets/brand.png)

Santen có 22 SKU, đứng đầu mẫu; CPC1HN và Abbott cùng có 19 SKU. Có thể dùng kết quả để khảo sát độ đa dạng danh mục theo thương hiệu, không suy ra mức bán chạy.

### 3. Phân khúc giá

![Phân khúc giá](assets/price.png)

Trong 832 SKU có giá dương, 702 SKU (84,38%) có giá không vượt 500.000 VNĐ. Nhóm trên 100.000 đến 500.000 VNĐ có 380 SKU, lớn nhất. Trung vị giá dương là 165.000 VNĐ. Các khoảng giá do phân tích CSV xác định; chưa xác minh ngưỡng DAX gốc.

### 4. Data Quality

![Chất lượng giá](assets/quality.png)

397 SKU (32,30%) có giá bằng 0. Source code dùng 0 khi không tìm được giá, nên không thể coi đây là giá bán thực hoặc kết luận là thuốc kê đơn. Có 12 dòng thiếu thành phần; mỗi trường thương hiệu, xuất xứ, quy cách và đường dẫn thiếu 2 dòng. Không có SKU trùng trong file tổng.

## Power BI

File `LongChauProject.pbix` có trang Product Analysis với KPI tổng sản phẩm, nguồn, thương hiệu và phân loại; biểu đồ theo xuất xứ, thương hiệu và phân khúc giá; slicer xuất xứ và matrix phân cấp. Các trang khác gồm Insight, Page 2 và Page 3 (hai trang cuối có bảng chi tiết sản phẩm). Cần kiểm tra lại phép đếm distinct cho KPI nguồn, thương hiệu và phân loại. Chưa trích xuất được công thức DAX gốc hoặc render dashboard; các hình trên là biểu đồ tái tạo từ CSV, không phải ảnh Power BI.

## Công nghệ

Python, asyncio, Playwright, JSON, CSV, Power BI, Git. Pandas và Matplotlib được sử dụng cho phân tích bổ sung trong README, không phải dependency của crawler gốc.

## Sử dụng

```bash
pip install playwright
python -m playwright install chromium
cd output
python ../src/crawl4.py
```

Script xuất CSV vào thư mục làm việc hiện tại. Chỉ chạy thu thập khi được phép và tuân thủ điều khoản website. Có thể dùng CSV có sẵn để học mà không cần chạy crawler. Mở PBIX bằng Power BI Desktop và cập nhật đường dẫn nguồn nếu cần.

## Hướng phát triển

- Tách extraction, transformation và storage thành các module.
- Biểu diễn giá chưa xác định bằng null và trạng thái riêng.
- Thêm logging, kiểm thử schema, kiểm tra độ đầy đủ và lưu timestamp thu thập.
- Lưu lịch sử giá để phân tích biến động theo thời gian.

## Phạm vi

Dự án học tập, dữ liệu giới hạn theo 10 từ khóa; không đại diện toàn bộ danh mục Long Châu hoặc thị trường dược phẩm. Không có dữ liệu giao dịch, doanh thu hay số lượng bán. Chưa chạy lại crawler hoặc kiểm thử refresh Power BI trong lần cập nhật tài liệu này.
