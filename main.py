"""Chương trình menu dòng lệnh soạn văn bản VNPT Smart Office. Chạy: python main.py"""
from soan_van_ban import FastEditor, make_editor, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPT SMART OFFICE - SOẠN VĂN BẢN =====")
    print("1. Xem văn bản")
    print("2. Thêm dòng")
    print("3. Sửa dòng")
    print("4. Xóa dòng")
    print("5. Hoàn tác")
    print("6. Làm lại")
    print("7. Đo bản cũ và bản mới")
    print("8. Thoát")


def show_text(editor):
    """In văn bản kèm số dòng."""
    lines = editor.lines()
    if not lines:
        print("(văn bản trống)")
    for number, line in enumerate(lines, start=1):
        print(f"{number}| {line}")


def show_benchmark():
    """In bảng thời gian chạy của bản cũ và bản mới."""
    print("n | bản cũ (ms) | bản mới (ms)")
    for n, slow_ms, fast_ms in benchmark(SIZES):
        print(f"{n} | {slow_ms:.1f} | {fast_ms:.1f}")


def handle(editor, choice):
    """Thực hiện một chức năng từ 1 đến 7."""
    if choice == "1":
        show_text(editor)
    elif choice == "2":
        print(f"Đã {editor.add_line(input('Nội dung: '))}.")
    elif choice == "3":
        index_text = input("Dòng số: ")
        text = input("Nội dung mới: ")
        print(f"Đã {editor.edit_line(index_text, text)}.")
    elif choice == "4":
        print(f"Đã {editor.delete_line(input('Dòng số: '))}.")
    elif choice == "5":
        print(f"Đã hoàn tác: {editor.undo()}.")
    elif choice == "6":
        print(f"Đã làm lại: {editor.redo()}.")
    elif choice == "7":
        show_benchmark()
    else:
        print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 8.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-8; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    editor = make_editor(FastEditor)
    try:
        while True:
            show_menu()
            choice = input("Chọn chức năng (1-8): ").strip()
            if choice == "8":
                break
            try:
                handle(editor, choice)
            except ValueError as error:
                print(f"Lỗi: {error}")
    except (EOFError, KeyboardInterrupt):
        print()   # Ctrl+D / Ctrl+C: thoát êm, không in Traceback
    print("Đã lưu văn bản. Tạm biệt!")


if __name__ == "__main__":
    main()
