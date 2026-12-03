# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled` | `orders`: `list[tuple]`; mỗi bộ `(mã, trạng thái)`. | Số đơn hủy đã xóa là `int`; giữ lại các bộ không hủy theo thứ tự. | Danh sách rỗng hoặc không có đơn hủy: `0`, list không đổi. Tất cả hủy: số đơn hủy, list thành rỗng. |
| `keep_last` | `orders`: `list`; `k`: số nguyên. | Số phần tử bị bỏ là `int`; `orders` còn đúng `k` phần tử cuối. | `k <= 0`: bỏ hết, trả `len(orders)` ban đầu. `k >= len(orders)` hoặc đúng bằng độ dài: không bỏ phần tử, trả `0`. |
| `cleanup_message` | `orders`: `list[tuple]`; `k`: số nguyên. | Chuỗi thông báo có số đơn hủy xóa, số đơn cũ bỏ, và số đơn còn lại. | Kết hợp các bẫy trên; khi không còn đơn nào, thông báo có `còn 0 đơn`. |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

Với ví dụ `GF1,DONE; GF2,CANCELLED; GF3,cancelled`, bản cũ duyệt chỉ số và gọi `remove(order)`:

| Lượt | Trước khi duyệt | Hành động | Sau |
|---|---|---|---|
| 0 | `GF1, GF2, GF3` | bỏ `GF2` bằng `remove` | `GF1, GF3` |
| 1 | Chỉ số tăng từ 1 lên 2 | bỏ qua vị trí hiện tại là `GF3` | `GF1, GF3` |

Vì vòng lặp tăng chỉ số trong khi phần còn lại dịch sang trái, đơn hủy đứng liền nhau bị bỏ sót. Mỗi `remove` phải tìm phần tử từ đầu và dịch tất cả phần tử sau nó sang trái; với `n` đơn hủy liên tiếp, có thể phải dịch khoảng `n(n-1)/2` tham chiếu. Lệnh `remove` trong trường hợp xấu có tổng thời gian `O(n²)`.

## 3. Cách dọn một lượt; chạy tay ví dụ

| Bước | Chỉ số đọc | Chỉ số ghi | List |
|---|---|---|---|
| Ban đầu | 0 | 0 | `[GF1(DONE), GF2(CANCELLED), GF3(cancelled), GF4(DONE), GF5(PENDING), GF6(Cancelled), GF7(DONE)]` |
| Đọc GF1 | 0 | 0 | ghi GF1 tại 0 |
| Đọc GF2 | 1 | 1 | bỏ hủy, không ghi |
| Đọc GF3 | 2 | 1 | bỏ hủy, không ghi |
| Đọc GF4 | 3 | 1 | ghi GF4 tại 1 |
| Đọc GF5 | 4 | 2 | ghi GF5 tại 2 |
| Đọc GF6 | 5 | 3 | bỏ hủy, không ghi |
| Đọc GF7 | 6 | 3 | ghi GF7 tại 3 |
| Cắt thừa | - | 4 | `[GF1, GF4, GF5, GF7]` |

Mỗi đơn được duyệt đúng một lần. `read_index` chỉ được vòng lặp cung cấp; `write_index` đếm vị trí ghi kế tiếp. Khi gặp đơn hủy, tăng số đã xóa; khi không hủy, ghi đè tại `write_index` rồi tăng nó. Cuối cùng, slice `orders[write_index:] = []` xóa phần đuôi thừa. Lệnh cắt chỉ làm `removed = n - write_index` thao tác dời/xóa; dù có thêm một lượt cắt, tổng vẫn là `O(n)`.

## 4. keep_last có ghi đè không

Với `n=7`, `k=3`, phần cuối là chỉ số `start=4` gồm `GF5, GF6, GF7`. Sau bước xóa hủy, `n=4`, `k=3`, start=`1` và các phần tử cuối là `GF4, GF5, GF7`.

Hàm dời từng phần tử sang trái: `orders[0]=orders[1]`, `orders[1]=orders[2]`, `orders[2]=orders[3]`. Khi ghi tại chỉ số thấp hơn `start+i`, phần tử nguồn nằm ở chỉ số cao hơn hoặc bằng chỉ số ghi. Do đó đơn cuối chưa được dời không bị ghi đè. Sau vòng dời, lệnh `orders[k:] = []` cắt đuôi thừa. Giải pháp này không tạo list mới bên ngoài và giữ nguyên object ban đầu.

Một bạn đề xuất `orders = [o for o in orders if not is_cancelled(o[1])]` trong hàm chỉ gán biến cục bộ sang một list mới. Biến bên ngoài vẫn trỏ list cũ, nên `same is orders` là `False` nếu sau đó kiểm tra object gốc. Cách này không sửa tại chỗ. Phải dùng slice assignment `orders[:] = [...]` hoặc ghi/ghi đè như trên để giữ object.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `remove_cancelled([GF1 DONE, GF2 CANCELLED, GF3 cancelled, GF4 DONE])` | Xóa `2`, còn `["GF1","GF4"]` | Xóa `2`, còn `["GF1","GF4"]` |
| `remove_cancelled([])` | Trả `0`, list `[]` | Trả `0`, list `[]` |
| `remove_cancelled([A DONE])` | Trả `0`, list giữ `A DONE` | Trả `0`, list giữ `A DONE` |
| `remove_cancelled([A CANCELLED, B cancelled])` | Trả `2`, list `[]` | Trả `2`, list `[]` |
| `keep_last([1,2,3], 5)`, rồi `3`, `1`, `0`, `-4` | `0->[1,2,3]`; `0->[1,2,3]`; `2->[3]`; `3->[ ]` | `0->[1,2,3]`; `0->[1,2,3]`; `2->[3]`; `3->[ ]` |
| `cleanup_message(ORDERS, 3)` | `"Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn."`, list `[GF4,GF5,GF7]` | `"Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn."`, list `[GF4,GF5,GF7]` |
| `200.000 đơn`, `k=1000` | Xóa `66667`, bỏ `132333`, còn `1000`; đầu `GF198500`, cuối `GF199999` | Xóa `66667`, bỏ `132333`, còn `1000`; đầu `GF198500`, cuối `GF199999` |

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ (vòng lặp + `remove`) | Trung bình `O(n²)`; xấu khi các phần tử hủy nhiều và gọi `remove` tiếp | `O(1)` phần nhớ phụ |
| `remove_cancelled`, dùng hai chỉ số | `O(n)` | `O(1)` |
| `keep_last`, dời `k` phần tử cuối rồi cắt đuôi | `O(k)` hoặc `O(n)` khi `k=n`/`k<=0`; so theo `n` là `O(n)` | `O(1)` |
| `cleanup_message` | `O(n+k)` tối đa `O(n)` | `O(1)` |
