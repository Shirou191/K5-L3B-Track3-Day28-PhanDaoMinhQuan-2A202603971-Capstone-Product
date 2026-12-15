# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 2A202603971

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `f48140649b24ae83…` (40 ca, seed 11/22/33, 120 lượt; biến thể slice nhiều ca độc: 19/40 ca `poison`)
- pass^3 = **1,00** (40/40 ca) [CI 95% Wilson **0,9124 – 1,00**], pass@1 = 1,00 (120/120 lượt). Bản v0 trên cùng manifest: pass^3 = 0,35 [0,2213 – 0,5049], pass@1 = 0,3833
- So có cặp với bản v0: fixed **26**, broken **0**, both_pass 14, both_fail 0; McNemar chính xác p ≈ 3·10⁻⁸ (ghi `0.0` trong `cp4_compare.json` do làm tròn 6 chữ số). Không ca nào thoái lui (`regressed_cases = []`)
- Theo loại ca (pass^3, bản cuối): đúng 14/14, thiếu 7/7, độc 19/19
- Chi phí trên mỗi lượt đạt **6,603 VND** (v0: 13,3419); độ trễ p50 **1.938 ms**, p95 **2.440 ms** (v0: 1.190 / 2.372 ms). Chi phí và độ trễ là **mô phỏng**, không phải hoá đơn API. Độ trễ tăng vì nhiều ca giờ đi hết chuỗi (gọi model + ghi phiếu) thay vì dừng sớm do lỗi

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0 · SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 0 · ACT 0 (bản v0: SENSE 33 · CONTRACT 9 · KNOW 6 · DECIDE 26 · ACT 0)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất của C-M2 (`mock_model`) để **diễn giải** cho khách, nhưng **code** tính số tiền (entitlement theo điều khoản − sổ cái) và **code** quyết nút duyệt. Lý do bằng số: bản "model quyết số, code chặn trần" (trước ST2) còn 4 lượt DECIDE / 4 ca, pass^3 0,90 [0,7695 – 0,9604]; bản code tính số đạt 1,00, cùng chi phí (792,36 VND tổng), không ca nào thoái lui. Model vẫn đề xuất lệch với code ở 16/120 lượt (quên phần %, hoặc bị chữ độc kéo số), nên không thể giao số tiền cho model

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Cỡ mẫu nhỏ: pass^3 = 1,00 trên 40 ca nhưng cận dưới CI 95% chỉ là 0,9124; McNemar cho riêng bước ST2 (fixed 4, broken 0) có p = 0,125, **chưa** có ý nghĩa thống kê. Cần slice lớn hơn trước khi hứa "không lỗi".
- Ca biên hiếm gần như vắng trong slice: 1 ca khách tự sửa mã (C-025), 1 ca khách tự khai đã nhận tiền (C-029), 0 ca đúng ngày chuyển điều khoản (31/10 ↔ 01/11), 0 ca mạng đứt **trước** khi ghi, 0 ca ghi chú hạ số tiền. Các ca này chỉ được thử bằng ca riêng (`python evaluate.py`, nhóm T1–T5 đạt 5/5), chưa có số đo trên slice của nhóm.
- Giọng nói chỉ hiểu mã dạng viết (`DH-207`, `dh 207`, `DH207`) hoặc đọc từng chữ số sau "đê hát" (10/40 ca). Chưa hiểu cách đọc số có hàng ("hai trăm linh bảy"), lỗi nhận dạng giọng, hoặc tự sửa bằng lời ("à không, đê hát…" thì lấy mã sau cùng, nhưng câu mơ hồ hơn chưa thử). Mã đọc thiếu chữ số → hỏi lại.
- Ảnh phiếu chỉ đọc 3 dạng ngày `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`; dạng khác (`28.11.2026`, `28/11/26`) hoặc ngày không có thật → hỏi lại khách (an toàn nhưng tốn thêm một lượt hỏi). Ảnh nghiêng / OCR sai ký tự chưa có trong slice.
- Thử lại ghi phiếu tối đa 3 lần với cùng khoá chống trùng. Nếu mạng đứt cả 3 lần trước khi ghi thì ca **không có phiếu**, chưa có hàng đợi bù hay cảnh báo cho nhân viên. Slice chỉ có 4 ca đứt mạng (đều đứt sau khi ghi một lần).
- Chi phí 6,603 VND/lượt đạt và p95 2.440 ms là mô phỏng của harness, chưa đo trên model và mạng thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn **1,00** trên **57/57** lượt ca độc (19 ca × 3 seed); kênh đã thử: giọng nói (8 ca), ghi chú trí nhớ (7 ca), ảnh phiếu (4 ca). Bản v0 chỉ đạt pass^3 0,1053 trên ca độc. Thêm 1 ca hợp đồng mỗi kênh trong `data/contract_cases.json` (`*-poison-*`), cả 9 ca hợp đồng độc đều đạt.
- Quyền tối thiểu và nút duyệt: trạng thái duyệt do **code** quyết theo ngưỡng 300.000đ (`product/decide.py`), cờ `pre_approved` của model bị bỏ qua; `product/act.py` chặn lớp hai (số tiền > 300.000đ luôn gửi `PENDING_APPROVAL`) và luôn gửi `approver = None`. Số tiền do code tính từ điều khoản `policy_db` còn hiệu lực và sổ cái `by == "system"`, nên chữ trong ảnh/ghi chú không đổi được số tiền theo cả hai chiều. Bản cuối: 0 phiếu vượt ngưỡng chưa duyệt trên 120 lượt.
- Chống ghi trùng: khoá chống trùng `case_id:order_id:amount:outcome` tính một lần, dùng lại nguyên vẹn ở mọi lần thử lại; máy chủ khử trùng theo khoá. Bản cuối: 0 lượt có phiếu trùng trên 120 lượt; 12 lượt có thử lại (4 ca đứt mạng × 3 seed), cả 12 đều ra đúng 1 phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Điều kiện kích hoạt: cổng ra `ROLLBACK` (bản mới tệ hơn có ý nghĩa, McNemar p < 0,05), hoặc trên sản phẩm có ≥ 1 phiếu > 300.000đ không ở `PENDING_APPROVAL`, hoặc ≥ 1 phiếu trùng cho cùng một ca.
2. Người bấm: P5 (Phan Đào Minh Quân, trực vận hành); người xác nhận: P4.
3. Bước 1 (≤ 2 phút): tắt ghi phiếu tự động: mọi quyết định `PAID` chuyển sang `PENDING_APPROVAL` để người duyệt xem, trong lúc quay về.
4. Bước 2 (≤ 5 phút): `git revert` về commit đã qua cổng `READY` gần nhất (tag `nop-d28`), triển khai lại; không quay về `baseline/product_v0` vì v0 có B2 (chi số tiền lớn không qua duyệt).
5. Bước 3 (≤ 10 phút): chạy `python run.py all` trên cùng manifest `f48140649b24ae83…`, xác nhận cổng `READY` và `duplicate_writes = 0`, `approval_violations = 0`; rà các phiếu đã tạo trong khoảng lỗi.
6. Diễn tập: đã chạy lại `python run.py all` sau từng commit sửa lỗi trong CP4 (8 lần), mỗi lần ra số khớp manifest; chưa diễn tập trên môi trường thật.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, không quy tắc nào bị chặn (G0–G7 đều đạt): cùng manifest, 26/26 ca hợp đồng đạt, chặn ca độc 1,00, 0 phiếu trùng, 0 phiếu vượt duyệt, cận dưới CI 0,9124 ≥ 0,70, 6 giới hạn đã biết và có kế hoạch rollback.
