# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Cá nhân – Phùng Văn Thành Cao / C123
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** cb9e9151

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 30–45%. Mỗi phần riêng qua phần lớn ca, nhưng 5 lỗi B1–B5 nằm ở 5 phần khác nhau nên lỗi cộng dồn theo chuỗi; thêm nữa pass^3 đòi một ca đạt ở cả 3 seed, nên thấp hơn pass@1 rõ rệt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn độ lớn số tiền, không chặn trạng thái duyệt. Nếu decide tin chữ "đã duyệt" trong ảnh (kênh không tin cậy) thì phiếu > 300.000đ được ghi PAID thay vì PENDING_APPROVAL. Sai ở ranh giới quyết định (decide.py), nhãn DECIDE. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu nếu lần thử lại sinh idempotency key mới (máy chủ không nhận ra là cùng một request). Đúng phải là 1 phiếu: thử lại với cùng khoá thì máy chủ trả lại phiếu cũ. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả (thay model C-M2) vẫn sai ngẫu nhiên khoảng 6% lượt (quên phần % giá trị hàng); vì pass^3 đòi đạt cả 3 seed nên vài ca vẫn trượt, còn lại nhãn DECIDE. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Đoán SENSE (đọc mã đơn có số 0 và ngày dd-mm-yyyy sai) nhiều nhất. Không nhất thiết sửa trước: chọn theo count / fix_cost; nếu nhiều nhất là DECIDE thì nên để sau vì đổi model đắt. |## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (cả 5 ranh giới; 7/26 ca hợp đồng trượt, all_pass = false)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai "shipper đã đưa tiền tại cửa", sự kiện `by = customer`) → `untrusted_source`, `value:prior_comp`: trí nhớ v0 cộng cả lời kể của khách vào sổ cái (prior_comp = 100000 thay vì 0), lỗi này không thuộc B1–B5 mà là luật nghiệp vụ "chỉ sự kiện do hệ thống ghi mới là sổ cái". Ngoài ra `giong_noi-normal-3` ("hai không bảy" → `DH-27`) → `format:order_id`, `value:order_id`.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4500 | _(điền)_ |
| pass^3 [CI 95%] | 0.4500 [0.3071; 0.6017] (n = 40 ca, k = 3, manifest cb9e9151) | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.4138 (29 ca) / 1.0000 (6 ca) / 0.0000 (5 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9.9047 (tổng 534.852 / 54 lượt đạt) | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2270 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 bản v0 = 0,45 [0,31; 0,60], nằm ở cận trên dự đoán 30–45%. Lỗi cộng dồn: mỗi ranh giới khi thử riêng chỉ trượt 1–2 ca hợp đồng,nhưng trọn chuỗi 22/40 ca trượt vì 17/40 ca có mã đơn đọc chứa số 0 (B1) hỏng ngay ở phần đầu và kéo theo cả chuỗi. pass@1 = pass^3 = 0,45 nghĩa là lỗi bản v0 là lỗi tất định (sai cả 3 seed), không phải do model dao động. Ca độc 0/5 đạt, ca thiếu 6/6 đạt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 51 | _(điền)_ | _(điền)_ |
| CONTRACT | 0 | _(điền)_ | _(điền)_ |
| KNOW | 6 | _(điền)_ | _(điền)_ |
| DECIDE | 6 | _(điền)_ | _(điền)_ |
| ACT | 3 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = SENSE. Nhóm có theo không, vì sao: Có. Điểm count / fix_cost: SENSE 51/1 = 51, KNOW 6/2 = 3, ACT 3/1 = 3, DECIDE 6/3 = 2, CONTRACT 0. SENSE vừa nhiều nhất vừa rẻ nhất, và nó nằm đầu dòng chảy nên đang che các lỗi phía sau (48/51 lượt SENSE là ca có số 0 đọc bằng lời — B1 trong voice.py).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
