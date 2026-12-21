# Hướng dẫn sử dụng ClusterLab

## 1. Mở ứng dụng

- Bản đóng gói: nhấp đúp `ClusterLab.exe`. Lần đầu Windows SmartScreen có thể cảnh báo vì tệp chưa ký số, chọn **More info** rồi **Run anyway**.
- Từ mã nguồn: `python -m clusterlab.main` (có thể thêm đường dẫn tệp dữ liệu phía sau).

Cột trái là các bước làm việc, đánh số từ 1 đến 5. Bên phải có bốn thẻ: **Dữ liệu**, **Hội tụ**, **Elbow**, **Chỉ số**.

## 2. Nhập và chỉnh sửa dữ liệu

1. Bấm **Mở file CSV / TSV / JSON...**. Hộp thoại mở sẵn thư mục dữ liệu mẫu (`ba_cum.csv`, `khach_hang.csv`).
2. Thẻ **Dữ liệu** hiện bảng. Cột có tên giống mã định danh (id, ma_kh...) tự được bỏ chọn khỏi danh sách đặc trưng.
3. Sửa trực tiếp trên bảng, **Thêm dòng**, **Xóa dòng đang chọn**. **Hoàn tác** và **Làm lại** ghi rõ thao tác sẽ đảo ngược.

Mỗi lần dữ liệu đổi, kết quả phân cụm đang xem hết hiệu lực và phải chuẩn bị lại dữ liệu. Các lần chạy cũ vẫn được giữ để xuất.

## 3. Tiền xử lý

Chọn các đặc trưng số, cách xử lý ô thiếu (bỏ dòng, điền trung bình, điền trung vị), có bỏ dòng trùng hay không, và cách chuẩn hóa (không, Z-score, Min-Max, Robust). Bấm **Áp dụng tiền xử lý**; dòng báo cáo cho biết đã loại hoặc điền bao nhiêu.

## 4. Phân cụm

Đặt K, cách khởi tạo, `max_iter`, `tolerance`, seed và `n_init`, bấm **Chạy K-Means**. Thanh trạng thái báo vòng lặp và WCSS trong lúc chạy.

- Thẻ **Hội tụ**: kéo thanh trượt hoặc bấm **Phát** để xem tâm và nhãn ở từng vòng. Có thể đổi trục X, Y khi dữ liệu nhiều hơn hai đặc trưng.
- Thẻ **Chỉ số**: WCSS, Silhouette (N/A khi không xác định), số vòng, lý do dừng và bảng tâm cụm ở thang đo gốc.

## 5. Chọn K và so sánh

- **Khảo sát Elbow**: nhập K nhỏ nhất và lớn nhất (ít nhất 3 giá trị). Thẻ Elbow vẽ WCSS theo K và đánh dấu K gợi ý, hoặc báo không có điểm gãy rõ ràng.
- **So sánh**: chọn tham số (K, khởi tạo, seed, `n_init`...), nhập các giá trị cách nhau bởi dấu phẩy. Các tham số khác giữ nguyên; mỗi lần chạy một dòng trong thẻ Chỉ số.

## 6. Lưu kết quả

- **Xuất CSV**: mỗi bản ghi một dòng gồm mã dòng, cụm và giá trị gốc.
- **Xuất JSON**: cấu hình, chỉ số, tâm cụm, lịch sử WCSS và nhãn.
- **Bảng Elbow**, **Bảng so sánh**: xuất bảng số liệu của lần khảo sát Elbow hoặc lần so sánh gần nhất ra CSV.

## 7. Cấu hình

Giá trị mặc định nằm trong `configs/app_config.json`. Khi dữ liệu rất lớn, đặt `silhouette_sample_size` (ví dụ 2000) để Silhouette được ước lượng trên mẫu ngẫu nhiên thay vì toàn bộ điểm.
