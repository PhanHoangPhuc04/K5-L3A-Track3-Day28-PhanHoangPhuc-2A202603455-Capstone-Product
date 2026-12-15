# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: Phúc (làm cá nhân, fork cá nhân theo LMS)
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): PHUC3455

Bài làm cá nhân: một người kiêm cả 5 vai. MSHV chính thức là **2A202603455**; cột MSHV dưới đây chỉ ghi chữ số theo yêu cầu của `run.py` (bỏ chữ `A`, giống cách `python run.py slice` đọc MSHV), chữ số cuối vẫn là 5. Bảng có 3 dòng cho cùng một người để `run.py check CP0` / `submit-check` (đòi ≥ 3 dòng) đọc được đủ 5 vai.

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Phan Hoàng Phúc (MSHV 2A202603455, lớp L3A) | 2202603455 | P1, P3 | `starter/contracts.py`, `starter/attribution.py` |
| Phan Hoàng Phúc (MSHV 2A202603455, lớp L3A) | 2202603455 | P2, P4 | `starter/full_chain.py`, `starter/compare.py`, sửa B1–B5 trong `product/*.py` |
| Phan Hoàng Phúc (MSHV 2A202603455, lớp L3A) | 2202603455 | P5 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`, `REPORT.md`, giữ giờ và tag |

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Làm một mình nên không có người thứ hai đọc lại diff ở CP4; thay vào đó mỗi lần sửa đều chạy lại `python run.py all` và test CP4 trước khi commit.
