# AGENTS.md — ClusterLab

> Hướng dẫn cho Codex và các coding agent làm việc trong repository ClusterLab. Cập nhật: 2026-12-01. Đọc `PROJECT_CONTEXT.md` trước khi thay đổi mã nguồn.

## 1. Mục tiêu và nguồn sự thật

ClusterLab là bài tập lớn môn Lập trình hướng đối tượng (MI4090), Đại học Bách khoa Hà Nội — Khoa Toán–Tin. Đề tài: **Xây dựng hệ thống phân cụm và trực quan hóa dữ liệu thông minh sử dụng thuật toán K-Means**. Mục tiêu là một ứng dụng desktop Windows chạy cục bộ, đúng toán học, có thiết kế OOP kiểm chứng được, hướng tới mức A ở toàn bộ 20 tiêu chí của giảng viên; không cam kết điểm số.

Thứ tự ưu tiên khi có khác biệt:
1. Yêu cầu mới, trực tiếp của người dùng và checklist chính thức của giảng viên (`Checklist_BTL_LTHDT_v2(2).xlsx`, sheet `Nhóm 02 người`, D6:D25, bảng J:N và thang điểm E30:F34).
2. Phân công viết báo cáo mới nhất (`ClusterLab_Phan_cong_doc_lap.xlsx`, hai sheet `Chung`, `Duy`).
3. Bản báo cáo gần nhất `oop_ck.pdf` (75 trang, kiểm tra ngày 2026-12-01), các quyết định đã chốt trong `PROJECT_CONTEXT.md`.
4. Thiết kế cũ, mockup, đề xuất của agent. Không dùng các bản cũ để ghi đè hợp đồng đã chốt.

Các tên file nguồn trên là tên tài liệu gốc, không khẳng định chúng đã có trong repo. Nếu thiếu, dùng bản bàn giao làm căn cứ tạm thời và yêu cầu người dùng cung cấp nguồn khi cần xác minh. Không bịa nội dung, trạng thái triển khai hay minh chứng. Khi phát hiện mâu thuẫn giữa báo cáo và code, nêu rõ và cập nhật cả hai sau khi thống nhất; không âm thầm đổi phạm vi.

## 2. Quy tắc làm việc và quyền sở hữu

- Người dùng là Đỗ Văn Chung: phụ trách UC07–UC12, BR09–BR16, lõi thuật toán/đánh giá, Strategy và Observer, chủ trì kiến trúc và mô hình/interface dùng chung. Hoàng Đình Duy phụ trách UC01–UC06, BR01–BR08, dữ liệu/GUI, Factory Method và Command.
- Mỗi mục báo cáo có đúng một người chịu trách nhiệm, xem bảng đầy đủ trong `PROJECT_CONTEXT.md`. Mục tổng hợp vẫn cần dữ liệu thật từ cả hai. Không tự viết thay hoặc ghi nhận đã xong phần của Duy nếu người dùng chưa yêu cầu; cung cấp yêu cầu giao việc, hợp đồng, dữ liệu mẫu và điểm tích hợp để Duy thực hiện. Nếu được giao làm toàn bộ, vẫn giữ rõ ranh giới module và nêu phần nào do agent hỗ trợ.
- Chỉ bàn giao **một phiên bản ứng dụng hoàn chỉnh**, không ép chia release v1.0/v1.1. Checklist vẫn yêu cầu mỗi người có minh chứng thực hành mở rộng lớp/chức năng qua kế thừa/đa hình; lưu minh chứng baseline → extension bằng lịch sử thật, diff, test và giải thích. Xem bảng Module 1.0/1.1 của giảng viên; nếu cần nộp hai mốc thiết kế, giữ mốc phát triển thay vì hai EXE.
- GitHub để sau theo yêu cầu người dùng. Kiểm tra `git status`/repo hiện hữu trước khi làm; ưu tiên Git cục bộ từ khi bắt đầu code, không tự ý tạo remote, push, publish, force-push hoặc commit dưới danh tính người khác. Dùng nhánh riêng khi nhóm bắt đầu cộng tác (đề xuất `feature/clustering`, `feature/data-app`, `main`). Không tạo commit giả để đủ số lượng.
- Phát triển phần mềm, báo cáo và slide song song. Sau mỗi đầu việc, nêu phần đã làm, file thay đổi, kết quả kiểm thử, mục báo cáo/slide cần cập nhật, việc cần giao Duy, và điểm chưa xác minh. Không đánh đồng bản nháp báo cáo với phần mềm chạy được.
- Tiếng Việt, văn phong sinh viên Toán–Tin: ngắn, rõ, đúng trọng tâm; thuật ngữ code dùng tiếng Anh nhất quán. Báo cáo Prism/LaTeX giữ 8 chương, 5 phụ lục; cung cấp nội dung thường (không cần LaTeX) khi người dùng yêu cầu. Slide PowerPoint 16:9, khoảng 10 phút, nhiều sơ đồ, không ghi tỷ lệ đóng góp/mục tiêu điểm, không bịa ảnh chạy chương trình.

## 3. Ràng buộc kỹ thuật

- Python OOP; NumPy cho vector/ma trận; Pandas cho dữ liệu bảng; PySide6 + Matplotlib cho desktop; pytest cho kiểm thử; PyInstaller đóng gói Windows. Phiên bản Python/thư viện chưa chốt: kiểm tra môi trường và pin phiên bản tương thích, ghi lại lý do.
- Tự cài đặt Lloyd K-Means, Random Initialization, K-Means++, WCSS, Silhouette, Elbow và xử lý hội tụ. Không gọi `sklearn.cluster.KMeans` hoặc thư viện phân cụm thay cho lõi. Chỉ dùng thư viện hỗ trợ tính toán/dữ liệu/GUI; nếu muốn thư viện đối chiếu kết quả trong test, xin thống nhất trước.
- Kiến trúc ba tầng: `presentation` → `business` → hợp đồng truy cập dữ liệu; `data_access` thực thi interface; `shared` chứa models/interfaces/exceptions. Dependency injection tại `main.py`. Không để tầng nghiệp vụ import PySide6/Matplotlib hoặc lớp IO cụ thể; không để GUI tự tính K-Means; không phụ thuộc vòng.
- Áp dụng SRP, ISP, encapsulation (quy ước `_`/property trong Python, không tuyên bố private tuyệt đối), abstraction (ABC/abstractmethod), inheritance, polymorphism và override. Dùng type hints, PEP 8, tên lớp PascalCase, module/hàm/thuộc tính snake_case. Không sinh lớp rỗng để đạt chỉ tiêu.
- Giữ `PreparedDataset`, `KMeansConfig`, `ClusteringResult`, `IterationSnapshot` và các interface tương thích hai phân hệ. Chốt thay đổi hợp đồng với Duy trước khi đổi API. Mô hình public dùng labels 1..K; NumPy nội bộ có thể dùng 0..K-1, chuyển đổi tại biên đúng một lần.
- Không thay đổi dữ liệu nguồn khi tiền xử lý hoặc xuất kết quả. ID dòng ổn định, thứ tự hàng/cột nhất quán. Bản chụp dữ liệu/kết quả/lịch sử phải thực sự độc lập/readonly, kể cả ndarray và collection lồng nhau; `frozen dataclass` một mình không đủ.
- Validate tại biên nghiệp vụ cả khi không có GUI: ma trận hữu hạn, không rỗng; k nguyên, 1..min(n, số vector phân biệt); max_iter nguyên dương; tolerance hữu hạn không âm; seed nguyên không âm; method hợp lệ. Không chấp nhận bool như số nguyên cấu hình. Xử lý numerical overflow/nonfinite rõ ràng, không công bố kết quả giả.
- Kết quả phải có đúng K cụm không rỗng, n phép gán theo row_id, tâm K×d, WCSS nhất quán; phân biệt hội tụ với hết vòng lặp và thất bại. Nếu không thể khôi phục cụm rỗng, báo lỗi. Khi gán lại nhãn cuối, đồng bộ WCSS và snapshot cuối; tâm ở trạng thái dừng sớm có thể chưa là trung bình của nhãn cuối (đã ghi trong báo cáo).
- Silhouette dùng khoảng cách Euclid (không bình phương); singleton hoặc a=b=0 cho điểm 0; ngoài điều kiện 2 ≤ số nhãn thực tế ≤ n−1 trả None/N/A kèm lý do. Không so sánh trực tiếp WCSS khác thang đo.
- GUI tính toán nền bằng worker/Qt signal, chỉ cập nhật widget trên GUI thread. Không chia sẻ mutable engine/observer giữa các lần chạy đồng thời. Lịch sử vẫn lưu khi không đăng ký observer.
- Tệp CSV có header; JSON top-level array of records; giữ missing khi import. Không thêm login, server, database bắt buộc, thuật toán ML khác hoặc tính năng ngoài phạm vi nếu chưa có yêu cầu.

## 4. Quy trình thực hiện nhiệm vụ

1. Đọc `PROJECT_CONTEXT.md` và kiểm tra cây thư mục, `git status`, test, tài liệu sẵn có. Bản bàn giao không chứng minh đã có code; không ghi đè code của Duy. Nếu repo trống, tạo scaffold tối thiểu theo thiết kế.
2. Xác định UC/BR/NFR, owner, criterion, API liên quan. Chốt hoặc ghi rõ các quyết định còn mở (đặc biệt Elbow, empty cluster, lifecycle observer, kiểu trường và API repository).
3. Ưu tiên shared contract và test, sau đó triển khai phần Chung theo lát cắt nhỏ: initializers → KMeansEngine → evaluator → elbow/experiment → controller. Dùng fake/in-memory dependency để chạy độc lập khi phần Duy chưa có; ghi rõ mock/test double.
4. Chạy test thực tế cho phần sửa; nếu chưa có môi trường/thiếu dependency/không chạy được trên Windows, báo giới hạn. Không báo pass nếu chưa chạy. Không phá test để đạt pass. Mục tiêu nội bộ 40 test (20/người), tối thiểu rubric 20 (10/người); không tính các assertion lặp là ca độc lập nếu không có ý nghĩa.
5. Đồng bộ UML, đặc tả, báo cáo và README khi thay đổi API. Giữ traceability UC → BR/NFR → class/method → test → evidence/report. Ghi nhật ký AI: tác vụ, phần agent đề xuất, chỉnh sửa/kiểm chứng của con người, kết quả thật; không hư cấu.
6. Cập nhật `PROJECT_CONTEXT.md` hoặc nhật ký tiến độ nếu thay đổi quyết định. Khi báo cáo kết quả cho người dùng, phân biệt code đã chạy, code mới viết chưa chạy, đề xuất và blocker.

## 5. Lệnh dự kiến (chỉ chạy khi file/package tồn tại)

Môi trường Windows PowerShell là mục tiêu, môi trường Codex có thể là Linux. Dùng `python -m ...` để chọn đúng interpreter.

```powershell
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
# Nếu có pyproject.toml hỗ trợ src-layout:
python -m pip install -e .
python -m pytest -q
python -m clusterlab.main
```

Các lệnh trên là đề xuất quy trình, chưa được xác nhận trong repo. Chốt `pyproject.toml`/cơ chế import src-layout trước khi dùng; không thêm cấu hình thừa. PyInstaller phải build bản Windows trên Windows (hoặc môi trường build Windows phù hợp); kiểm thử đúng EXE trên máy Windows khác, không suy diễn từ test Linux. Cách đóng gói và đường dẫn tài nguyên cần được ghi trong README.

## 6. Điều kiện nghiệm thu cuối

- 12 UC (6/người), 16 BR (8/người), 6 NFR; tối thiểu rubric 8 UC, 8 BR, 15 lớp thực thể dùng chung thực chất, 16 lớp UML, 4 sơ đồ tương tác (2/người), 3 tầng, 3 pattern (1–2/người). Mục tiêu nội bộ 20 mô hình miền, 6 sơ đồ, 4 pattern. Phân biệt entity/value object/config; không tự nhận đủ 15 entity chỉ vì có 20 tên lớp.
- UML và code thực tế đồng bộ; có minh chứng tất cả các quan hệ rubric yêu cầu và cả hai mở rộng code.
- Một EXE chạy trên máy khác; dữ liệu mẫu liên thông; test tối thiểu 20 chia đều, mục tiêu 40; ít nhất 20 commit thật chia đều (mục tiêu 40+), Git phân nhánh, ngoại lệ nhất quán, cấu hình riêng.
- Báo cáo 8 chương, phụ lục A–E, README, source, dữ liệu, sơ đồ, test, slide 10 phút và kịch bản demo; cả hai hiểu code của nhau. Không tự chấm A hoặc báo hoàn thành nếu chưa có minh chứng.
