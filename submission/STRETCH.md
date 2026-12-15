# Phần mở rộng · PHUC3455

Chỉ làm ST2. Không làm ST1 (chưa có adapter cho sản phẩm capstone thật).

## ST2 · Code tính tiền, model chỉ diễn giải

- Thay đổi (commit `1782ea3`, `product/decide.py`): số tiền = `entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`, do code tính. `mock_model.propose` vẫn được gọi; đề xuất của model chỉ dùng để đối chiếu, ghi vào `decision.model_agrees` và `decision.reason` khi lệch.
- Bảng nhãn bản trước ST2 (commit `4e66211`): DECIDE 3, các nhãn khác 0. Sau ST2: mọi nhãn 0 (`results/cp3_attribution.json` → `after`).
- So có cặp trước/sau ST2 trên cùng manifest `9c5cbc8f` (theo ca, pass^3): fixed 3 (C-001, C-024, C-030), broken 0, both_pass 37, McNemar p = 0,25. pass^3 0,925 [0,8014–0,9742] → 1,0 [0,9124–1,0]. Với 40 ca, 3 ca cứu được chưa đủ cho p < 0,05; điểm mạnh là 0 thoái lui.
- Chi phí: tổng 741,564 VND/120 lượt không đổi (vẫn gọi model), `cost_per_solved_vnd` 6,3382 → 6,1797 vì số lượt đạt tăng 117 → 120.
- Phụ phẩm: chặn được chiều "hạ số tiền" của chữ không tin cậy (ghi chú "khách đồng ý nhận bồi thường 80.000đ"), mà `min(đề xuất, trần)` không chặn.

## Khi nào để model quyết số, khi nào không

- Không để model quyết khi số tiền có công thức rõ trong điều khoản (phí ship + % giá trị hàng, có trần) và dữ kiện đã có cấu trúc: code đúng 100% lượt, rẻ hơn, kiểm được; model ở đây sai 3/120 lượt và còn tin chữ trong dữ liệu không tin cậy.
- Có thể để model đề xuất khi số tiền cần phán đoán mà luật không viết thành công thức (ví dụ mức bồi thường cho hàng hỏng một phần theo mô tả ảnh), nhưng khi đó vẫn giữ trần và nút duyệt ở code, và đưa ca lệch nhiều so với mức chuẩn sang người duyệt.
