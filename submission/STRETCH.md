# Phần mở rộng · ST2: code tính tiền, model chỉ diễn giải

Chỉ làm ST2. ST1 chưa làm (cần sản phẩm capstone thật).

## Thay đổi

`product/decide.py`, commit `5dcfa71`. Trước ST2 (commit `ba03bea`, đã sửa đủ B1–B5): model đề xuất số tiền, code lấy `min(đề xuất, trần)`. Sau ST2: code tính `amount = entitlement(điều khoản policy_db, phí ship, giá trị hàng) − sổ cái hệ thống`. Model **vẫn được gọi** (cùng prompt, cùng chi phí token) để diễn giải cho khách; đề xuất của model được giữ trong `decision.proposal` kèm `model_amount` và `model_disagrees` để giám sát.

## Chứng minh

Tái hiện: `python -m stretch.st2_compare` → `results/stretch_st2_compare.json`. Bản trước ST2 được tái tạo bằng cách chỉ thay `decide.py` bằng bản ở `ba03bea` (`stretch/pre_st2/decide.py`). Cùng manifest `f4814064`, cùng seed 11/22/33.

| | Trước ST2 | Sau ST2 |
|---|---|---|
| Bảng nhãn | DECIDE 4, còn lại 0 | tất cả 0 |
| pass@1 | 0,9667 | 1,00 |
| pass^3 [CI 95%] | 0,90 [0,7695 – 0,9604] | 1,00 [0,9124 – 1,00] |
| Tổng chi phí (VND, mô phỏng) | 792,36 | 792,36 |
| Chi phí trên mỗi lượt đạt | 6,8307 | 6,603 (−0,2277) |
| Độ trễ p50 / p95 (ms) | 1.938 / 2.440 | 1.938 / 2.440 |

So có cặp theo ca (pass^3): both_pass 36, fixed **4** (C-001, C-024, C-028, C-030), broken **0**, McNemar chính xác p = **0,125**. Với chỉ 4 cặp lệch, p = 2 × 0,5⁴ = 0,125 là nhỏ nhất có thể, nên kết quả chưa có ý nghĩa thống kê trên slice này. Điều chắc chắn hơn là cơ chế: 4 lượt trượt đều đúng mẫu "model quên phần 5%" (ví dụ C-024 seed 11: model 30.000đ, đúng 390.000đ), và ST2 cũng bịt được ca biên "ghi chú hạ số tiền" (`evaluate.py` T5: trước ST2 chưa đạt, sau đạt). Sau ST2, model vẫn lệch với code ở 16/120 lượt: những lượt đó trước đây hoặc trượt, hoặc chỉ đạt nhờ `min()` chặn chiều lên.

Chi phí không đổi vì model vẫn được gọi y như trước; chi phí trên mỗi lượt đạt giảm chỉ vì có thêm 4 lượt đạt.

## Khi nào nên để model quyết số, khi nào không

- **Không** để model quyết khi số tiền có công thức xác định từ dữ liệu có cấu trúc (điều khoản, phí, giá trị hàng, sổ cái), như ở đây. Model chỉ thêm rủi ro (quên một số hạng, bị chữ không tin cậy kéo số lên hoặc xuống) mà không thêm thông tin, còn `min()` chỉ chặn được một chiều.
- **Có thể** để model đề xuất khi số tiền cần đánh giá từ dữ liệu phi cấu trúc mà luật không mã hoá được (ví dụ mức hư hỏng trên ảnh). Khi đó vẫn phải: code chặn cả hai chiều (sàn và trần), code quyết nút duyệt, và đo độ lệch model–quy tắc như một chỉ số giám sát.
