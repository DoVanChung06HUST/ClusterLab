# PROJECT_CONTEXT.md — ClusterLab

**Bản bàn giao cho Codex — 2026-12-01.** Đọc cùng `AGENTS.md`. Đây là snapshot ngữ cảnh và thiết kế hiện tại, không phải source code đã triển khai. Cập nhật sau khi có code và kết quả thực tế.

## 1. Thông tin dự án và quyết định của nhóm

| Trường | Nội dung |
|---|---|
| Tên sản phẩm | ClusterLab |
| Đề tài chính thức | Xây dựng hệ thống phân cụm và trực quan hóa dữ liệu thông minh sử dụng thuật toán K-Means |
| Học phần | Lập trình hướng đối tượng (MI4090) |
| Đơn vị | Đại học Bách khoa Hà Nội — Khoa Toán–Tin |
| Nhóm chủ đề | Khoa học tính toán |
| Nhóm | 100; mã lớp 174373 |
| Giảng viên | TS. Vũ Thành Nam |
| Thành viên | Đỗ Văn Chung (202418855), Hoàng Đình Duy (MSSV trên bìa PDF có 10 chữ số; cần kiểm tra lại, không tự sửa) |
| Sản phẩm | Một ứng dụng desktop Windows, offline, không login/server; source Python OOP, một EXE, báo cáo, slide, UML, test, dữ liệu, README, minh chứng Git/AI |
| Mục tiêu | Hướng tới 10/10 bằng việc đáp ứng rubric với minh chứng thực tế, không chỉ tăng số lượng lớp/trang |

Người dùng (Chung) đã hiểu K-Means từ ML; mong muốn triển khai dự án OOP thực tế, có lộ trình và sản phẩm rõ. Hai người phát triển độc lập theo module và mỗi mục báo cáo chỉ một owner. Không làm hai phiên bản sản phẩm; GitHub để sau, khuyến nghị Git cục bộ có lịch sử thật từ đầu. Báo cáo Prism/LaTeX và slide PowerPoint cập nhật song song tiến độ. Chỉ viết phần Chung khi được yêu cầu; phần Duy để nguyên tiêu đề trống hoặc giao việc rõ ràng. Không ghi tỷ lệ đóng góp 55%/45% hay tỷ lệ khác.

### Nguồn đã đối chiếu

- `oop_ck.pdf`: bản báo cáo 75 trang PDF, gồm bìa + 4 trang mục lục + 70 trang đánh số nội dung. Nguồn chính cho yêu cầu và thiết kế. Trong file này, trang PDF = trang nội dung + 5. Chương 1: trang nội dung 1–30; Chương 2: 31–41; Chương 3: 42–57; Chương 4–8: 58–63; tham khảo 64–65; phụ lục 66–70.
- `Checklist_BTL_LTHDT_v2(2).xlsx`: sheet `Nhóm 02 người`, D6:D25 (20 tiêu chí), J5:N10 (bảng thiết kế/code, baseline/mở rộng), E30:F34 (thang điểm). Đây là rubric gốc, ưu tiên hơn bản tóm tắt Phụ lục A.
- `ClusterLab_Phan_cong_doc_lap.xlsx`: bảng phân công cuối, 2 sheet, 31 mục chính Chung + 22 Duy; không dùng các bảng phân công cũ có mục chung.
- Thông báo thêm của thầy trong chat: trình bày **Phân tích** (nghiệp vụ, actor, usecase, entity, business logic); **Thiết kế** (sơ đồ tương tác, sơ đồ lớp, phân lớp/tầng, OOP, mẫu thiết kế); **Đóng gói** (tổ chức code, đóng gói chương trình, dữ liệu, testcase). Yêu cầu trước đó cũng nhấn mạnh Git và minh chứng AI có trách nhiệm.
- Tài liệu cũ `main (4).pdf`, `clusterlab_start/requirements.md`, `clusterlab_chapter1/chapter01.tex`, các mockup/Excel cũ chỉ dùng tham khảo; không thay thế PDF mới. Có slide môn học OOP (UML, design pattern, interface...) trong Project ChatGPT, chưa phải tài liệu triển khai ClusterLab.
- Không có source app, repo Git, slide PPTX hoặc log chạy test/EXE được cung cấp để kiểm tra trong lần bàn giao này. Không xác nhận chúng không tồn tại bên ngoài; phải kiểm tra repo khi Codex tiếp nhận. File nguồn không tự xuất hiện trong Codex chỉ vì được nêu tên ở đây.

## 2. Trạng thái thực tế

| Phần | Trang in | Trạng thái từ PDF |
|---|---|---|
| Chương 1 (7 mục) | 1–30 | Có nội dung toàn bộ; UC01–06 được mở rộng ở 1.4, NFR có ca nghiệm thu, 1.5 có UC05–12; cần hợp nhất phần trùng, chuẩn hóa thuật ngữ. |
| Chương 2 (7 mục) | 31–41 | 2.1–2.4, 2.6–2.7 có nội dung; 2.5 của Duy trống. |
| Chương 3 (7 mục) | 42–57 | 3.1–3.4 có bản thiết kế; Hình 3.1 kiến trúc đã có; 3.4 có bảng lớp/quan hệ/bội số nhưng **chưa có hình Class Diagram**. 3.5–3.7 của Duy trống. |
| Chương 4 (6 mục) | 58 | Chỉ tiêu đề. |
| Chương 5 (7 mục) | 59 | Chỉ tiêu đề. |
| Chương 6 (7 mục) | 60 | Chỉ tiêu đề, chưa có minh chứng code. |
| Chương 7 (6 mục) | 61 | Chỉ tiêu đề, chưa có log test/thực nghiệm. |
| Chương 8 (6 mục) | 62–63 | 8.5 có bảng phân công và 12 UC; các mục còn lại trống. |
| Tham khảo | 64–65 | Một tài liệu Arthur & Vassilvitskii (2007), có trang tiêu đề trống bị tách. |
| Phụ lục A–E | 66–70 | A có checklist tóm tắt; B–E trống. |

Có **18/53 mục chính (~34%) có nội dung hoặc bản nháp**, không phải 34% code hay điểm. Bản nháp của Duy đã xuất hiện trong 1.4, 1.6; chưa xác nhận nghiệm thu hay mức đóng góp thực tế. Còn thiếu slide bản thực tế để kiểm tra; prompt 8 slide đầu đã được soạn trong chat.

Ưu tiên tiếp theo: chốt API dùng chung và UML Class Diagram → thiết kế 4 pattern với code → viết core độc lập và test → Duy phát triển module dữ liệu/GUI → tích hợp → kiểm thử và đóng gói → cập nhật báo cáo/slide. Không tiếp tục viết dài lý thuyết khi chưa triển khai.

## 3. Phạm vi, nghiệp vụ và giao diện dự kiến

Một actor `User` (sinh viên, giảng viên, người phân tích dữ liệu). Chung và Duy là người phát triển, không phải actor. Không tài khoản, phân quyền, máy chủ. Dữ liệu bảng có đặc trưng định lượng. K-Means tính trên tất cả d chiều được chọn; scatter plot 2D dùng hai cột đã chọn để hiển thị, không chạy lại trên hai cột; nếu d=1 dùng biểu diễn một trục. Tâm và chỉ số thuộc không gian đã tiền xử lý; khi hiển thị tâm ở thang gốc cần phép biến đổi ngược và ghi rõ thang đo.

Luồng điển hình: nhập CSV/JSON → preview/confirm → chỉnh sửa/clean → chọn đặc trưng số có thứ tự → chuẩn hóa hoặc giữ nguyên → tạo `PreparedDataset` → cấu hình K-Means → phân cụm → xem lịch sử hội tụ, chỉ số, Elbow, so sánh → lưu lịch sử/xuất. Không ép mọi chức năng theo trình tự cứng; các tiền điều kiện quyết định thao tác hợp lệ. Mockup dự kiến: sidebar Dữ liệu, Tiền xử lý, Cấu hình/Phân cụm, Hội tụ, Đánh giá, So sánh, Lịch sử/Xuất; bảng dữ liệu, scatter plot màu theo cụm, tâm, điều khiển vòng lặp, WCSS/Silhouette, Elbow chart. Đây là ý tưởng GUI, không phải screenshot sản phẩm.

**Input:** CSV/JSON, đặc trưng, phương án làm sạch/chuẩn hóa, k, init, max_iter, tolerance, seed. **Output:** n nhãn theo ID, K tâm, WCSS, Silhouette hoặc N/A, lịch sử vòng lặp, số vòng lặp, lý do dừng, thời gian, kết quả Elbow/so sánh, tệp xuất.

### 3.1. Use Case — 12 chức năng

| Mã | Owner code | Chức năng / điều kiện / kết quả | API controller dự kiến |
|---|---|---|---|
| UC01 | Duy | Nhập CSV có header hoặc JSON mảng object; giữ thứ tự, missing; kiểm tra cột duy nhất, ≥1 bản ghi; preview, chỉ thay Dataset khi xác nhận; hủy/lỗi giữ trạng thái cũ. | `DataController.import_data` |
| UC02 | Duy | Thêm/sửa/xóa theo ID ổn định; Command lưu đủ dữ liệu đảo ngược; Undo/Redo; thao tác mới sau Undo xóa redo; lỗi/hủy không sửa trạng thái. | `edit_data`, `undo`, `redo` |
| UC03 | Duy | Phát hiện missing, nonfinite, sai kiểu; báo cột/ID/loại lỗi; drop/fill/sửa theo lựa chọn; preview/confirm; giữ ID, không ghi đè nguồn, còn ≥1 dòng. | `clean_data` |
| UC04 | Duy | Chọn ≥1 cột số hữu hạn, không trùng, thứ tự rõ; tạo X n×d và ánh xạ ID; từ chối cột lỗi. | `select_features` |
| UC05 | Duy | None/Min-Max/Z-Score (StandardScaler); cột hằng →0; kiểm tra X hữu hạn sau biến đổi; lưu tham số, giữ ID/thứ tự; tạo PreparedDataset khi xác nhận. | `normalize` |
| UC06 | Duy | Lưu/truy xuất lần chạy theo run_id; xuất kết quả đã chọn với đúng snapshot dữ liệu, cấu hình, nhãn, tâm, chỉ số, biểu đồ nếu hỗ trợ; lỗi ghi/hủy không báo thành công giả. | `export_result` (API lưu riêng cần chốt) |
| UC07 | Chung | Có PreparedDataset; validate k, init, max_iter, tolerance, seed; tạo config hợp lệ. | `ClusteringController.configure` |
| UC08 | Chung | Khởi tạo, gán, cập nhật, xử lý cụm rỗng, snapshot, dừng; kết quả hợp lệ hoặc lỗi; max_iter không đồng nghĩa hội tụ. | `run` |
| UC09 | Chung | Nhận snapshot qua Observer hoặc truy lịch sử; tua tiến/lùi đúng trạng thái, không chạy lại; chỉ số ngoài phạm vi báo lỗi. | `get_iteration` |
| UC10 | Chung | Dải K hợp lệ, ít nhất 3 giá trị để tìm điểm khuỷu; khảo sát trên cùng dữ liệu/cấu hình; trả điểm WCSS, K gợi ý hoặc None; không ghi đè kết quả chính. | `suggest_k` |
| UC11 | Chung | Đánh giá đúng dữ liệu của run; WCSS và Silhouette có điều kiện; N/A kèm lý do; không sửa phân hoạch. | `evaluate` |
| UC12 | Chung | ≥2 cấu hình/run; thay một yếu tố, giữ các yếu tố khác; trả WCSS, Silhouette, vòng lặp, thời gian, stop_reason; không so WCSS trực tiếp khác thang đo. | `compare` |

Các phương thức là tên thiết kế, chưa phải khai báo thực tế. Nguồn: PDF 1.4–1.5, 3.2.5, 3.4.3.

### 3.2. Business Rules (BR01–BR16)

| BR | Quy tắc | Điểm thực thi dự kiến |
|---|---|---|
| 01 | CSV header hoặc JSON array of records hợp lệ; từ chối tệp lỗi. | DataController.import_data / reader |
| 02 | Dataset nhập và dữ liệu sau làm sạch không rỗng. | import_data, clean_data |
| 03 | Đặc trưng phân cụm là số hữu hạn. | select_features |
| 04 | Xử lý missing/invalid trước khi tạo ma trận phân cụm. | clean_data / select_features |
| 05 | Undo/Redo thêm/sửa/xóa; lệnh mới sau Undo xóa redo. | edit_data, undo, redo |
| 06 | ≥1 đặc trưng, không trùng, giữ thứ tự. | select_features |
| 07 | Min-Max/Z-Score tránh chia 0, cột hằng ánh xạ 0. | normalize |
| 08 | Xuất đúng ID/config/snapshot của run; đổi dữ liệu làm kết quả hiện tại stale, không xóa lịch sử. | export_result |
| 09 | k nguyên, 1≤k≤n và ≤ số vector phân biệt. | ClusteringController.configure / engine validation |
| 10 | max_iter nguyên dương. | configure |
| 11 | tolerance hữu hạn ≥0; init và seed hợp lệ. | configure |
| 12 | Gán vào tâm gần nhất, hòa chọn chỉ số nhỏ nhất. | KMeansEngine.assign_labels |
| 13 | Tâm ở bước update là trung bình các điểm của cụm không rỗng. | update_centroids |
| 14 | Cụm rỗng xử lý hữu hạn, không có kết quả hợp lệ thì báo lỗi. | handle_empty_clusters |
| 15 | Silhouette chỉ khi 2≤K_actual≤n−1, nếu không N/A kèm lý do. | evaluate / ClusterEvaluator |
| 16 | So sánh cùng nguồn và đặc trưng; kiểm soát tham số; không so WCSS trực tiếp khác thang đo. | compare / ExperimentRunner |

BR01–08 Duy, BR09–16 Chung. Viết test cho tất cả BR, tránh chỉ kiểm tra trên GUI.

### 3.3. Yêu cầu phi chức năng (NFR-01–06)

- **NFR-01 — đúng và nhất quán:** n ID/d tên đặc trưng; n assignments, K cụm không rỗng; labels 1..K; WCSS và snapshot cuối khớp; Silhouette N/A đúng; giữ lịch sử theo dữ liệu gốc. Ca mẫu X=[0,2,8,10], phân hoạch {0,2}/{8,10}: tâm 1,9, WCSS=4 (nhãn đổi thứ tự được chấp nhận); xóa R02 thì xuất đúng các ID còn lại; k=1 cho N/A.
- **NFR-02 — ổn định/xử lý lỗi:** validate trực tiếp controller/service, không chỉ GUI; import hỏng giữ dataset cũ; clean hết dòng báo lỗi; file export không ghi được báo thất bại; k=0/tolerance nonfinite bị từ chối; phân biệt converged/max_iter/error.
- **NFR-03 — tái lập:** lưu dữ liệu/ID/revision/đặc trưng, tiền xử lý, config, seed, nhãn/tâm/chỉ số/history/stop_reason; test cùng input, môi trường, seed (ví dụ K=3, max_iter=100, tol=0.001, seed=42) cho kết quả nhất quán. Dung sai kiểm thử riêng với tolerance dừng.
- **NFR-04 — dễ dùng/theo dõi:** trạng thái chưa sẵn sàng, running, converged, max_iter, failed; đúng ngữ cảnh run và đặc trưng; GUI responsive với tác vụ nền; tua snapshot đúng labels/centroids/WCSS.
- **NFR-05 — mở rộng/kiểm thử:** thay initializer, reader, observer, repository qua interface; nghiệp vụ test độc lập GUI. Rubric ≥20 test chia đều.
- **NFR-06 — triển khai:** EXE Windows không cần cài Python riêng, dùng đường dẫn tài nguyên tương đối phù hợp; kiểm chứng chính EXE bàn giao trên máy khác, nhập dữ liệu mẫu → phân cụm → xem biểu đồ → xuất, thử chuyển thư mục; ghi môi trường và kết quả thật.

Nguồn: PDF mục 1.4.2 và bảng 1.13–1.21, trang 12–18.

## 4. Cơ sở toán học và hành vi thuật toán

- X là ma trận số n×d, tập đối tượng được phân biệt theo chỉ số/row_id kể cả khi vector trùng. K cụm là phân hoạch tập chỉ số {1,...,n}. Khoảng cách Euclid D(x,y)=sqrt(sum((x_r-y_r)^2)); gán tâm dùng bình phương để khỏi tính sqrt. WCSS J=sum_i ||x_i−mu[label_i]||². Cập nhật tâm là trung bình; gradient 2*sum(mu−x_i), Hessian 2*|C_j|*I xác định dương khi cụm không rỗng.
- Lloyd: validate → init K tâm khác nhau → assign theo argmin khoảng cách (hòa chỉ số nhỏ nhất) → update tâm → xử lý empty → WCSS và lưu snapshot → kiểm tra dừng → lặp hoặc trả result. Chỉ số snapshot dự kiến bắt đầu từ vòng 1 (quy ước cụ thể cần chốt); snapshot phải nhất quán. Lịch sử không phụ thuộc observer.
- Random: chọn K vector phân biệt, không hoàn lại (khác với lấy K index có thể trùng tọa độ). K-Means++: chọn điểm đầu ngẫu nhiên từ các dòng, chọn tiếp theo xác suất D_i²/sum D² với D_i là khoảng cách tới tâm gần nhất, cập nhật D² nhỏ nhất sau mỗi lần chọn; tổng 0 khi chưa đủ K là lỗi/chính sách xử lý rõ ràng. Dùng `numpy.random.Generator` từ seed theo hợp đồng, không global RNG; k-means++ không đảm bảo tối ưu toàn cục.
- Empty-cluster: dự kiến tái khởi tạo tâm rỗng tại điểm xa nhất so với tâm cụm hiện tại, tránh trùng tọa độ các tâm giữ lại; xử lý từng cụm, gán lại và giới hạn lần thử; nếu không đủ K cụm hợp lệ thì lỗi. Cần chốt chính xác thứ tự, cách phá hòa, vòng thử, cập nhật tâm sau repair và snapshot cuối; không tự coi mọi bước repair đều đơn điệu WCSS.
- Dừng khi nhãn không đổi hoặc max_j ||mu_j_new−mu_j_old||≤tolerance hoặc chạm max_iter. Hai điều kiện đầu là hội tụ theo tiêu chuẩn, thứ ba là giới hạn. Sau dừng, gán nhãn theo tâm cuối nếu cần; đồng bộ WCSS/history; nếu gán lại gây empty phải theo chính sách repair/error. Tâm có thể chưa là trung bình nhãn cuối khi dừng sớm, BR13 áp dụng tại bước cập nhật. Không giấu điều này. Phân biệt `labels_unchanged`, `tolerance`, `max_iter` (tên enum đề xuất, chưa chốt). 
- WCSS không tăng trong Lloyd chuẩn (không có bước repair tùy tiện); hữu hạn phân hoạch với quy tắc hòa xác định, không đảm bảo tối ưu toàn cục.
- Silhouette: a(i)=trung bình Euclid tới các điểm khác cùng cụm; b(i)=min trung bình Euclid tới từng cụm khác; s=(b−a)/max(a,b); singleton hoặc a=b=0 →0; S=mean(s), trong [-1,1]. Toàn tập chỉ tính khi 2≤K_actual≤n−1, ngoài điều kiện trả None + reason.
- Elbow: chạy từng K trong dải hợp lệ, cùng X/config policy/seed; ≥3 điểm để detect; WCSS tối ưu toàn cục không tăng theo K, thực tế có thể không đơn điệu do nghiệm cục bộ. Gợi ý K chỉ khi có điểm khuỷu rõ, không ép chọn. **Thuật toán phát hiện điểm gãy chưa chốt**, cần đề xuất quy tắc định lượng, test trên đường rõ/không rõ/flat/nonmonotonic; có thể dùng khoảng cách chuẩn hóa đến dây cung và threshold như phương án, không coi đã quyết định.
- Experiment: khảo sát K/init/scaling/seed trên cùng nguồn và feature order; giữ cố định yếu tố khác, có thể nhiều seed chung giữa các phương án. WCSS khác scale chỉ hiển thị theo không gian riêng, không xếp hạng trực tiếp. Không ghi đè run chính.
- Tiền xử lý Duy: Min-Max=(x−min)/(max−min); Z-Score=(x−mean)/std, cột hằng=0; lưu offset/scale/constant mask. Chương 2.5 chưa viết; cách tính std (đề xuất population ddof=0 phù hợp NFR variance=1), missing policy, chuẩn hóa trên dữ liệu nào, phép inverse cột hằng cần xác nhận.
- Độ phức tạp: khoảng cách O(d); assignment O(nKd); update cộng dồn O(nd+Kd); Lloyd O(TnKd); K-Means++ giữ nearest distance O(nKd); WCSS O(nd); Silhouette chính xác O(n²d); Elbow O(nd*sum_r T_r K_r) chưa tính init/restarts. Bộ nhớ X O(nd), tâm O(Kd), nhãn O(n), distance matrix O(nK) nếu lưu, history O(T(n+Kd)), silhouette full O(n²) hoặc tính theo block. Lưu ý triển khai NumPy broadcasting có thể tạo tạm n×K×d; chọn cách tính phù hợp và đo thực tế.

### 4.1. Dữ liệu test tính tay sẵn có

Ví dụ PDF 2.3.4: A(1,2), B(2,3), C(3,2), D(7,8), E(8,9), F(9,8); K=2, tâm khởi tạo (1,2),(7,8). Sau gán: ABC/DEF. Bình phương khoảng cách ban đầu theo hai tâm: A(0,72), B(2,50), C(4,52), D(72,0), E(98,2), F(100,4). J0=12. Tâm mới (2,7/3),(8,25/3), J1=16/3≈5.3333; vòng kế nhãn/tâm ổn định. Dùng fixed initializer (test double) để kiểm tra đúng phân hoạch, không phụ thuộc ngẫu nhiên. Nhãn có thể hoán vị khi test ngẫu nhiên nếu phân hoạch và tâm vẫn khớp.

## 5. Kiến trúc ba tầng và package

| Tầng | Trách nhiệm | Thành phần |
|---|---|---|
| Presentation | Tiếp nhận thao tác, hiển thị, Qt worker/signal, biểu đồ; không cài đặt công thức. | MainWindow, ClusteringWorker, QtIterationObserver, views/visualization |
| Business Logic | Điều phối UC, validate BR, tiền xử lý, phân cụm, đánh giá. | DataController, DataPreprocessor, CommandHistory, ClusteringController, KMeansEngine, initializers, ClusterEvaluator, ElbowAnalyzer, ExperimentRunner |
| Data Access | Đọc/ghi/chuyển đổi tệp, kho kết quả, cấu hình. | CSVReader, JSONReader, ResultExporter, InMemoryResultRepository |
| Shared (package xuyên tầng, không phải tầng thứ tư) | Models, interface, exceptions độc lập GUI/IO cụ thể. | PreparedDataset, KMeansConfig, ClusteringResult, DatasetReader, ResultRepository, ... |

Chiều gọi: GUI → controller → service; service/controller gọi interface IO; concrete IO implement interface shared; `main.py` composition root tạo/wire dependency. Qt signal đưa cập nhật về GUI thread. Không import concrete GUI/IO từ core. Các lớp thực thi khởi tạo tại composition root khi thích hợp (ReaderCreator có factory method thực sự).

```text
ClusterLab/
  src/clusterlab/
    main.py
    presentation/                 # Duy
      main_window.py
      workers/
      views/
      visualization/
    business/
      controllers/
        data_controller.py        # Duy
        clustering_controller.py  # Chung
      clustering/                 # Chung
        kmeans_engine.py
        initialization/
        convergence/
      evaluation/                 # Chung
        cluster_evaluator.py
        elbow_analyzer.py
        experiment_runner.py
      preprocessing/              # Duy
        data_preprocessor.py
        commands/
    data_access/                  # Duy
      readers/
      exporters/
      repositories/
    shared/
      models/                     # Chung điều phối; Duy xác nhận model dữ liệu
      interfaces/                 # Chung điều phối
      exceptions/                 # Duy chủ trì
  datasets/
  configs/
  tests/
    test_clustering/              # Chung
    test_data/                    # Duy
    test_integration/             # Duy điều phối, cả hai cung cấp ca
  docs/
  requirements.txt
  README.md
  .gitignore
  AGENTS.md
  PROJECT_CONTEXT.md
```

Cây trên theo PDF 3.2.3–3.2.4, bổ sung hai file bàn giao ở root. `__init__.py`, `pyproject.toml`, file cụ thể và cấu hình build cần tạo phù hợp thực tế (chưa có bằng chứng đã tồn tại). Không dùng tên package cũ `business.controllers.clustering` thay cho module `clustering_controller.py` trong PDF mới.

## 6. Mô hình miền và interface chung

### 6.1. 20 mô hình từ Chương 1.6 và 3.4.2

| # | Model | Thuộc tính/ý nghĩa và ràng buộc |
|---|---|---|
| 1 | Dataset | `dataset_id`, `revision`, `source`, `features`, `rows`; ID dòng và tên cột duy nhất; thay đổi dữ liệu tăng revision, không tái sử dụng revision cũ sau undo/redo nếu làm nhầm run. |
| 2 | DataRow | `row_id`, `values`; ID ổn định, giá trị theo thứ tự cột. |
| 3 | Feature | `name`, `data_type`; kiểu cột chỉ là gợi ý, vẫn validate giá trị. |
| 4 | FeatureSelection | `feature_names`; không trùng, đúng thứ tự, tồn tại trong Dataset. |
| 5 | CleaningOptions | `missing_policy`, `invalid_policy`, `fill_values`; chính sách rõ, tái lập được. |
| 6 | CleaningReport | `removed_ids`, `replaced_count`, `remaining_count`; yêu cầu UC03 còn cần chi tiết cột/ID/loại lỗi, bổ sung cấu trúc thích hợp khi chốt. |
| 7 | ScalingOptions | `method`; none/minmax/zscore (tên enum đề xuất). |
| 8 | ScalingParameters | `offsets`, `scales`, `constant_mask`; theo thứ tự feature, cột hằng xử lý riêng. |
| 9 | PreparedDataset | `dataset_id`, `revision`, `X`, `row_ids`, `feature_names`, `scaling_method`, `scaling_parameters`; bản chụp độc lập. |
| 10 | ExportRequest | `run_id`, `path`, `format`, `contents`; validate run, nội dung, đích. |
| 11 | KMeansConfig | `k`, `init_method`, `max_iter`, `tolerance`, `seed`. |
| 12 | Centroid | `coordinates`; vector d chiều đúng không gian đặc trưng. |
| 13 | Cluster | `cluster_id`, `centroid`, `member_ids`; ≥1 member, khớp assignments. |
| 14 | ClusterAssignment | `row_id`, `cluster_id`; một assignment cho mỗi ID. |
| 15 | IterationSnapshot | `iteration`, `labels`, `centroids`, `wcss`; độc lập, nhất quán. |
| 16 | ClusteringResult | `run_id`, `prepared_dataset`, `config`, `clusters`, `assignments`, `history`, `wcss`, `stop_reason`, `elapsed_time`; gốc truy vết lần chạy. |
| 17 | EvaluationResult | `run_id`, `wcss`, `silhouette`, `reason`; None + lý do khi N/A. |
| 18 | ElbowPoint | `k`, `wcss`, `run_id`; truy vết run tương ứng. |
| 19 | ElbowResult | `points`, `suggested_k` (nullable), `runs`. |
| 20 | ExperimentResult | `runs`, `evaluations`, `varied_parameter`; nối đánh giá theo run_id. |

1–10 thuộc phân hệ dữ liệu, 11–20 thuộc thuật toán. Đây là **mô hình miền, gồm cả entity/value object/config**, không khẳng định đủ 15 entity theo nghĩa chặt. `ExperimentConfig` được đề xuất thêm tại 3.3.10, chứa cặp PreparedDataset/KMeansConfig và varied_parameter; không tự tính thành entity thứ 21. Rà soát định danh/vòng đời/trách nhiệm thực chất với rubric trước khi tự đánh giá; không thêm class vô nghĩa.

### 6.2. Contract tích hợp cần giữ

```text
PreparedDataset:
  dataset_id: str; revision: int
  X: ndarray, shape (n,d), n>=1,d>=1, finite numeric
  row_ids: tuple[str,...], length n, unique
  feature_names: tuple[str,...], length d, unique, ordered
  scaling_method: str
  scaling_parameters: ScalingParameters | None
KMeansConfig:
  k: int; init_method: str/enum; max_iter: int; tolerance: float; seed: int
IterationSnapshot:
  iteration: int; labels: ndarray (n,), public 1..K
  centroids: ndarray (K,d); wcss: float (finite, >=0)
ClusteringResult:
  run_id: str; prepared_dataset: PreparedDataset; config: KMeansConfig
  clusters: tuple[Cluster,...]; assignments: tuple[ClusterAssignment,...]
  history: tuple[IterationSnapshot,...]; wcss: float
  stop_reason: str/enum; elapsed_time: float
  # derived: n_iterations, converged (định nghĩa cần chốt)
```

Luồng: DataController/DataPreprocessor tạo `PreparedDataset` → ClusteringController.run(dataset,config) → `ClusteringResult` → evaluate/suggest/compare → GUI/Export. Không gán kết quả cũ vào dataset mới khi sửa dữ liệu/feature/scaling. `dataset_id+revision` chưa đủ để phân biệt các phương án preprocessing trên cùng revision; đề xuất thêm fingerprint/preparation identity hoặc so sánh nội dung snapshot đúng cách, không tự thay đổi hợp đồng mà chưa báo Duy. NFR yêu cầu lưu thông tin làm sạch nhưng model hiện chưa có trường provenance tương ứng; cần chốt bổ sung. NumPy array phải copy/read-only tại ranh giới; lịch sử, tâm, member_ids, labels phải nhất quán và không alias mutable state. Thời gian thực thi dự kiến tính giây, cần thống nhất phạm vi đo.

### 6.3. Interface (UML stereotype interface, Python ABC dự kiến)

| Interface | API | Implementations / ghi chú |
|---|---|---|
| CentroidInitializer | `initialize(X, k, rng) -> ndarray` (K,d) | RandomInitializer, KMeansPlusPlusInitializer; không trùng tâm, validate shape/finite. |
| IterationObserver | `on_iteration(snapshot) -> None` | QtIterationObserver (Duy, ở presentation), có thể có observer test; snapshot độc lập. |
| DatasetReader | `read(path) -> Dataset` | CSVReader, JSONReader; ngoại lệ cụ thể. |
| ResultRepository | `save(result)`, `get(run_id)`, `list_all()` | InMemoryResultRepository; get trả ClusteringResult hoặc không có; kiểu return save và duplicate policy chưa chốt. |
| EditCommand | execute/undo (API chi tiết Duy chốt), redo thông qua execute nếu phù hợp | AddRowCommand, UpdateRowCommand, DeleteRowCommand. |
| ReaderCreator | factory method tạo DatasetReader; tên method/chữ ký chưa chốt | CSVReaderCreator, JSONReaderCreator; đây là abstract creator, không chỉ là if/else factory đơn giản. |

### 6.4. Classes của phân hệ thuật toán (PDF 3.4.3–3.4.9)

```text
ClusteringController
  _engine: KMeansEngine; _evaluator: ClusterEvaluator
  _elbow_analyzer: ElbowAnalyzer; _experiment_runner: ExperimentRunner
  _repository: ResultRepository
  configure(config, dataset) -> KMeansConfig
  run(dataset, config) -> ClusteringResult
  get_iteration(run_id, index) -> IterationSnapshot
  suggest_k(dataset, k_range, config) -> ElbowResult
  evaluate(dataset, result) -> EvaluationResult
  compare(experiment_config) -> ExperimentResult
KMeansEngine
  _initializers; _observers
  fit(dataset, config) -> ClusteringResult
  assign_labels(X, centroids)
  update_centroids(X, labels, k)
  handle_empty_clusters(X, labels, centroids)
  compute_wcss(X, labels, centroids)
  check_convergence(old_state, new_state, tolerance)
  subscribe(observer); unsubscribe(observer); _notify(snapshot)
ClusterEvaluator
  compute_wcss(X, labels, centroids)
  compute_silhouette(X, labels)
  evaluate(dataset, result) -> EvaluationResult
ElbowAnalyzer
  _engine: KMeansEngine
  analyze(dataset, k_range, config) -> ElbowResult
  detect_elbow(points); _validate_range(dataset, k_range)
ExperimentRunner
  _engine: KMeansEngine; _evaluator: ClusterEvaluator
  run(experiment_config) -> ExperimentResult
  _validate_experiment(experiment_config); _summarize(runs, evaluations)
```

Các chữ ký ở trên lấy từ thiết kế PDF và nội dung đã thống nhất trong chat, chưa phải API đã chạy. Tách công thức WCSS chung để engine/evaluator không lặp logic. Controller ủy quyền chứ không chứa công thức. `evaluate(dataset,result)` giữ chữ ký dự kiến và validate dữ liệu đúng run; có thể dùng `result.prepared_dataset` làm nguồn chuẩn. `configure(config,dataset)` nhận dataset để validate k. Các lần fit độc lập, không dùng chung mutable state giữa lần chạy/experiment; chốt lifecycle observer và repository trước khi tích hợp.

### 6.5. Classes dữ liệu/GUI (Duy xác nhận)

DataController, DataPreprocessor, DatasetReader, CSVReader, JSONReader, ReaderCreator, CSVReaderCreator, JSONReaderCreator, EditCommand, AddRowCommand, UpdateRowCommand, DeleteRowCommand, CommandHistory, ResultRepository, InMemoryResultRepository, ResultExporter, MainWindow, ClusteringWorker, QtIterationObserver. Không coi các lớp này đã cài đặt; chữ ký chi tiết DataController/command/exporter/worker còn thiếu, Duy cần thiết kế.

### 6.6. UML quan hệ dự kiến (bảng 3.16–3.17)

| Quan hệ | Các cặp |
|---|---|
| Association | MainWindow→DataController/ClusteringController; ClusteringController→Engine/Evaluator/ElbowAnalyzer/ExperimentRunner/ResultRepository; ElbowAnalyzer→KMeansEngine; ExperimentRunner→KMeansEngine/ClusterEvaluator; DataController→DataPreprocessor/ResultExporter; ClusteringResult→PreparedDataset/KMeansConfig; ExperimentResult→ClusteringResult |
| Aggregation | KMeansEngine o-- CentroidInitializer/IterationObserver; CommandHistory o-- EditCommand |
| Composition | MainWindow *-- ClusteringWorker; DataController *-- CommandHistory; Dataset *-- DataRow/Feature; ClusteringResult *-- Cluster/ClusterAssignment/IterationSnapshot; Cluster *-- Centroid; ElbowResult *-- ElbowPoint |
| Dependency | ClusteringWorker→ClusteringController; KMeansEngine→IterationSnapshot/ClusteringResult; DataController→ReaderCreator; ReaderCreator→DatasetReader |
| Realization | RandomInitializer/KMeansPlusPlusInitializer→CentroidInitializer; QtIterationObserver→IterationObserver; CSVReader/JSONReader→DatasetReader; AddRowCommand/UpdateRowCommand/DeleteRowCommand→EditCommand; InMemoryResultRepository→ResultRepository |
| Generalization | CSVReaderCreator/JSONReaderCreator→ReaderCreator |

Bội số dự kiến: Dataset–DataRow/Feature 1–1..*; ClusteringResult–PreparedDataset/KMeansConfig *–1; ClusteringResult–Cluster/ClusterAssignment/IterationSnapshot 1–1..* (K/n/lịch sử thực tế); Cluster–Centroid 1–1; Engine–Observer 1–0..*; ElbowResult–ElbowPoint 1–1..*. Cần xác nhận ownership/lifetime để chọn composition/aggregation đúng bản chất (worker có thể là 0..1 nếu tạo theo run). Interface realization vs generalization tùy stereotype UML; Python ABC có inheritance thật. Bổ sung liên kết còn thiếu cho model và các luồng thực tế sau khi code. **Hiện chưa có hình Class Diagram thực sự**. Đề xuất vẽ tổng thể package/lớp cốt lõi, chi tiết thuật toán, chi tiết data/GUI, chi tiết shared models; giữ cùng tên và bội số; dùng PlantUML/Mermaid/TikZ có thể chỉnh sửa. Sơ đồ phải đọc được, không bắt buộc ép tất cả vào một trang.

## 7. Design Pattern — phần thiết kế kế tiếp

| Pattern | Owner | Roles dự kiến | Minh chứng cần có |
|---|---|---|---|
| Strategy | Chung | Context KMeansEngine; Strategy CentroidInitializer; ConcreteStrategy RandomInitializer/KMeansPlusPlusInitializer. | Đổi strategy qua hợp đồng, không sửa vòng Lloyd; test fixed initializer/seed. |
| Observer | Chung | Subject KMeansEngine, Observer IterationObserver, concrete QtIterationObserver, IterationSnapshot payload. | subscribe/unsubscribe/notify, snapshot độc lập, không GUI dependency; test observer ghi nhận và no-observer. |
| Factory Method | Duy | Product DatasetReader, ConcreteProduct CSVReader/JSONReader; Creator ReaderCreator, ConcreteCreator CSVReaderCreator/JSONReaderCreator. | Factory method được override; thay reader mà pipeline giữ nguyên; không chỉ if/else gắn nhãn pattern. |
| Command | Duy | Command EditCommand, ConcreteCommand Add/Update/DeleteRowCommand, Receiver Dataset hoặc data service, Invoker CommandHistory. | execute/undo/redo, giữ ID, redo invalidation, failure atomicity; chốt receiver theo thiết kế Duy. |

Chương 4 chưa viết. Mục 4.1, 4.2, 4.6 Chung; 4.3–4.5 Duy. Mỗi người chứng minh mở rộng chức năng/lớp mới bằng code thật (ví dụ thêm chiến lược khởi tạo và thêm concrete reader/command theo hợp đồng, chỉ chọn khi phù hợp phạm vi); lưu diff/commit/test. Một bản EXE cuối, không cần hai release. Cần thiết kế 6 Sequence/Activity Diagram dự kiến (3 mỗi phân hệ, rubric ít nhất 4/2 mỗi người): đề xuất UC01 import, UC02 Undo/Redo, UC03–05 preparation; UC08 K-Means, UC09 Observer, UC10/12 Elbow/experiment. Duy chịu trách nhiệm mục 3.6, Chung cung cấp trace của code thuật toán. Số/tên sơ đồ chưa chốt, không bịa luồng gọi.

## 8. Checklist chấm điểm và truy vết minh chứng

Nguồn: Excel chính thức, sheet `Nhóm 02 người`, dòng 6–25; dưới đây diễn đạt ngắn gọn đầy đủ yêu cầu. Mỗi nhóm 2 điểm, 4 tiêu chí. A=1, B=.75, C=.5, D=.25, F=0; tổng điểm chữ quy đổi trên 20 rồi chia 2 ra thang 10. Phụ lục A đang là bảng định vị, chưa tự đánh giá A. Mục tiêu nội bộ không thay thế ngưỡng rubric.

| # | Yêu cầu của giảng viên | Minh chứng phải có / mục báo cáo |
|---|---|---|
| 1 | Bài toán, actor, ≥8 UC chia đều, khớp hàm điều khiển code. | 12 UC; 1.1–1.5, 3.2.5, 6.3–6.4; code/test controller. |
| 2 | ≥15 lớp thực thể dùng chung, giải thích từng thuộc tính từ code. | 1.6, 3.3–3.4; rà soát phân loại entity/value/config; code model thực tế. |
| 3 | ≥8 quy tắc nghiệp vụ, cài trong cả hai phân hệ. | 16 BR; 1.7, 6.3–6.4, test mỗi BR. |
| 4 | Tách giao diện và xử lý theo tác nhân/ranh giới. | 1.3–1.4, 3.1, 3.7, test core không GUI. |
| 5 | Class Diagram tổng thể ≥16 lớp, khớp class/attribute/method cả nhóm. | 3.4, hình UML thực tế + mã nguồn. |
| 6 | Đúng kế thừa, thực thi, kết tập, hợp thành, phụ thuộc, nhất là giữa phân hệ. | 3.4–3.5, code + ownership/lifecycle. |
| 7 | ≥4 Sequence/Activity Diagram, mỗi thành viên 2, đúng thứ tự gọi hàm. | 3.6; mục tiêu 6, 3/người; đối chiếu trace thật. |
| 8 | ≥3 tầng, module rõ, package/chiều gọi đúng. | 3.1–3.2, 6.2; tree và import. |
| 9 | ≥3 design pattern phù hợp, mỗi thành viên 1–2; giải thích lý do. | 4.1–4.4; 4 mẫu, 2/người. |
| 10 | Vai trò các lớp trong pattern, cả hai đối chiếu interface/class thực tế. | 4.1–4.5, phụ lục B. |
| 11 | Phối hợp đúng qua đa hình, ủy quyền, khởi tạo xuyên suốt. | 4.5, 6.5; code và test thay thế. |
| 12 | Đánh giá hiệu quả; cả hai thực hành mở rộng lớp/chức năng ngay trên code. | 4.6, 5.7; diff/commit/test baseline→extension. |
| 13 | Đóng gói/trừu tượng hóa, che giấu thuộc tính, validate giao tiếp. | 5.1–5.2; class có invariant và test. |
| 14 | Kế thừa/đa hình, lớp cơ sở/interface, override, thay thế lớp cha. | 5.3–5.4; concrete classes, test thay thế. |
| 15 | Mỗi lớp một trách nhiệm, interface tinh gọn, coding convention thống nhất. | 5.5–5.6; review và code. |
| 16 | Tích hợp qua interface, dễ thay đổi/mở rộng không phá phần kia. | 3.3, 5.7, 6.5; integration tests. |
| 17 | Tích hợp hai mã nguồn, một tệp thực thi, đường dẫn tương đối, chạy máy khác. | 8.1; EXE + log Windows máy khác. |
| 18 | Dữ liệu mẫu liên thông, ≥20 test case chia đều. | 7.1–7.4; mục tiêu 40; phụ lục C và test output. |
| 19 | Ngoại lệ thống nhất, config tách riêng, Git phân nhánh, ≥20 commit chia đều. | 6.6, 8.3, phụ lục D; mục tiêu 40+ commit thật. |
| 20 | Báo cáo, README, demo, thuyết trình, cả hai hiểu thiết kế/code nhau. | 8.2, 8.4–8.6, slide, kịch bản, review chéo. |

Bảng bổ trợ của thầy J:N: Module 1.0 baseline (sơ đồ lớp, quan hệ, nguyên lý và class/method); Module 1.1 mở rộng từ 1.0 (kế thừa, đa hình, override); pattern 1/2 (vai trò, cơ chế, interface/concrete code); kiến trúc đóng gói (package, config, unit tests). Người dùng chỉ muốn một phiên bản sản phẩm, nên lưu các mốc phát triển và bằng chứng mở rộng thực chất; không bỏ yêu cầu rubric này. Nếu giảng viên bắt buộc cách trình bày cụ thể, hỏi lại thầy trước nộp.

Mẫu bảng truy vết nên duy trì trong docs hoặc phụ lục B:

`UC/BR/NFR | owner | class.method | source path | test ID | UML figure | report section/page | status | evidence`

Trạng thái: planned / implemented / tested / integrated / verified-on-other-machine (chọn phù hợp). Không tự động suy ra đạt A từ trạng thái `implemented`.

## 9. Phân công báo cáo chính thức (mỗi mục đúng một owner)

Nguồn: `ClusterLab_Phan_cong_doc_lap.xlsx`, không dùng bảng cũ có “Cả hai”. Quyền sở hữu **nội dung báo cáo** khác với trách nhiệm code. Ví dụ Chung viết 1.5/1.7 tổng hợp cả 12 UC/16 BR, Duy vẫn phải thực hiện UC01–06/BR01–08; Duy viết 3.6 tổng hợp cả các sơ đồ thuật toán từ Chung; Chung viết 3.4 tổng hợp thiết kế lớp của Duy. Cả hai vẫn phải có minh chứng riêng theo rubric.

| Mục | Nội dung | Owner |
|---|---|---|
| 1.1 | Đặt vấn đề và lý do chọn đề tài | Chung |
| 1.2 | Mục tiêu và phạm vi hệ thống | Chung |
| 1.3 | Tác nhân và ranh giới hệ thống | Chung |
| 1.4 | Yêu cầu chức năng và phi chức năng | Duy |
| 1.5 | Biểu đồ Use Case và đặc tả chức năng | Chung |
| 1.6 | Phân tích các lớp thực thể (Entity) | Duy |
| 1.7 | Quy tắc nghiệp vụ (Business Rules) | Chung |
| 2.1 | Bài toán phân cụm dữ liệu | Chung |
| 2.2 | Khoảng cách Euclid và hàm mục tiêu WCSS | Chung |
| 2.3 | Thuật toán K-Means | Chung |
| 2.4 | Khởi tạo tâm Random và K-Means++ | Chung |
| 2.5 | Tiền xử lý và chuẩn hóa dữ liệu | Duy |
| 2.6 | Silhouette Score và Elbow Method | Chung |
| 2.7 | Điều kiện hội tụ, độ phức tạp và giới hạn thuật toán | Chung |
| 3.1 | Kiến trúc tổng thể ba tầng | Chung |
| 3.2 | Phân chia phân hệ và cấu trúc package | Chung |
| 3.3 | Thiết kế interface và mô hình dữ liệu dùng chung | Chung |
| 3.4 | UML Class Diagram tổng thể | Chung |
| 3.5 | Các mối quan hệ giữa các lớp | Duy |
| 3.6 | Sequence Diagram và Activity Diagram | Duy |
| 3.7 | Thiết kế giao diện người dùng | Duy |
| 4.1 | Strategy Pattern | Chung |
| 4.2 | Observer Pattern | Chung |
| 4.3 | Factory Method Pattern | Duy |
| 4.4 | Command Pattern | Duy |
| 4.5 | Cơ chế phối hợp giữa các mẫu thiết kế | Duy |
| 4.6 | Đánh giá hiệu quả và khả năng mở rộng | Chung |
| 5.1 | Tính đóng gói (Encapsulation) | Duy |
| 5.2 | Tính trừu tượng (Abstraction) | Chung |
| 5.3 | Tính kế thừa (Inheritance) | Duy |
| 5.4 | Tính đa hình (Polymorphism) | Chung |
| 5.5 | Nguyên lý SRP và ISP | Duy |
| 5.6 | Quy ước lập trình (Coding Convention) | Chung |
| 5.7 | Tích hợp và mở rộng chức năng qua interface | Chung |
| 6.1 | Môi trường phát triển và công nghệ | Chung |
| 6.2 | Tổ chức mã nguồn | Chung |
| 6.3 | Cài đặt phân hệ thuật toán và đánh giá | Chung |
| 6.4 | Cài đặt phân hệ dữ liệu và ứng dụng | Duy |
| 6.5 | Tích hợp hai phân hệ | Chung |
| 6.6 | Xử lý ngoại lệ và quản lý cấu hình | Duy |
| 6.7 | Giao diện và chức năng phần mềm | Duy |
| 7.1 | Kế hoạch kiểm thử và dữ liệu mẫu | Duy |
| 7.2 | Kiểm thử phân hệ thuật toán | Chung |
| 7.3 | Kiểm thử phân hệ dữ liệu và ứng dụng | Duy |
| 7.4 | Kiểm thử tích hợp hệ thống | Duy |
| 7.5 | Thực nghiệm và so sánh kết quả | Chung |
| 7.6 | Đánh giá độ chính xác và hiệu năng | Chung |
| 8.1 | Đóng gói ứng dụng bằng PyInstaller | Duy |
| 8.2 | Hướng dẫn cài đặt và sử dụng | Duy |
| 8.3 | Quản lý mã nguồn và lịch sử Git | Chung |
| 8.4 | Sử dụng AI có trách nhiệm | Duy |
| 8.5 | Phân công và kết quả thực hiện | Duy |
| 8.6 | Kết luận, hạn chế và hướng phát triển | Chung |

### Phần đầu, tham khảo và phụ lục

| Mục | Nội dung | Owner |
|---|---|---|
| Phần đầu | Trang bìa | Chung |
| Phần đầu | Mục lục | Chung |
| Phần đầu | Danh mục hình vẽ (tự động) | Chung |
| Phần đầu | Danh mục bảng biểu (tự động) | Chung |
| Phần đầu | Danh mục từ viết tắt | Chung |
| Tham khảo | Tài liệu tham khảo | Chung |
| Phụ lục A | Checklist tự đánh giá 20 tiêu chí | Chung |
| Phụ lục B | Bảng đối chiếu thiết kế và mã nguồn | Chung |
| Phụ lục D | Minh chứng Git và quá trình phát triển | Chung |
| Phụ lục C | Danh sách Test Case và kết quả kiểm thử | Duy |
| Phụ lục E | Minh chứng sử dụng và kiểm chứng kết quả AI | Duy |

## 10. Kế hoạch triển khai đề xuất cho Codex

Đây là thứ tự công việc khuyến nghị, không phải task đã chạy. Không chờ Duy làm GUI mới code thuật toán.

| Bước | Chung / agent hỗ trợ Chung | Đầu ra và điều kiện nghiệm thu |
|---|---|---|
| 0 | Inspect repo; đọc tài liệu; kiểm tra Python/Git; không publish. | Danh sách file hiện có, gap, kế hoạch không ghi đè. |
| 1 | Chốt shared models, exceptions, API; dựng UML 3.4; giao Duy contract. | Schema/chữ ký rõ, tests invariant, diagrams editable; Duy xác nhận integration. |
| 2 | Strategy + Random/K-Means++; Observer + snapshot. | ABC, concrete classes, test cùng seed, duplicate vectors, fixed initializer, observer. Cập nhật 4.1–4.2. |
| 3 | KMeansEngine Lloyd, validation, repair, convergence, final consistency. | Chạy được độc lập từ PreparedDataset, đúng ví dụ tính tay; test lỗi/dừng/immutability. |
| 4 | ClusterEvaluator, ElbowAnalyzer, ExperimentRunner. | WCSS chung, Silhouette đúng, Elbow policy có test, experiment traceable. |
| 5 | ClusteringController + in-memory/test double dependency nếu chưa có module Duy. | UC07–UC12 gọi được qua API; không phụ thuộc Qt/IO cụ thể; sample smoke demo CLI nếu cần. |
| 6 | Duy hoàn thiện data/readers/commands/clean/scale/GUI/export, Qt observer/worker. | UC01–UC06 và BR01–08; Duy tự chịu trách nhiệm hoặc theo nhiệm vụ người dùng giao. |
| 7 | Tích hợp, kiểm thử, dữ liệu, log, build. | Luồng nhập → preprocess → run → history/evaluate → export; test cả hai; one EXE Windows trên máy khác; README. |
| 8 | Rà soát 20 tiêu chí, đồng bộ UML/code/báo cáo/slide. | Chương 4–8 có minh chứng thực tế; phụ lục A–E, demo và cả hai nắm code. |

### 10.1. Test plan gợi ý (chưa chạy)

Mỗi ca cần mã, owner, UC/BR/NFR, input, expected, actual, trạng thái và file test. Mục tiêu mỗi người ≥20 ca có ý nghĩa. Các nhóm dưới đây là đề xuất triển khai, không phải danh sách pass.

- Chung: validation X rỗng/sai chiều/nonfinite, k=0/k>n/k>distinct, max_iter/tolerance/seed sai, init không hỗ trợ; Random không trùng và tái lập; K-Means++ không trùng, cập nhật nearest distances; tie rule; ví dụ 6 điểm; K=1; k=distinct; duplicate rows có ID riêng; empty repair thành công/thất bại; max_iter chưa hội tụ; tolerance stop; WCSS nhất quán; snapshot không alias; observer notify/unsubscribe/no-observer; Silhouette singleton/k=1/k=n/a=b=0; Elbow range/flat/clear/no suggestion; experiment mismatch/thang đo; controller lookup run/snapshot lỗi; cùng seed; không import GUI.
- Duy: CSV/JSON hợp lệ, header sai/trùng, file rỗng/hỏng, hủy import giữ dataset; ID ổn định; add/update/delete và undo/redo, redo cleared; missing/invalid report và drop/fill, clean hết dòng; chọn cột trùng/text/nonfinite; Min-Max/Z-Score/None/cột hằng; lưu tham số và row order; export theo run cũ sau edit; export lỗi/hủy; repository lookup; GUI 1D/2D, responsive; integration toàn luồng.
- Test numerical dùng dung sai riêng, `numpy.testing` hoặc pytest.approx; với nhãn hoán vị, đối chiếu partition thay vì nhãn thô nếu khởi tạo khác nhau. Với cùng seed và tie-break deterministic có thể so nhãn trực tiếp. Test dữ liệu mẫu X=[0,2,8,10] và ví dụ 6 điểm ở §4.1. Các bộ dữ liệu lớn hơn (CSV/JSON chung schema, nhiều chiều, missing/duplicate/constant) cần tạo sau và ghi nguồn hoặc ghi rõ synthetic. Không lấy benchmark giả để minh họa kết quả.

### 10.2. Cấu hình và ngoại lệ (chưa chốt)

File `configs/` tách cấu hình theo rubric. Đề xuất config JSON/TOML với default hợp lý, validate ở lớp nghiệp vụ; không coi các giá trị ví dụ là yêu cầu cố định. Chuẩn hóa custom exception cho validation, import, preprocessing, clustering, repository/export; exception class names/chữ ký cần thống nhất với Duy, không catch-all nuốt lỗi. GUI chuyển lỗi thành thông báo dễ hiểu; test nghiệp vụ gọi trực tiếp. Đóng gói Windows qua PyInstaller onefile, không hard-code đường dẫn máy dev. Kiểm tra resource path khi chuyển thư mục và khi chạy trên máy chưa cài Python. Chốt dependency versions, build command và packaging spec bằng kết quả build thật.

## 11. Báo cáo và slide

- Báo cáo 8 chương, 53 mục chính, phụ lục A–E giữ nguyên. Khuyến nghị `main.tex` + `chapters/chapter01.tex`...`chapter08.tex`, `appendices/`, `figures/`, `references.bib`, `cover.tex` nếu phù hợp project Prism; đây là cấu trúc đề xuất, không chứng minh file đã tồn tại. XeLaTeX/report hoặc book; mục lục gọn đến section nếu phù hợp. Người dùng thường muốn nội dung để dán vào Prism thay vì LaTeX trừ khi yêu cầu khác.
- Bổ sung Class Diagram (3.4) và sơ đồ tương tác (3.6), phân tích trách nhiệm và bội số theo code; không chỉ bảng chữ. Chương 4–5 phải có pattern roles/OOP cụ thể và trích code ngắn khi thực hiện. Không chèn toàn bộ source, không bịa ảnh giao diện hay số liệu.
- Lỗi báo cáo cần kiểm tra: MSSV Duy trên bìa có 10 chữ số; bảng 1.3 lặp heading; mục 1.4 đặc tả UC01–06 nhưng 1.5 lặp UC05–06 (gom toàn bộ đặc tả vào 1.5, 1.4 chỉ requirements/NFR); UC07–12 nên cân đối độ chi tiết; bảng 1.13 chữ sát; Use Case Hình 1.1 UC02 ellipse vượt boundary và các đường nối sát nhau (đã kiểm tra trang PDF 24); một số đoạn chứa `constant_mask`, `row_id`, `suggested_k` trích xuất lỗi mã hóa/LaTeX (kiểm tra render gốc trước khi sửa); footer “Đề cương báo cáo”; trang “Tài liệu tham khảo” trống rồi “Bibliography” ở trang tiếp. Giữ 20 mô hình nhưng rà soát tiêu chí entity. Không cần đổi mục lục hay kéo dài lý thuyết. Các lỗi chữ trích xuất chưa được xác minh toàn bộ bằng render.
- Tài liệu tham khảo: PDF hiện có Arthur & Vassilvitskii, *k-means++: The Advantages of Careful Seeding* (SODA 2007). Đề xuất bổ sung Lloyd, *Least Squares Quantization in PCM* (1982), DOI 10.1109/TIT.1982.1056489; Rousseeuw, *Silhouettes: A Graphical Aid to the Interpretation and Validation of Cluster Analysis* (1987), DOI 10.1016/0377-0427(87)90125-7; xác minh trích dẫn trước khi đưa vào báo cáo.
- Slide 16:9, Scientific Technology + Academic Minimalism, nền navy theo đề xuất trước, font hỗ trợ tiếng Việt; ít chữ, nhiều hình khoa học/sơ đồ có ý nghĩa. 8 slide đầu theo Chương 1: bìa, đặt vấn đề, mục tiêu/phạm vi, quy trình nghiệp vụ, actor/ranh giới, Use Case, Entity, Business Logic. Chương 2 chèn cơ sở toán học sau mục tiêu trước phân tích, tinh gọn. Bản đầy đủ dự kiến khoảng 20–24 slide, tổng 10 phút, có thể giảm số slide sau rehearsal. Phân bổ gợi ý: 1.5 phút giới thiệu/toán, 2.5 phút phân tích, 4 phút thiết kế, 2 phút đóng gói/demo. Trọng tâm theo thông báo thầy là phân tích, thiết kế OOP và đóng gói, không biến thành bài thuyết trình ML thuần túy. Chỉ cập nhật phần đã làm, ghi rõ diagram/mockup dự kiến, không ghi tỷ lệ đóng góp hay mục tiêu điểm số. Speaker notes ngắn, giữ deck chỉnh sửa được. Chưa kiểm tra deck thực tế.

## 12. Các quyết định chưa chốt / rủi ro cần xử lý trước code

| Vấn đề | Hành động cần thực hiện |
|---|---|
| Repo và môi trường thực tế | Kiểm tra code/branch/test/config hiện hữu, không giả định repo trống hoặc đã tạo; chốt Python/dependencies. |
| Interface tích hợp | Chốt chính xác type hints, enum init/scale/stop, exception, path, repository save/get semantics, lưu run ở đâu (UC06 vs controller.run), shared metadata/provenance, kết quả Elbow/Experiment export/lưu thế nào; thống nhất Duy. |
| Entity count | 20 model gồm config/value objects, chưa xác minh thầy chấp nhận ≥15 entity. Phân loại rõ, bổ sung mô hình nghiệp vụ thật nếu cần, hỏi thầy nếu rubric không rõ. |
| Elbow | Chốt detection algorithm/threshold, handling flat/nonmonotonic/failure, policy restarts/seeds. Không gợi ý K giả khi không rõ. |
| Empty cluster / final assignment | Chốt retry bound, thứ tự repair, tránh trùng tọa độ, tie-break, đồng bộ snapshot/final labels/centroids/WCSS; phân biệt nonconverged và invalid. |
| History và Observer | Chốt index vòng lặp, việc lưu trạng thái init, final snapshot nếu relabel, notify/error policy, isolation per run, Qt thread. Không đồng nhất số snapshot và số vòng lặp nếu có trạng thái phụ. |
| Input/scaling | Duy chốt missing policy (mean/median/constant/drop...), numeric conversion, std ddof, cột hằng inverse, trạng thái clean/feature selection và invalidation; xác nhận 2.5. |
| Immutability / identity | Copy dữ liệu/lịch sử, bảo vệ nested data; phân biệt preprocessing cùng revision; không chỉ dựa dataset_id. |
| Performance | Chưa có giới hạn n,d,K hoặc SLA; Silhouette O(n²d), history O(T(n+Kd)); worker, block distance và cảnh báo tài nguyên nếu cần. Không hứa xử lý dataset lớn chưa benchmark. |
| UML | 3.4 mới có bảng, cần hình; 3.5–3.7 chưa có; ownership/bội số và chi tiết Duy chưa chốt; cập nhật từ code. |
| Giảng viên / deadline | Hạn nộp chính thức chưa xác nhận trong nguồn đang có. Chốt với nhóm; không tự đặt deadline. |
| Minh chứng | Chưa có source/log/test/EXE thực tế trong bàn giao; không chấm điểm A trước xác minh. |

## 13. Prompt bắt đầu dành cho Codex

> Đọc AGENTS.md và PROJECT_CONTEXT.md. Kiểm tra repository hiện tại và tài liệu gốc nếu có. Tiếp tục ClusterLab theo đúng phân công của Chung, chưa làm thay Duy và chưa tạo/push GitHub. Trước tiên lập danh sách phần code đã có và còn thiếu; chốt contract dùng chung, UML phần 3.4 và các quyết định cần thống nhất. Nếu repo chưa có code, tạo scaffold tối thiểu, shared models/interface cùng tests, sau đó cài đặt Strategy/Observer và lõi K-Means tự viết bằng NumPy/Python OOP. Chạy test, báo kết quả thật, cập nhật tiến độ, nêu nội dung bổ sung vào báo cáo và slide và công việc Duy cần thực hiện. Giữ một bản ứng dụng hoàn chỉnh, không bịa minh chứng, không tự đổi phạm vi.

Prompt chỉ là hướng khởi đầu; người dùng có thể giao một bước nhỏ hơn. AGENTS.md quy định hành vi; PROJECT_CONTEXT.md ghi ngữ cảnh và các thiết kế dự kiến.
