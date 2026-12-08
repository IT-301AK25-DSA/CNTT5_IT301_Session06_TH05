# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Thao tác | Đầu vào | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sao kê (`latest_first`) | `txs: list`, `k: int` | List `k` giao dịch gần nhất, **mới nhất trước**; `k` lớn hơn lịch sử thì trả tất cả | Lịch sử rỗng: trả `[]`, không in gì; `k` không phải số nguyên dương: `Số giao dịch phải là số nguyên dương` |
| 2. Ghi giao dịch (`add_tx`) | `content: str`, `amount_text: str` | Thêm `[mã, nội dung, tiền]` vào cuối; mã `MB` + số thứ tự (ít nhất 3 chữ số) | `Nội dung không được để trống`; `Số tiền phải là số nguyên khác 0 (âm là tiền ra)` |
| 3. Mốc dung lượng (`capacity_steps`) | `n: int` (1–100) | List `(số phần tử, getsizeof)` tại lúc đầu và mỗi lần dung lượng đổi | `Số phần tử phải là số nguyên từ 1 đến 100` |
| 4. Đo (`benchmark`) | `sizes`, `number` | List `(n, ms bản cũ, ms bản mới)` | — |
| Menu chính | chuỗi `1`–`5` | Chạy chức năng; `5` in `Cảm ơn quý khách đã sử dụng MB Bank!` | Khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Định dạng in: `<mã> | <nội dung> | <+/-tiền>` (ví dụ `MB005 | Tiền nhà | -4.500.000đ`); ghi đơn in
`Đã ghi <mã>: <+/-tiền>.`

## 2. Luồng chương trình

```plaintext
txs = make_txs()
lặp mãi:
    in menu chính, đọc lựa chọn
    1 → đọc k → latest_first(txs, k) → in từng dòng "mã | nội dung | tiền"
    2 → đọc nội dung, số tiền → add_tx → in "Đã ghi <mã>: <tiền>."
    3 → đọc n → capacity_steps(n) → in bảng "số phần tử | getsizeof (byte)"
    4 → benchmark(SIZES) → in bảng "n | insert(0) (ms) | đọc từ cuối (ms)"
    5 → in lời cảm ơn, thoát
    khác → "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    ValueError → in "Lỗi: <thông báo>" và tiếp tục vòng lặp
```

## 3. `insert(0)` và đọc từ cuối

`statement_slow` dựng sao kê bằng cách chèn từng giao dịch vào **đầu** list. Khi chèn phần tử thứ `i`
(0-based), list đang có `i` phần tử nên mọi phần tử cũ phải dịch sang phải 1 ô:

```plaintext
tổng số lần dịch = 0 + 1 + 2 + ... + (n − 1) = n(n − 1)/2 = O(n²)
với n = 80.000: 80.000 × 79.999 / 2 ≈ 3,2 tỉ lượt dịch
```

`latest_first` thì đọc chỉ số từ `len(txs) - 1` lùi về đầu và `append` vào cuối list kết quả: **không lần nào
phải dịch phần tử**, chi phí O(n) (chỉ lấy `k` phần tử nên thực tế O(k)).

Máy đo: Python 3.15.2 (64-bit), Windows; `benchmark(..., number=1)`, mỗi ô là một lần chạy:

| n | insert(0) (ms) | Đọc từ cuối (ms) | Tỉ lệ |
|---|---|---|---|
| 20.000 | 37,7 | 0,35 | ~108 lần |
| 40.000 | 155,4 | 0,90 | ~173 lần |
| 80.000 | 631,5 | 2,13 | ~296 lần |

Khi `n` gấp đôi: bản cũ tăng **~4,1 lần** và **~4,1 lần** (đúng dạng bậc hai O(n²)); bản mới tăng
**~2,5 lần** và **~2,4 lần** (gần bậc một O(n); phần dư do đo thời gian ngắn và tạo list dữ liệu).

## 4. Mốc dung lượng list (n = 40)

`capacity_steps(40)` trên máy đo:

| Số phần tử | getsizeof (byte) | Tăng thêm (byte) |
|---|---|---|
| 0 | 56 | — |
| 1 | 88 | 32 |
| 5 | 120 | 32 |
| 9 | 184 | 64 |
| 17 | 248 | 64 |
| 25 | 312 | 64 |
| 33 | 376 | 64 |

Các mốc đổi nằm ở **1, 5, 9, 17, 25, 33** phần tử: list cấp dư chỗ nên không phải lần `append` nào cũng xin
vùng nhớ mới; mỗi lần đổi vùng, `getsizeof` nhảy thêm 32 hoặc 64 byte (một khối các ô 8 byte). Tổng quát,
Python nhân vùng chứa lên khoảng 1,125 lần (làm tròn theo cấp), nên số lần chép lại là O(log n) và tổng số ô
phải chép ≤ 2n.

**Vì sao `append` tính trung bình vẫn nhanh** dù thỉnh thoảng phải chép sang vùng nhớ mới: lần chép có chi phí
O(số phần tử hiện có), nhưng các lần chép thưa dần theo cấp số nhân. Cộng chi phí trên toàn bộ n lần `append`:
`n + n/2 + n/4 + ... < 2n` phép chép → trung bình **O(1)** cho mỗi lần thêm (chi phí khấu trừ).

## 5. Độ phức tạp

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `statement_slow(txs)` | O(n²) — mỗi lần chèn đầu dịch cả list | O(n) cho list kết quả |
| `latest_first(txs, k)` | O(k) | O(k) cho list trả về |
| `add_tx` | O(1) (append khấu trừ) | O(1) |
| `capacity_steps(n)` | O(n) | O(số mốc) |
| `benchmark(sizes, number)` | O(số n × number × n²) do bản cũ chi phối | O(max n) |

Đã kiểm chứng bằng `python kiem_tra.py`: **6/6 mục đạt**, gồm sao kê 300.000 giao dịch dưới 1 giây.
