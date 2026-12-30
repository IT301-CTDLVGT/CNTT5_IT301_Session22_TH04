"""Chương trình menu dòng lệnh nhập lô mã đơn Ahamove. Chạy: python main.py"""
from nhap_lo import make_stock, normalize, parse_batch, first_duplicate, import_batch, position_of


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def read_batch():
    """Đọc chuỗi lô mã từ bàn phím, tách và chuẩn hóa; trả về list mã hoặc None nếu lỗi."""
    raw_batch = input("Các mã (cách nhau bởi dấu phẩy): ")
    try:
        return parse_batch(raw_batch)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return None


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>". Giữ tập known và từ điển positions song song với list stock."""
    # Khởi tạo 3 cấu trúc dữ liệu đồng bộ: list lưu thứ tự, set kiểm tra tồn tại, dict tra vị trí
    stock = make_stock()
    known = set(stock)
    positions = {code: pos for pos, code in enumerate(stock, 1)}

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            # In toàn bộ mã đã nhập theo thứ tự (tính từ 1)
            for pos, code in enumerate(stock, 1):
                print(f"{pos}. {code}")
            print(f"Có {len(stock)} mã")

        elif choice == "2":
            # Kiểm tra trùng lặp trong lô (không làm thay đổi dữ liệu hệ thống)
            codes = read_batch()
            if codes is not None:
                duplicate = first_duplicate(codes)
                if duplicate is None:
                    print(f"Lô {len(codes)} mã: không có mã lặp")
                else:
                    first_pos, dup_pos = duplicate
                    dup_code = codes[dup_pos - 1]
                    print(f"Lô {len(codes)} mã: mã thứ {dup_pos} lặp lại mã thứ {first_pos} ({dup_code})")

        elif choice == "3":
            # Nhập lô mã mới vào hệ thống, đồng bộ lại từ điển positions
            codes = read_batch()
            if codes is not None:
                old_count = len(stock)
                added_count, skipped_codes = import_batch(stock, known, codes)
                for pos in range(old_count + 1, len(stock) + 1):
                    positions[stock[pos - 1]] = pos

                print(f"Đã nhập {added_count} mã, bỏ {len(skipped_codes)} mã trùng")
                if skipped_codes:
                    print("Mã bị bỏ: " + ", ".join(skipped_codes))

        elif choice == "4":
            # Tra vị trí của một mã đơn bằng từ điển positions (O(1))
            raw_code = input("Nhập mã đơn cần tra: ")
            try:
                pos = position_of(positions, raw_code)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                code = normalize(raw_code)
                if pos is None:
                    print(f"Chưa có mã {code}")
                else:
                    print(f"Mã {code} ở vị trí {pos}")

        elif choice == "5":
            print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
