"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    write_index = 0
    removed = 0

    # Đọc từng phần tử một lần; ghi lại các đơn chưa hủy.
    for order in orders:
        if is_cancelled(order[1]):
            removed += 1
        else:
            orders[write_index] = order
            write_index += 1

    # Cắt phần thừa ở đuôi sau lần ghi cuối cùng.
    if removed:
        orders[write_index:] = []
    return removed


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    original_count = len(orders)

    if k <= 0:
        removed = original_count
        if removed:
            orders[:] = []
        return removed

    if k >= original_count:
        return 0

    removed = original_count - k
    start = original_count - k

    # Mỗi vị trí đầu nhận một phần tử từ vùng chưa ghi đè ở cuối.
    for write_index in range(k):
        orders[write_index] = orders[start + write_index]

    # Cắt bỏ phần thừa sau k phần tử mới nhất.
    orders[k:] = []
    return removed


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    removed_cancelled = remove_cancelled(orders)
    removed_old = keep_last(orders, k)
    return (
        f"Đã xóa {removed_cancelled} đơn hủy, "
        f"bỏ {removed_old} đơn cũ, còn {len(orders)} đơn."
    )


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])
