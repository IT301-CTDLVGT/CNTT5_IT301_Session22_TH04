"""Nhập lô mã đơn giao hàng của Ahamove: phát hiện mã lặp bằng bảng băm, duyệt lô một lượt."""


def make_stock():
    """Có sẵn. Các mã đơn đã có trong hệ thống (list theo thứ tự nhập)."""
    return ["AH000101", "AH000102", "AH000105", "AH000109", "AH000112"]


def normalize(text):
    """Có sẵn. Chuẩn hóa mã đơn: bỏ khoảng trắng, viết hoa; mã đúng có dạng AH và 6 chữ số, sai thì báo lỗi."""
    code = text.strip().upper()
    if len(code) != 8 or code[:2] != "AH" or not code[2:].isdigit():
        raise ValueError("Mã đơn không hợp lệ: " + text.strip())
    return code


def parse_batch(text):
    """Tách chuỗi "AH000201, ah000202" thành list mã ĐÃ chuẩn hóa, giữ thứ tự và giữ cả mã lặp. Không có mã nào thì báo lỗi."""
    codes = []
    # Tách theo dấu phẩy, bỏ qua các phần tử rỗng giữa hai dấu phẩy liên tiếp
    for raw_part in text.split(","):
        if not raw_part.strip():
            continue
        codes.append(normalize(raw_part))

    if not codes:
        raise ValueError("Lô không có mã nào")

    return codes


def first_duplicate(codes):
    """Lần lặp ĐẦU TIÊN gặp khi duyệt codes từ trái sang: trả (vị trí lần đầu, vị trí lặp), vị trí tính từ 1; không lặp trả None. Duyệt một lượt."""
    # Lưu vị trí (tính từ 1) mà mỗi mã xuất hiện lần đầu tiên
    seen_positions = {}
    for current_pos, code in enumerate(codes, 1):
        if code in seen_positions:
            return (seen_positions[code], current_pos)
        seen_positions[code] = current_pos

    return None


def import_batch(stock, known, codes):
    """Nhập lô: mã chưa có (kể cả so với các mã đứng trước trong cùng lô) được thêm vào cuối stock và vào tập known; trả (số mã đã thêm, list mã bị bỏ theo thứ tự gặp)."""
    added_count = 0
    skipped_codes = []

    # Tra cứu O(1) trên tập known; mã mới được ghi ngay để phát hiện trùng ngay trong cùng lô
    for code in codes:
        if code in known:
            skipped_codes.append(code)
        else:
            stock.append(code)
            known.add(code)
            added_count += 1

    return (added_count, skipped_codes)


def position_of(positions, text):
    """positions là từ điển mã -> số thứ tự trong hệ thống (từ 1). Trả số thứ tự của mã (đã chuẩn hóa) hoặc None. Không duyệt list."""
    # Chuẩn hóa mã rồi tra trực tiếp bằng khóa trên từ điển
    code = normalize(text)
    return positions.get(code)
