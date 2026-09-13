💊 Long Chau Pharmaceutical Market Intelligence & E-commerce Analytics
Dự án phân tích dữ liệu thị trường dược phẩm và thực phẩm chức năng (End-to-End Data Engineering & Business Intelligence) dựa trên dữ liệu cào thực tế từ chuỗi nhà thuốc Long Châu.

🚀 Tổng quan dự án
Dự án mô phỏng một quy trình phân tích thị trường thực tế trong ngành bán lẻ dược phẩm. Toàn bộ quy trình đi từ khâu tự động hóa thu thập dữ liệu (Web Scraping), làm sạch và chuẩn hóa dữ liệu, cho đến xây dựng dashboard trực quan hóa trên Power BI để khai thác insight kinh doanh.

Các bước trong luồng xử lý (Pipeline):
Thu thập dữ liệu (Extraction): Sử dụng Python và Playwright để cào dữ liệu từ hơn 1,200 mã SKU (sản phẩm, giá bán, thương hiệu, xuất xứ, quy cách, thành phần) từ website Long Châu.

Xử lý & Làm sạch dữ liệu (Transformation): Dùng thư viện Pandas (Python) để lọc dữ liệu trùng lặp, xử lý giá trị khuyết thiếu và chuẩn hóa cấu trúc các cột (price, thương hiệu, xuất xứ).

Trực quan hóa & Phân tích (BI & Reporting): Xây dựng Power BI Dashboard tương tác với các cột tính toán DAX (phân khúc giá, thống kê SKU) nhằm phục vụ phân tích thị trường.

📊 Các Insights & Phát hiện chính từ dữ liệu
Nghịch lý thị trường: Việt Nam dẫn đầu về tổng lượng sản phẩm (số lượng SKU lớn nhờ mạng lưới các nhà sản xuất nội địa), nhưng xét theo mật độ thương hiệu độc lập thì hãng ngoại Santen (Nhật Bản) lại đứng đầu trong phân khúc chuyên biệt.

Phân khúc giá chủ lực: Danh mục sản phẩm tập trung dày đặc ở phân khúc giá phổ thông và trung cấp (dưới 50k đến 500k VNĐ), đóng vai trò là "phễu" thu hút lượng khách hàng lớn cho hệ thống.

Đặc thù tuân thủ pháp luật (ETC vs. OTC): Ghi nhận tỷ lệ lớn sản phẩm ở trạng thái "cần tư vấn / liên hệ" (không hiển thị giá công khai), phản ánh đúng quy định quản lý nhà nước đối với thuốc kê đơn trên thương mại điện tử.

🛠️ Công nghệ sử dụng (Tech Stack)
Ngôn ngữ: Python (Pandas, Playwright)

Xử lý dữ liệu: CSV, ETL Pipeline, Data Cleaning

Trực quan hóa: Power BI Desktop (DAX, Power Query, Interactive Slicers)

Quản lý mã nguồn: Git & GitHub

Cam kết chỉ dùng học tập và nghiên cứu
