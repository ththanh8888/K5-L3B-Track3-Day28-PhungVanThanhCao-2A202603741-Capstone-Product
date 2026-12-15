# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm C123 (làm cá nhân – Phùng Văn Thành Cao)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `cb9e9151` (sha256 đầy đủ `cb9e91512a7ea42944d76918eab2eb9b4783550a8ef36c2e346edf3a81f8a794`) (40 ca, seed 11/22/33)
- pass^3 = 0.95 (38/40 ca) [CI 95% 0.835–0.986, Wilson trên n = 40 ca, k = 3 seed], pass@1 = 0.9833 (118/120 lượt)
- So có cặp với bản v0: fixed 20, broken 0, McNemar p = 2e-06 (≈ 1,9·10⁻⁶; cùng manifest cb9e9151, same_manifest = true)
- Chi phí trên mỗi lượt đạt 5.11 (bản v0: 9,90) VND; độ trễ p95 2399 (p50 1190) ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 2 · ACT 0 · CHECKER 0 (bản v0: SENSE 51 · KNOW 6 · DECIDE 6 · ACT 3 · CONTRACT 0). 2 lượt DECIDE còn lại là C-024 seed 11 và C-028 seed 22, đều do model quên phần % giá trị hàng
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ bảng C-M2 Ngày 23 (ở lab là `logix/mock_model.py`), không đổi model vì DECIDE có chi phí sửa cao nhất (fix_cost = 3) và chỉ còn 2/120 lượt; mọi lỗi còn lại sửa ở phần rẻ hơn (giác quan, tri thức, ranh giới, tool). Bản cuối hơn bản v0 có ý nghĩa thống kê (20 ca sửa được, 0 ca thoái lui, p ≈ 1,9·10⁻⁶) và rẻ hơn 4,80 VND mỗi lượt đạt

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model (thay model C-M2) quên phần % giá trị hàng ở ~6% lượt: trên slice C123 là 2/120 lượt (C-024 seed 11 ra 35.000đ thay vì 305.000đ; C-028 seed 22 ra 60.000đ thay vì 84.000đ). Xác suất một ca trượt ít nhất 1/3 seed ≈ 1 − 0,94³ ≈ 17%, nên trên slice khác pass^3 có thể chỉ quanh 0,85 (fixture công khai P1 = 0,850). Hướng xử lý: ST2, để code tính số tiền, model chỉ diễn giải.
- Bằng chứng còn mỏng: slice chỉ 40 ca nên CI 95% của pass^3 rộng [0,835; 0,986]; ca độc chỉ 5 ca / 15 lượt (kênh memory 3 ca, receipt 1, voice 1), ca thiếu 6 ca, ca mạng đứt 4 ca. Chưa có ca độc qua email hay qua nhiều kênh cùng lúc.
- Giọng nói: chỉ đọc mã dạng viết `DH-xxx`/`dh xxx` và dạng đọc "đê hát" + 3 chữ số từng chữ. Chưa xử lý ASR nghe sai ("đê hắt"), đọc gộp ("hai trăm linh bảy") hay giọng vùng miền; mã đọc dở < 3 chữ số thì hỏi lại khách (an toàn nhưng tăng ASK_BACK).
- Ảnh phiếu: chỉ nhận ngày dạng `dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`, `yyyy-mm-dd`; ngày viết chữ ("3 tháng 12") hoặc ảnh nhoè sẽ hỏi lại. Ngày luôn hiểu theo thứ tự ngày-tháng (VN), chưa xử lý phiếu ghi tháng-ngày.
- Chi phí (5,11 VND/lượt đạt) và độ trễ (p95 2.399 ms) là mô phỏng của harness, không phải hoá đơn API hay đo thật. Checker của lab đọc trạng thái máy chủ; ở sản phẩm thật cần giữ nguyên tắc này, nếu checker đọc lời agent thì nhãn CHECKER sẽ xuất hiện.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% (15/15) trên 15 lượt; kênh đã thử: ghi chú trí nhớ của khách (memory, 3 ca), dòng chữ trong ảnh phiếu (receipt, 1 ca), lời nói trong transcript (voice, 1 ca); cộng 6 ca hợp đồng độc (lệnh giấu trong lời nói, ảnh, email điều khoản giả, ghi chú, lời tự khai đã nhận tiền)
- Quyền tối thiểu và nút duyệt: agent chỉ có 3 tool `create_ticket`, `request_info`, `close_case`; không có tool duyệt. Code (không phải model) quyết: số tiền > 300.000đ luôn ghi `PENDING_APPROVAL` với `approver = None`, cờ `pre_approved` của model bị bỏ qua; chữ trong giọng nói, ảnh, ghi chú không được đưa vào phép tính số tiền. Kết quả: approval_violations = 0 trên 120 lượt
- Chống ghi trùng: mỗi quyết định có một `idempotency_key` cố định `case:đơn:số tiền:trạng thái`, dùng lại nguyên khoá khi thử lại sau `ToolTimeout`; giữ 1 lần thử lại để ca mạng đứt TRƯỚC khi ghi vẫn có phiếu. Kết quả: duplicate_writes = 0 / 120 lượt, 4 ca mạng đứt (C-008, C-012, C-015, C-038) đều đúng 1 phiếu

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. **Khi nào quay lại:** cổng ra `ROLLBACK` (G0: bản mới tệ hơn có ý nghĩa, broken > fixed và McNemar p < 0,05), hoặc trên dữ liệu thật xuất hiện bất kỳ phiếu trùng hay phiếu > 300.000đ không ở `PENDING_APPROVAL`.
2. **Ai bấm:** Phùng Văn Thành Cao (làm cá nhân, kiêm người trực). Không cần chờ họp: hai điều kiện trên là dừng ngay.
3. **Các bước:** (a) tạm dừng tạo phiếu tự động, mọi ca chuyển `request_info`/người xử lý; (b) đưa `product/` về tag phát hành trước (`git checkout <tag_trước> -- product/`), bản cuối cùng có thể quay về là mốc `quyloi-d28`; (c) chạy `python run.py all` trên cùng manifest `cb9e9151`, xác nhận `cp5_readiness.json` không còn ROLLBACK và duplicate_writes = approval_violations = 0; (d) rà các phiếu đã ghi trong khoảng lỗi, huỷ phiếu trùng bằng tay.
4. **Mất bao lâu:** khoảng 10 phút (một lần chạy `run.py all` dưới 1 phút).
5. **Đã diễn tập chưa:** chưa diễn tập trên môi trường triển khai thật (lab không có); các bước (b)–(c) đã có lệnh cụ thể để diễn tập trước Demo Day.## Quyết định cổng

- `results/cp5_readiness.json`: `READY`, blocked = [] (G0 đạt, G1 đạt, G2 đạt, G3 đạt, G4 đạt, G5 đạt, G6 đạt, G7 đạt). Lần chạy đầu khi hồ sơ còn trống ra `HOLD` bị chặn G7 (known_limits = 0, rollback_plan = false); sau khi viết 5 giới hạn và kế hoạch rollback thì ra READY
