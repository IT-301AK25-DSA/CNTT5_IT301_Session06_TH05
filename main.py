"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    txs = make_txs()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "5":
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break

        try:
            if choice == "1":
                k_text = input("Số giao dịch: ").strip()
                if not k_text.isascii() or not k_text.isdigit() or int(k_text) < 1:
                    raise ValueError("Số giao dịch phải là số nguyên dương")
                rows = latest_first(txs, int(k_text))
                for code, content, amount in rows:   # mới nhất in trước
                    print(f"{code} | {content} | {money(amount)}")
            elif choice == "2":
                content = input("Nội dung: ")
                amount_text = input("Số tiền (âm là tiền ra): ")
                tx = add_tx(txs, content, amount_text)
                print(f"Đã ghi {tx[0]}: {money(tx[2])}.")
            elif choice == "3":
                n_text = input("Số phần tử: ").strip()
                if not n_text.isascii() or not n_text.isdigit():
                    raise ValueError("Số phần tử phải là số nguyên từ 1 đến 100")
                steps = capacity_steps(int(n_text))
                print("số phần tử | getsizeof (byte)")
                for count, size in steps:
                    print(f"{count} | {size}")
            elif choice == "4":
                rows = benchmark(SIZES, number=1)   # số lần đo 1 cho menu chạy nhanh
                print("n | insert(0) (ms) | đọc từ cuối (ms)")
                for n, old_ms, new_ms in rows:
                    print(f"{n} | {old_ms:.1f} | {new_ms:.1f}")
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
