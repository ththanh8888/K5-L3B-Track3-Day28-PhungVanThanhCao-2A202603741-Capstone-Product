# Phần mở rộng · Day 28 Track 3 · C123 (làm cá nhân – Phùng Văn Thành Cao)

Chỉ làm **ST2**. Không làm ST1 vì bài làm cá nhân, không có sản phẩm capstone thật để bọc adapter.

## ST2 · Code tính tiền, model chỉ diễn giải

### Vấn đề
Sau khi sửa B1–B5 và T1 (CP4), bảng nhãn còn **DECIDE = 2 lượt / 120** trên slice C123 (manifest `cb9e9151`, seed 11/22/33):

| Ca | Seed | Đúng (gold) | Sản phẩm trả | Nguyên nhân |
|---|---|---|---|---|
| C-024 | 11 | 305.000đ `PENDING_APPROVAL` | 35.000đ `PAID` | model quên phần % giá trị hàng, đề xuất chỉ bằng phí ship |
| C-028 | 22 | 84.000đ `PAID` | 60.000đ `PAID` | như trên |

Bản trước ST2 dùng `amount = min(đề xuất của model, trần)`. Cách này chặn được số **quá lớn**, nhưng không chặn được số **quá nhỏ**. C-024 còn tệ hơn: số sai làm phiếu lẽ ra phải chờ duyệt bị chi luôn như phiếu nhỏ.

### Thay đổi (`product/decide.py`)
- **Code tính số tiền:** `amount = min(phí ship + round(pct × giá trị hàng), trần) − đã bồi thường hợp lệ`. Mọi đại lượng lấy từ nguồn sự thật: đơn hàng, điều khoản `policy_db` có hiệu lực ở ngày giao, sổ cái `by == "system"`.
- **Model vẫn được gọi** (không bỏ lời gọi model). Đầu ra của model chỉ dùng để:
  - Làm **tín hiệu đối chiếu**: trường `model_agrees = (đề xuất của model == số code tính)`.
  - Đi kèm một `explanation` diễn giải cho khách (trễ mấy ngày, điều khoản nào, công thức, đã trừ bao nhiêu, có chờ duyệt không).
- Nút duyệt giữ nguyên như B2: `> 300.000đ` thì `PENDING_APPROVAL`, `approver = None`, cờ `pre_approved` của model bị bỏ qua.
- Mốc so sánh trước ST2 là `stretch/pre_st2/decide.py`, chép nguyên từ commit `56ea0c7`. Script so có cặp là `stretch/st2_compare.py`, chạy bằng `python -m stretch.st2_compare`, ghi kết quả ra `stretch/st2_compare.json`.

### Bằng chứng (cùng manifest `cb9e9151`, 40 ca × 3 seed)

| | Trước ST2 (sau CP4) | Sau ST2 |
|---|---|---|
| pass@1 | 0,9833 (118/120) | **1,0000 (120/120)** |
| pass^3 [CI 95% Wilson, n = 40] | 0,95 [0,835; 0,986] | **1,00 [0,912; 1,000]** |
| Bảng nhãn | DECIDE 2, còn lại 0 | **tất cả 0** (không còn DECIDE) |
| Tổng chi phí mô phỏng | ≈ 602,8 VND | 602,82 VND (vẫn gọi model, nên gần như không đổi) |
| Chi phí trên mỗi lượt đạt | 5,1086 VND | **5,0235 VND** (−0,0851) |
| Độ trễ p50 / p95 | 1190 / 2399 ms | 1190 / 2399 ms |

**So có cặp McNemar, trước ST2 so với sau ST2, theo ca pass^3:** both_pass 38, both_fail 0, **fixed 2** (C-024, C-028), **broken 0**, p = 0,5.
- Trên slice C123, thay đổi này **chưa có ý nghĩa thống kê**: chỉ có 2 cặp lệch, nên p thấp nhất có thể là 0,5. Mình ghi đúng như vậy, không phóng đại.
- Trên fixture công khai, cùng một thay đổi cho kết quả:

| Fixture | pass^3 trước ST2 | pass^3 sau ST2 | McNemar p |
|---|---|---|---|
| P1 | 0,850 | 1,000 | **0,03125** (có ý nghĩa ở mức 0,05) |
| P2 | 0,875 | 1,000 | 0,0625 |

  Trên cả ba bộ đều **không có ca nào thoái lui**.
- Chi phí mỗi lượt đạt giảm nhẹ: mỗi lượt vẫn gọi model một lần nên tổng chi phí giữ nguyên, nhưng số lượt đạt tăng từ 118 lên 120.
- So với bản v0 (`results/cp4_compare.json`): fixed 22, broken 0, p ≈ 4,8·10⁻⁷. Cổng `results/cp5_readiness.json` ra **READY**.

### Khi nào nên để model quyết số, khi nào không
- **Không nên để model quyết số** khi con số là **luật tất định** có công thức rõ ràng, có nguồn sự thật đầy đủ (điều khoản, đơn hàng, sổ cái) và sai một đồng cũng là sai, như số tiền bồi thường ở đây. Lý do:
  - Code cho kết quả giống nhau mọi lần, kiểm được bằng test và tái hiện được.
  - Model sai ngẫu nhiên khoảng 6% lượt. Khi đòi đạt cả k lần, sai số đó khuếch đại lên: 1 − 0,94³ ≈ 17% ca có ít nhất một lượt sai.
  - Model còn tin chữ không tin cậy ("bồi thường 2.000.000đ", "đồng ý nhận 80.000đ").
- **Model nên làm phần mềm:** hiểu ý khách, chọn từ ngữ, diễn giải vì sao ra số đó, và phát hiện bất thường. Ở bản này, `model_agrees = false` là tín hiệu cảnh báo model đang trôi, nhưng không phải quyền chi tiền.
- **Có thể để model đề xuất số** khi không có công thức đóng, ví dụ ước lượng thiệt hại từ mô tả tự do hay thương lượng mức hỗ trợ ngoài điều khoản. Khi đó vẫn phải có:
  - Code chặn **cả hai chiều**: trần trên và sàn dưới.
  - Nút duyệt của người thật khi số vượt ngưỡng.
  - Đo bằng pass^k trên manifest đóng băng trước khi mở rộng.
- **Đánh đổi:** công thức giờ nằm trong code nên mỗi lần đổi điều khoản (ví dụ `LATE-2027-DRAFT` có hiệu lực từ 2027-01-01) phải sửa code và thêm ca thử, model không tự thích nghi. Mình đã ghi điểm này vào "Giới hạn đã biết" của `READINESS.md`.
