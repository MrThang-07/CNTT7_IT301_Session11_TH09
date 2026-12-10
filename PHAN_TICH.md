# Phân tích và thiết kế: soạn văn bản VNPT Smart Office

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem văn bản | không | Mỗi dòng dạng `<số>\| <nội dung>` | Văn bản rỗng: `(văn bản trống)` |
| 2. Thêm dòng | nội dung (str) | `Đã thêm dòng <i>.` | Trống hoặc trên 80 ký tự: `Lỗi: Nội dung dòng phải có từ 1 đến 80 ký tự` |
| 3. Sửa dòng | số dòng (str), nội dung (str) | `Đã sửa dòng <i>.` | Kiểm tra theo thứ tự: `Lỗi: Văn bản chưa có dòng nào`, rồi `Lỗi: Dòng phải từ 1 đến <n>`, rồi lỗi nội dung |
| 4. Xóa dòng | số dòng (str) | `Đã xóa dòng <i>.` | `Lỗi: Văn bản chưa có dòng nào`; `Lỗi: Dòng phải từ 1 đến <n>` |
| 5. Hoàn tác | không | `Đã hoàn tác: <mô tả>.` (dòng bị xóa về đúng vị trí, dòng bị sửa về nội dung cũ) | `Lỗi: Không có thao tác để hoàn tác` |
| 6. Làm lại | không | `Đã làm lại: <mô tả>.` | `Lỗi: Không có thao tác để làm lại` (kể cả khi vừa có thao tác mới sau hoàn tác) |
| 7. Đo | không (n = 500, 1000, 2000) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` | không có |
| 8. Thoát | không | `Đã lưu văn bản. Tạm biệt!` | không có |
| Menu | lựa chọn (str) | Chạy chức năng tương ứng | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 8.` |

Thao tác bị lỗi không làm thay đổi văn bản và lịch sử.

### Luồng chương trình

```
editor = make_editor(FastEditor)
lặp:
    in menu, đọc lựa chọn
    nếu lựa chọn = 8: thoát vòng lặp
    thử:
        đọc dữ liệu cần thiết, gọi phương thức của editor, in kết quả
        (lựa chọn khác 1-8: in "Lựa chọn không hợp lệ...")
    nếu có ValueError: in "Lỗi: <thông báo>"
in "Đã lưu văn bản. Tạm biệt!"
```

Văn bản chỉ nằm trong bộ nhớ; chương trình không ghi ra tệp, câu "Đã lưu văn bản" là thông báo theo đề.

## 2. Phân tích SlowEditor

Lưu ý: tệp khởi đầu gọi `self._commit` nhưng không định nghĩa hàm này. Em bổ sung `_commit` (bỏ các bản chụp phía sau vị trí hiện tại, thêm bản chụp mới), các phần khác của `SlowEditor` giữ nguyên.

| Thao tác | Số phần tử bị chép (văn bản n dòng) | Bộ nhớ giữ lại |
|---|---|---|
| Thêm dòng | n | thêm 1 bản chụp n + 1 phần tử |
| Sửa dòng | n | thêm 1 bản chụp n phần tử |
| Xóa dòng | n (sau đó dồn các phần tử phía sau) | thêm 1 bản chụp n - 1 phần tử |
| Hoàn tác, làm lại | 0 (chỉ đổi chỉ số `_at`) | không đổi |
| `lines()` | n | không giữ thêm |

Sau m thao tác trên văn bản khoảng n dòng, bộ nhớ giữ khoảng (m + 1) bản chụp, tức O(m·n) tham chiếu. Các chuỗi không bị nhân bản, nhưng mỗi bản chụp là một list tham chiếu riêng.

Tổng cho `workload(n)`:

- n lần thêm: chép 0 + 1 + ... + (n - 1) = n(n - 1)/2
- n lần sửa: chép n · n = n²
- Hoàn tác, làm lại: 0
- `lines()` cuối cùng: n

Tổng = (3n² + n)/2 phần tử, **Big-O: O(n²)** cả thời gian lẫn bộ nhớ. Với n = 1.000 là 1.500.500 phần tử; n = 2.000 là 6.001.000 phần tử (gấp khoảng 4 lần).

## 3. Thiết kế FastEditor và số đo

Chỉ giữ **một** văn bản `_lines` và hai ngăn xếp `_undo_stack`, `_redo_stack`. Mỗi thao tác nhớ bộ `(vị trí, dòng cũ, dòng mới, mô tả)`, vị trí đếm từ 0:

| Thao tác | dòng cũ | dòng mới | Hoàn tác |
|---|---|---|---|
| Thêm | None | nội dung | xóa dòng ở vị trí đó |
| Sửa | nội dung cũ | nội dung mới | ghi lại nội dung cũ |
| Xóa | nội dung cũ | None | chèn lại đúng vị trí |

Hoàn tác là đổi "mới thành cũ", làm lại là đổi "cũ thành mới", nên dùng chung một hàm `_change`. Thao tác mới sẽ xóa `_redo_stack`.

### Hai ngăn xếp sau các thao tác mẫu

Ký hiệu: T1, T2, T3 là ba lần thêm của văn bản mẫu; S2 = sửa dòng 2; X1 = xóa dòng 1; T4 = thêm "Trân trọng.". Đỉnh ngăn xếp ở bên phải.

```
Bước                 _undo_stack              _redo_stack    Số dòng
Văn bản mẫu          [T1, T2, T3]             []             3
Sửa dòng 2           [T1, T2, T3, S2]         []             3
Xóa dòng 1           [T1, T2, T3, S2, X1]     []             2
Hoàn tác             [T1, T2, T3, S2]         [X1]           3
Hoàn tác             [T1, T2, T3]             [X1, S2]       3
Làm lại              [T1, T2, T3, S2]         [X1]           3
Thêm "Trân trọng."   [T1, T2, T3, S2, T4]     []             4
```

Ví dụ: S2 = `(1, "Kính gửi: Phòng Kế hoạch", "Kính gửi: Phòng Kỹ thuật", "sửa dòng 2")`.

### Big-O

| Thao tác | Thời gian |
|---|---|
| Thêm, sửa, hoàn tác/làm lại của thêm và sửa | O(1) (trung bình khấu hao) |
| Xóa, hoàn tác/làm lại của xóa | O(n) trong trường hợp xấu, vì list phải dồn các phần tử; xóa dòng cuối là O(1) |
| `lines()` | O(n) |

Bộ nhớ: O(n + m), mỗi thao tác chỉ thêm một bộ nhỏ. `workload(n)`: O(n).

### Số đo chức năng 7

Phiên bản Python, máy đo: Python 3.13.18, Linux, Intel Xeon 2.30GHz, 2 nhân (máy ảo trên đám mây). Mỗi số là lần nhanh nhất trong 3 lần chạy.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 1.6 | 0.5 |
| 1.000 | 7.3 | 1.0 |
| 2.000 | 26.2 | 2.2 |

Khi n tăng gấp đôi, bản cũ tăng khoảng 3,6 đến 4,6 lần (gần O(n²)), bản mới tăng khoảng 2 lần (O(n)).

## Nghiên cứu mở rộng

### Memento và Command

| Cách | Ý tưởng | Ưu điểm | Nhược điểm |
|---|---|---|---|
| Memento (lưu trạng thái) | Chụp trạng thái, khi hoàn tác thì khôi phục | Đơn giản, khó sai; không cần viết thao tác ngược; không lộ cấu trúc bên trong đối tượng | Tốn RAM nếu chụp thường xuyên; phải quản lý việc bỏ các bản cũ |
| Command (lưu thao tác) | Mỗi thao tác là một đối tượng/bản ghi, biết cách hoàn tác | Ít bộ nhớ nếu lưu thao tác ngược; dễ gom nhóm, mở rộng | Code phức tạp hơn; mỗi loại thao tác phải có thao tác ngược đúng, có trường hợp khó làm |

Command không bắt buộc lưu thao tác ngược: nó cũng có thể lưu bản sao trạng thái (kết hợp với Memento) trước khi chạy. `SlowEditor` theo hướng Memento; `FastEditor` theo hướng Command với thao tác ngược.

Trình soạn thảo thật thường lấy thao tác làm chính. Ví dụ module history của ProseMirror lưu các bước đảo ngược thay vì chụp cả tài liệu, gom các thay đổi liên tiếp thành một lần hoàn tác (mặc định tách nhóm sau 500 ms) và giới hạn lịch sử (mặc định 100 nhóm). Một cách kết hợp khác là lưu thao tác, kèm thỉnh thoảng một bản chụp làm mốc để khôi phục nhanh.

### Kết quả nghien_cuu.py

| n | Bản cũ (MB) | Bản mới (MB) |
|---|---|---|
| 1.000 | 12.47 | 0.49 |
| 2.000 | 48.67 | 0.86 |

n tăng gấp đôi thì bộ nhớ đỉnh của bản cũ tăng 3,9 lần (O(n²)), bản mới tăng 1,8 lần (O(n)). Ở n = 2.000, bản cũ dùng nhiều hơn khoảng 57 lần.

### Nguồn đã đọc

Có dùng AI (Claude) hỗ trợ.

1. Refactoring.Guru, Memento: https://refactoring.guru/design-patterns/memento
2. Refactoring.Guru, Command: https://refactoring.guru/design-patterns/command
3. ProseMirror, mã nguồn history.ts (bản 1.5.0): https://cdn.jsdelivr.net/npm/prosemirror-history@1.5.0/src/history.ts
