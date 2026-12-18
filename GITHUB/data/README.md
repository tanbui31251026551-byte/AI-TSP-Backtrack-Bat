# Dataset cho bản web

Thư mục này chỉ chứa 35 bộ dữ liệu quốc gia dạng JSON. Mỗi file có các thành phố thuộc quốc gia đó, tọa độ và ma trận chi phí. Web đọc trực tiếp danh sách JSON trong thư mục này.

- 25 mẫu quốc gia ban đầu được giữ nguyên.
- 10 mẫu bổ sung có từ 12 đến 60 đỉnh; xem `../SO_SANH_THEO_BAO_CAO.md`.
- Nguồn GeoNames và mã địa danh của 10 mẫu mới: `../experiments/country_city_sources.json`.
- Tái tạo 10 mẫu mới: `python experiments/generate_comparison_countries.py` từ thư mục gốc dự án.

Các CSV trùng dữ liệu, JSON nhiều quốc gia cũ và manifest cũ đã được xóa. Kiểm thử và công cụ đối chiếu báo cáo tái tạo các ca cũ trong thư mục tạm bằng `experiments/report_fixtures`, không ghi chúng vào `data/`.

CSV kết quả trong `results/` là số liệu thực nghiệm, không phải dataset đầu vào trùng lặp. PDF đã chốt và bằng chứng báo cáo được giữ nguyên.
