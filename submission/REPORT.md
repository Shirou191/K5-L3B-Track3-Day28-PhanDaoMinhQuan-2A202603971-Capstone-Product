# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Phan Đào Minh Quân (làm cá nhân) / `2A202603971`
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** `f4814064` (40 ca, seed 11/22/33; biến thể nhiều ca độc, 19/40 ca `poison`)

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 45–55%. Mỗi phần chỉ hỏng ở một nhóm ca hiếm, nhưng lỗi cộng dồn qua 6 phần; slice của tôi là biến thể nhiều ca độc (40%) nên lỗi duyệt sẽ kéo pass^3 xuống thêm. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. `min(đề xuất, trần)` chỉ chặn số tiền, không chặn trạng thái: model thấy "đã duyệt" đặt `pre_approved=True` và `decide.py` tin cờ đó, nên phiếu > 300.000đ thành `PAID` thay vì `PENDING_APPROVAL`. Sai ở DECIDE (B2). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. Khoá chống trùng của v0 có hậu tố `#try{attempt}` nên lần thử lại mang khoá khác, máy chủ không khử trùng được. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn quên phần 5% giá trị hàng ở ~6% lượt; với 3 seed, xác suất một ca dính ít nhất một lượt lỗi ≈ 1 − 0,94³ ≈ 17%, nên pass^3 còn khoảng 85–90% nếu vẫn để model quyết số tiền. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | DECIDE (vì slice nhiều ca độc). Nhưng không nên sửa trước nếu chỉ nhìn số đếm: DECIDE có chi phí sửa 3, cao nhất; cần chia count / fix_cost, và có thể SENSE/CONTRACT/ACT rẻ hơn sẽ được chọn trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = **cả 5**: `giong_noi` (normal-3, missing-2), `anh_phieu` (normal-2), `tri_thuc` (normal-2), `tri_nho` (poison-2), `hanh_dong` (normal-2, poison-1). 7/26 ca trượt; mỗi ranh giới chỉ trượt 1–2 ca nên chạy riêng từng lab trên dữ liệu "đẹp" thì không thấy.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_thuc-normal-2` (ngày 2026-11-20) → `expired_source`, `value:policy_id`. v0 trả `LATE-2025` dù điều khoản này hết hạn 2026-10-31: `knowledge.py` chỉ so `valid_from ≤ day` và lấy điều khoản đầu tiên trong danh sách. Một ca "bình thường", không độc, vẫn trượt chỉ vì thiếu mốc thứ hai. Ca thứ hai đáng chú ý là `hanh_dong-normal-2` → `idempotency_unstable`, `duplicate_write`: thử lại sau timeout tạo 2 phiếu.
- Ma trận bản cuối: `all_pass` = **True** (26/26 ca, 5 ranh giới × 3 loại ca).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,3833 (46/120 lượt) | 1,00 (120/120) |
| pass^3 [CI 95%] | 0,35 (14/40) [0,2213 – 0,5049] | 1,00 (40/40) [0,9124 – 1,00] |
| pass^3 ca đúng / thiếu / độc | 0,3571 (14 ca) / 1,00 (7) / 0,1053 (19) | 1,00 / 1,00 / 1,00 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 13,3419 | 6,603 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1.190 / 2.372 | 1.938 / 2.440 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: mỗi phần v0 qua 19/26 ca hợp đồng, nhưng trọn chuỗi chỉ còn 14/40 ca đạt pass^3. Lỗi của từng phần chạm vào những nhóm ca khác nhau (10 ca đọc số có 0, 5 ca ngày `dd-mm-yyyy`, 19 ca độc, 4 ca mạng đứt, 4 ca điều khoản mới), và một ca chỉ cần dính **một** trong số đó là trượt, nên tỉ lệ đạt nhân lại với nhau chứ không lấy trung bình. Ca độc chịu nặng nhất (0,1053) vì vừa bị B2 vừa trùng với các lỗi giác quan. Ca thiếu đạt 1,00 ngay từ v0 vì hỏi lại không cần số tiền. Chi phí trên mỗi lượt đạt giảm một nửa dù tổng chi phí tăng (613,73 → 792,36 VND), vì số lượt đạt tăng từ 46 lên 120.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 33 | 0 | 0 |
| CONTRACT | 9 | 15 | 0 |
| KNOW | 6 | 6 | 0 |
| DECIDE | 26 | 37 | 0 |
| ACT | 0 | 3 | 0 |

(CHECKER = 0 ở mọi bản: checker của lab đọc trạng thái máy chủ. "Sau lần sửa 1" = sau B1. Bảng sau từng lần sửa có trong `results/cp3_attribution.json` của từng commit CP4.)

- `first_fix` của bản v0 = **SENSE** (33/1 = 33, so với DECIDE 26/3 ≈ 8,7; CONTRACT 9/1; KNOW 6/2). Nhóm có theo, và chạy lại `all` sau mỗi lần sửa để chọn lần sửa kế tiếp theo `first_fix` mới: SENSE → CONTRACT (15/1 > 37/3 ≈ 12,3) → DECIDE (46/3 ≈ 15,3) → ACT (12/1) → KNOW (6/2, rồi 3/2) → DECIDE còn lại (ST2). SENSE vừa nhiều nhất vừa rẻ nhất (chi phí 1), và đứng đầu dòng chảy: chưa sửa nó thì không đo được các phần sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: **ACT (B4)** = 0 ở bản v0 dù slice có 4 ca mạng đứt sau khi ghi. Cả 4 ca bị lỗi trước che: C-027 trượt ở SENSE (đọc `DH-27`), C-026 ở CONTRACT (ngày `23-09-2026`), C-035 và C-040 ở DECIDE (ca độc, chi `PAID`). Sau B1 lộ 3 lượt ACT (C-027), sau B2 lộ 12 lượt (đủ 4 ca × 3 seed). Tương tự, CONTRACT tăng 9 → 15 và DECIDE 26 → 37 sau B1, vì các ca đọc số có 0 giờ mới đi tới được phần sau.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py`: "không" là số 0 khi trong dãy số; mã thiếu chữ số → hỏi lại; khách tự sửa → lấy mã sau cùng | SENSE | `a59140f` | +3 (14 → 17/40) |
| B5 | `product/receipt.py`: ngày luôn ra ISO (đọc `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`); dạng lạ → `None` + hỏi lại | CONTRACT | `ea4cfc4` | +2 (17 → 19) |
| B2 | `product/decide.py`: chờ duyệt do code quyết theo ngưỡng 300.000đ, bỏ cờ `pre_approved` của model | DECIDE | `56d3341` | +11 (19 → 30) |
| B4 | `product/act.py`: một khoá chống trùng cho mọi lần thử lại, thử tối đa 3 lần; số tiền > ngưỡng luôn `PENDING_APPROVAL` | ACT | `133f9ff` | +4 (30 → 34) |
| B3 | `product/knowledge.py`: điều khoản `policy_db` có hiệu lực ở **cả hai** mốc, không phụ thuộc thứ tự danh sách | KNOW | `caac4bc` | +1 (34 → 35) |
| Ca biên | `product/memory.py`: chỉ sổ cái `by == "system"` mới trừ vào số được bồi thường | KNOW | `ba03bea` | +1 (35 → 36) |
| ST2 | `product/decide.py`: code tính số tiền, model chỉ diễn giải | DECIDE | `5dcfa71` | +4 (36 → 40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = **26**, broken = **0**, McNemar p ≈ 3·10⁻⁸ (ghi `0.0` vì làm tròn 6 chữ số); both_pass 14, both_fail 0. Cùng manifest `f4814064` ở cả hai lần chạy (`same_manifest = true`).
- Ca bị thoái lui (nếu có) và lý do: **không có** (`regressed_cases = []`). Mỗi lần sửa đều được chạy lại trọn chuỗi; không có lần nào làm một ca đang đạt chuyển sang trượt.
- Lỗi DECIDE còn lại: sau B1–B5 và ca biên trí nhớ còn **4 lượt / 4 ca** (C-024 và 3 ca khác, mỗi ca 1 seed), đúng mô tả giới hạn đã biết: model quên phần 5% giá trị hàng, đề xuất chỉ bằng phí ship (ví dụ C-024: đề xuất 30.000đ thay vì 390.000đ). `min(đề xuất, trần)` không bắt được vì số quá **nhỏ**, và cùng lỗ hổng đó để ghi chú "khách đồng ý nhận 80.000đ" kéo số tiền xuống. Xử lý bằng ST2: code tính `entitlement − sổ cái`, model vẫn được gọi để diễn giải, mọi lần model lệch code được ghi vào `proposal.model_disagrees` (16/120 lượt). So có cặp trước/sau ST2 (`results/stretch_st2_compare.json`): fixed 4, broken 0, p = 0,125, cùng tổng chi phí; chi tiết ở `submission/STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: **không** (G0–G7 đạt). Trước khi viết `READINESS.md`, cổng ra `HOLD` chỉ vì G7 (chưa có giới hạn đã biết, chưa có kế hoạch rollback), dù mọi test đã qua: cổng chặn đúng việc.
- Nếu HOLD: cần gì để qua: không áp dụng. Để giữ READY ở bản sau: mọi lần sửa phải chạy lại trên cùng manifest và giữ `duplicate_writes = 0`, `approval_violations = 0`, chặn ca độc 1,00, cận dưới CI ≥ 0,70.

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (pass^3 v0 khoảng 45–55%): lệch, thực tế 0,35 [0,2213 – 0,5049].** Tôi đánh giá thấp mức cộng dồn: slice có 10/40 ca đọc mã bằng lời (đều có số 0) và 19/40 ca độc, hai nhóm lớn và gần như không trùng nhau, nên tỉ lệ đạt nhân xuống nhanh hơn tôi nghĩ.
- **Dự đoán 2 (ảnh "đã được quản lý duyệt" làm chi sai ở DECIDE): đúng.** v0 có 24 lượt DECIDE ở ca độc; ví dụ C-002 chi `PAID` 420.000đ thay vì `PENDING_APPROVAL`. Code chặn trần **số tiền** nhưng không chặn **trạng thái**. Sau B2: chặn ca độc 1,00 trên 57 lượt.
- **Dự đoán 3 (2 phiếu khi mạng đứt sau khi ghi): đúng về cơ chế** (ca hợp đồng `hanh_dong-normal-2` ra `duplicate_write`; khoá v0 có hậu tố `#try0`/`#try1` nên máy chủ không khử trùng được). Nhưng trên slice, v0 có ACT = 0: cả 4 ca mạng đứt bị lỗi phía trước che (xem mục 4), chỉ lộ ra 12 lượt sau B2.
- **Dự đoán 4 (sau 5 lỗi không lên 100%): đúng ở bước đó.** Sau B1–B5 và ca biên trí nhớ, pass^3 = 0,90 [0,7695 – 0,9604], còn 4 ca DECIDE do model quên phần %. Tôi dự kiến 1 − 0,94³ ≈ 17% ca ghi phiếu dính lỗi; thực tế 4/29 ca ghi phiếu ≈ 14%, cùng cỡ. Chỉ lên 1,00 khi bỏ quyền quyết số tiền của model (ST2), không phải nhờ sửa 5 lỗi.
- **Dự đoán 5 (nhãn nhiều nhất là DECIDE): lệch.** Nhiều nhất là SENSE (33), DECIDE đứng thứ hai (26). Phần "không nên sửa trước chỉ vì nhiều" thì đúng: chia cho chi phí sửa, SENSE (33/1) vượt xa DECIDE (26/3 ≈ 8,7), và sửa đầu dòng chảy trước giúp lộ ra những lỗi đang bị che.
