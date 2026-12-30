# Phân tích và thiết kế: nhập lô mã đơn Ahamove

## 1. Input / Output

Dữ liệu khởi tạo từ `make_stock()`: 5 mã có sẵn `["AH000101", "AH000102", "AH000105", "AH000109", "AH000112"]`. Mã hợp lệ gồm tiền tố `AH` và đúng 6 chữ số sau khi bỏ khoảng trắng đầu/cuối và viết hoa. Mọi vị trí tính từ `1`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo / hành vi trong các bẫy |
|---|---|---|---|
| **1. Xem các mã đã nhập** | Chọn `"1"` (`str`) | Từng dòng `<stt>. <mã>` (bắt đầu từ `1`), dòng cuối `Có <n> mã` | Luôn giữ đúng thứ tự nhập từ `stock`. |
| **2. Kiểm tra lô** | Chọn `"2"`, chuỗi các mã cách nhau bởi dấu phẩy (`str`) | Không lặp: `Lô <n> mã: không có mã lặp`<br>Có lặp: `Lô <n> mã: mã thứ <j> lặp lại mã thứ <i> (<mã>)` | **Bẫy 1** (khác kiểu chữ/khoảng trắng): `ah000201` và `AH000201 ` chuẩn hóa thành cùng `AH000201` trước khi so.<br>**Bẫy 2** (nhiều cặp lặp): lô `201, 202, 203, 202, 201` báo `mã thứ 4 lặp lại mã thứ 2 (AH000202)`.<br>**Bẫy 4** (lô rỗng / có mã sai): in `Lỗi: Lô không có mã nào` hoặc `Lỗi: Mã đơn không hợp lệ: <chuỗi>`, không thay đổi hệ thống.<br>**Bẫy 5** (200.000 mã): chạy 1 lượt trong `< 2` giây. |
| **3. Nhập lô** | Chọn `"3"`, chuỗi các mã cách nhau bởi dấu phẩy (`str`) | `Đã nhập <a> mã, bỏ <b> mã trùng`<br>Nếu `b > 0` in thêm: `Mã bị bỏ: <mã 1>, <mã 2>, ...` | **Bẫy 1**: chuẩn hóa toàn bộ lô trước khi kiểm tra trùng.<br>**Bẫy 3** (trùng cả trong lô lẫn hệ thống): mã lặp trong lô chỉ thêm 1 lần; mã đã có từ trước bị bỏ; danh sách `Mã bị bỏ` giữ đúng thứ tự gặp.<br>**Bẫy 4** (lô rỗng / chỉ cần 1 mã sai): `parse_batch` báo lỗi ngay trước khi gọi `import_batch`, nên **không nhập bất kỳ mã nào** của lô.<br>**Bẫy 5**: 250.000 mã nhập xong trong `< 2` giây nhờ tập `known`. |
| **4. Tra một mã** | Chọn `"4"`, chuỗi một mã đơn (`str`) | Có trong hệ thống: `Mã <mã> ở vị trí <i>`<br>Chưa có: `Chưa có mã <mã>` | **Bẫy 1**: nhập ` ah000202 ` vẫn chuẩn hóa thành `AH000202` và tra đúng vị trí.<br>**Bẫy 4** (mã sai định dạng, VD `202`): in `Lỗi: Mã đơn không hợp lệ: 202`.<br>**Bẫy 5**: tra trực tiếp trong từ điển `positions` ($O(1)$), không duyệt `list`. |
| **5. Thoát** | Chọn `"5"` (`str`) | `Hệ thống có <n> mã. Tạm biệt!` và kết thúc | Dừng chương trình an toàn. |
| **Chọn menu sai** | Chuỗi khác `"1"`..`"5"` (VD `"0"`, `""`) | *(Không hợp lệ)* | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu chính, không dừng chương trình. |

## 2. Luồng chương trình

### Các bước thực thi (mã giả)

```text
B1: Khởi tạo dữ liệu song song:
    stock     <- make_stock()
    known     <- set(stock)
    positions <- {code: pos với pos = 1..len(stock)}
B2: Lặp vô hạn:
    2.1. Gọi show_menu() để in menu chính (1-5)
    2.2. Đọc choice <- input("Chọn chức năng (1-5): ").strip()
    2.3. Nếu choice == "1":
            Duyệt (pos, code) trong enumerate(stock, 1):
                In "<pos>. <code>"
            In "Có <len(stock)> mã"
    2.4. Ngược lại nếu choice == "2":
            Đọc chuỗi lô, gọi codes <- parse_batch(raw_batch)
            Nếu ValueError -> in "Lỗi: <thông báo>" và quay lại đầu vòng lặp
            Gọi dup <- first_duplicate(codes)
            Nếu dup is None:
                In "Lô <len(codes)> mã: không có mã lặp"
            Ngược lại (first_pos, dup_pos) <- dup:
                In "Lô <len(codes)> mã: mã thứ <dup_pos> lặp lại mã thứ <first_pos> (<codes[dup_pos - 1]>)"
    2.5. Ngược lại nếu choice == "3":
            Đọc chuỗi lô, gọi codes <- parse_batch(raw_batch)
            Nếu ValueError -> in "Lỗi: <thông báo>" và quay lại đầu vòng lặp (không nhập mã nào)
            Ghi lại old_count <- len(stock)
            Gọi (added_count, skipped_codes) <- import_batch(stock, known, codes)
            Với mỗi pos từ old_count + 1 đến len(stock):
                positions[stock[pos - 1]] <- pos
            In "Đã nhập <added_count> mã, bỏ <len(skipped_codes)> mã trùng"
            Nếu skipped_codes không rỗng:
                In "Mã bị bỏ: " + nối skipped_codes bằng ", "
    2.6. Ngược lại nếu choice == "4":
            Đọc raw_code, gọi pos <- position_of(positions, raw_code)
            Nếu ValueError -> in "Lỗi: <thông báo>" và quay lại đầu vòng lặp
            Chuẩn hóa code <- normalize(raw_code)
            Nếu pos is None:
                In "Chưa có mã <code>"
            Ngược lại:
                In "Mã <code> ở vị trí <pos>"
    2.7. Ngược lại nếu choice == "5":
            In "Hệ thống có <len(stock)> mã. Tạm biệt!"
            Thoát vòng lặp (kết thúc chương trình)
    2.8. Ngược lại:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Các bước, lưu đồ của `first_duplicate`; chạy tay

### Các bước của thuật toán `first_duplicate(codes)`

- **B1**: Khởi tạo từ điển rỗng `seen_positions = {}` (ánh xạ `mã -> vị trí xuất hiện đầu tiên tính từ 1`) và biến chỉ số `current_pos = 1`.
- **B2**: Lặp trong khi `current_pos <= len(codes)`:
  - **B2.1**: Lấy `code = codes[current_pos - 1]`.
  - **B2.2**: Tra trước xem `code` đã có trong `seen_positions` chưa:
    - Nếu **Đúng**: trả về ngay cặp `(seen_positions[code], current_pos)` và kết thúc (đảm bảo đây là **lần lặp gặp đầu tiên** khi duyệt từ trái sang).
    - Nếu **Sai**: ghi nhận `seen_positions[code] = current_pos`.
  - **B2.3**: Tăng `current_pos` lên 1.
- **B3**: Nếu duyệt hết toàn bộ danh sách mà không gặp mã lặp, trả về `None` và kết thúc.

### Lưu đồ của `first_duplicate(codes)`

```mermaid
flowchart TD
    Start(["Bắt đầu: codes"]) --> B1["seen_positions = {}<br/>current_pos = 1"]
    B1 --> B2{"current_pos <= len(codes)?"}
    B2 -- "Sai" --> RetNone(["Trả về None"])
    B2 -- "Đúng" --> B21["code = codes[current_pos - 1]"]
    B21 --> B22{"code có trong seen_positions?"}
    B22 -- "Đúng" --> RetDup(["Trả về (seen_positions[code], current_pos)"])
    B22 -- "Sai" --> B23["seen_positions[code] = current_pos<br/>current_pos = current_pos + 1"]
    B23 --> B2
```

### Bảng chạy tay với lô `AH000201, AH000202, AH000203, AH000202, AH000201`

| Mã thứ | Mã | Đã gặp chưa? | Từ điển `seen_positions` sau bước |
|---|---|---|---|
| `1` | `AH000201` | Chưa | `{"AH000201": 1}` |
| `2` | `AH000202` | Chưa | `{"AH000201": 1, "AH000202": 2}` |
| `3` | `AH000203` | Chưa | `{"AH000201": 1, "AH000202": 2, "AH000203": 3}` |
| `4` | `AH000202` | **Rồi** (vị trí đầu là `2`) | **Dừng ngay**, trả về `(2, 4)` (không xét đến mã thứ `5` là `AH000201`) |

Kết quả trả về là `(2, 4)` — tức mã thứ 4 lặp lại mã thứ 2 (`AH000202`), tránh được **Bẫy 2** (không báo nhầm mã thứ 5 lặp mã thứ 1).

## 4. Ba cấu trúc dữ liệu song song

Chương trình duy trì song song `stock` (`list`), `known` (`set`) và `positions` (`dict`) vì **không có một cấu trúc đơn lẻ nào vừa truy cập theo chỉ số thứ tự gọn nhẹ như `list`, vừa kiểm tra tồn tại / tra vị trí trong $O(1)$ như bảng băm**:

| Cấu trúc | Kiểu dữ liệu | Câu hỏi mà cấu trúc trả lời | Dùng ở chức năng nào | Phải cập nhật khi nào |
|---|---|---|---|---|
| `stock` | `list` | *"Hệ thống đang có những mã nào, theo đúng thứ tự đã nhập? Tổng cộng bao nhiêu mã?"* | Chức năng 1 (in danh sách đánh số `1..n`), Chức năng 5 (đếm tổng số mã). | Khởi tạo bằng `make_stock()`; thêm mã mới vào cuối (`stock.append(code)`) trong Chức năng 3 (`import_batch`). |
| `known` | `set` (bảng băm) | *"Mã X đã tồn tại trong hệ thống (hoặc đã xuất hiện trước đó trong lô đang nhập) hay chưa?"* trong $O(1)$ trung bình. | Chức năng 3 (`import_batch`) để lọc mã trùng nhanh mà không phải duyệt `stock`. | Khởi tạo từ `set(stock)`; thêm ngay mỗi mã mới vào tập (`known.add(code)`) ngay trong vòng lặp của `import_batch`. |
| `positions` | `dict` (bảng băm) | *"Mã X đang nằm ở vị trí thứ mấy (tính từ 1) trong hệ thống?"* trong $O(1)$ trung bình. | Chức năng 4 (`position_of`) để tra vị trí tức thời không duyệt `list`. | Khởi tạo từ `{code: pos for pos, code in enumerate(stock, 1)}`; cập nhật thêm cặp `positions[code] = pos` cho tất cả các mã mới được nối vào cuối `stock` ngay sau khi Chức năng 3 gọi `import_batch`. |

**Lưu ý đồng bộ**: Nếu quên cập nhật `known`, Chức năng 3 sẽ nhập trùng mã vừa thêm. Nếu quên cập nhật `positions`, Chức năng 4 sẽ báo `Chưa có mã` đối với các mã mới nhập ở Chức năng 3. Chức năng 2 (Kiểm tra lô) không sửa hệ thống nên không cập nhật cấu trúc nào.

## 5. Số phép so và Big-O

### Số phép so sánh của bản cũ với lô `n = 200.000` mã không lặp

- Trong bản cũ (`first_duplicate` dùng 2 vòng lặp lồng nhau): khi không có mã lặp, mã thứ $j$ ($0$-indexed, $j = 0, 1, \dots, n - 1$) phải so sánh với toàn bộ $j$ mã đứng trước nó.
- Tổng số phép so sánh:
  $$\sum_{j=0}^{n-1} j = \frac{n(n - 1)}{2} = \frac{200{,}000 \times 199{,}999}{2} = 19{,}999{,}900{,}000 \approx 2 \times 10^{10}$$
- Gần **20 tỷ phép so sánh**, khiến chương trình chạy mất nhiều giờ trong Python.
- Với bản mới (duyệt một lượt kết hợp `dict`), mỗi mã chỉ thực hiện **1 lần tra bảng băm** và **1 lần ghi vào bảng băm** -> tổng cộng chỉ khoảng `200.000` thao tác $O(1)$, chạy xong trong chưa đầy `0.1` giây (nhanh hơn khoảng **100.000 lần**).

### Bảng so sánh Big-O (cách cũ vs cách mới)

Gọi $N$ là số mã hiện có trong hệ thống (`len(stock)`), $M$ là số mã trong lô cần xử lý (`len(codes)`).

| Thao tác | Cách cũ (dùng `list`) | Cách mới (dùng bảng băm `set`/`dict`) | Giải thích ngắn |
|---|---|---|---|
| **Kiểm tra lô (`first_duplicate`)** | $O(M^2)$ | $O(M)$ trung bình | Cũ: mỗi mã so với mọi mã đứng trước. Mới: duyệt 1 lượt, tra/ghi `dict` trong $O(1)$. |
| **Nhập lô (`import_batch`)** | $O(M \cdot (N + M))$ (khi $N = 0$ là $O(M^2)$) | $O(M)$ trung bình | Cũ: mỗi mã trong lô phải duyệt tuyến tính `list` `stock` (dài dần từ $N$ đến $N+M$). Mới: tra và thêm vào `set` `known` tốn $O(1)$ cho mỗi mã, `stock.append` tốn $O(1)$ khấu hao. |
| **Tra một mã (`position_of`)** | $O(N)$ | $O(1)$ trung bình | Cũ: duyệt `stock` hoặc dùng `stock.index(code)`. Mới: gọi `positions.get(code)` trực tiếp trên bảng băm. |
