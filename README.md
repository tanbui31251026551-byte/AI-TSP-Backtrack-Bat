# BatTSP

Đồ án Trí tuệ nhân tạo: giải bài toán người du lịch (TSP) bằng Backtracking (thuần/cắt nhánh) và Bat Algorithm rời rạc.

## Cài đặt và chạy

1. Cài Python 3.10 trở lên. Trên Windows, chọn thêm Python vào PATH khi cài đặt.
2. Tải mã nguồn và mở terminal tại thư mục chứa `main.py`.
3. Chạy ứng dụng:

```powershell
python main.py
```

Ứng dụng mở cửa sổ Tkinter và chạy ngoại tuyến. Không cần cài thư viện bằng pip. Kiểm tra Tkinter bằng `python -m tkinter` nếu cửa sổ không mở. Trên Windows có thể thay `python` bằng `py`.

Chọn dữ liệu JSON/CSV hoặc vẽ bản đồ, nhập thành phố xuất phát (đếm từ 0), chọn thuật toán rồi bấm **Run comparison**. Chọn một hàng kết quả để xem từng chặng hoặc xuất JSON. Gap chỉ hiển thị khi có kết quả Bat và lời giải chính xác với chi phí dương.

## Bảng phân công

Mỗi thành viên phụ trách các tệp riêng cho cả hai thuật toán. Nhóm có thể đăng theo bất kỳ thứ tự nào. Khi đủ bốn phần, chạy `python -m unittest discover -s tests` rồi mở ứng dụng bằng `python main.py`.

### Lập trình hai thuật toán

| Thành viên | Backtracking | Bat rời rạc |
|---|---|---|
| Tấn | [backtracking_setup.py](src/algorithms/backtracking_setup.py): Kiểm tra đầu vào, tạo tuyến ban đầu và tính `best_cost`. | [bat_fitness.py](src/algorithms/bat_fitness.py): Kiểm tra tham số và tính chi phí tuyến bằng `fitness()`. |
| Tần | [backtracking_visit.py](src/algorithms/backtracking_visit.py): Duyệt đệ quy trong `visit()`, chọn đỉnh kế tiếp, cập nhật chi phí và tập đỉnh chưa thăm. | [bat_motion.py](src/algorithms/bat_motion.py): Cập nhật vận tốc, vị trí, âm lượng và tần suất phát xung. |
| Thịnh | [backtracking_pruning.py](src/algorithms/backtracking_pruning.py): Tính cận dưới bằng `lower_bound()` và quyết định cắt nhánh bằng `should_prune()`. | [bat_local_search.py](src/algorithms/bat_local_search.py): Đảo đoạn bằng `_two_opt()` và so sánh hai tuyến trong `local_search()`. |
| Danh | [backtracking.py](src/algorithms/backtracking.py): Điều phối tìm kiếm, kiểm tra giới hạn, khép chu trình và ghi nhận tuyến tốt nhất. | [bat_algorithm.py](src/algorithms/bat_algorithm.py): Khởi tạo quần thể, cập nhật tuyến tốt nhất và lưu lịch sử chi phí. |

### Các phần còn lại

| Tệp / thư mục | Phụ trách | Công việc |
|---|---|---|
| `README.md`, `requirements.txt`, `.gitignore`, `LICENSE` | Tấn | Hướng dẫn cài đặt, cấu hình dự án và giấy phép |
| `main.py`, `src/gui/app_window.py` | Danh | Khởi chạy ứng dụng, xử lý thao tác trên giao diện Tkinter, vẽ bản đồ và biểu đồ |
| `data/` | Tấn | Quản lý 35 bộ dữ liệu quốc gia dạng JSON |
| `src/core/tsp_problem.py`, `src/core/distance_matrix.py`, `src/core/data_loader.py` | Tấn | Mô hình hóa bài toán, tính chi phí tuyến, tạo và kiểm tra ma trận, đọc và ghi dữ liệu |
| `src/core/service.py` | Danh | Nhận tham số từ giao diện, gọi thuật toán và tính Gap |
| `src/utils/logger.py`, `src/utils/timer.py` | Tấn | Ghi nhật ký và đo thời gian chạy |
| `src/benchmark/`, `experiments/` | Thịnh | Chuẩn bị dữ liệu thực nghiệm, chạy so sánh và xuất kết quả JSON/CSV |
| `tests/test_structure.py`, `tests/test_phase2.py` | Tấn | Kiểm thử mô hình TSP, ma trận, dữ liệu đầu vào và bộ đo thời gian |
| `tests/test_backtracking.py`, `tests/test_benchmark.py` | Thịnh | Kiểm thử hai chế độ Backtracking, điều kiện dừng và kết quả so sánh |
| `tests/test_bat.py` | Tần | Kiểm thử tính lặp lại của Bat khi dùng cùng seed và tính không tăng của chi phí tốt nhất |
| `tests/test_map_navigation.py` | Danh | Kiểm thử thao tác phóng to, thu nhỏ, kéo và cuộn bản đồ |
