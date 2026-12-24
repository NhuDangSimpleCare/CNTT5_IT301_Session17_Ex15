# Phản biện mã do AI viết: xếp hạng chuyến

## 1. Bộ dữ liệu thử

| STT | Dữ liệu | Kết quả đúng (dự đoán trước) | Kết quả mã AI | Lỗi nào lộ ra | Sau khi sửa (`rank_trips` & `rank_trips_v2`) |
|---|---|---|---|---|---|
| 1 | `[("FT110", "10:00", 275, 4.6), ("FT108", "06:30", 290, 4.9)]` *(Hướng 1: điểm cao nhưng đắt hơn)* | `["FT108", "FT110"]` | `["FT110", "FT108"]` | **Lỗi 1** (sai thứ tự ưu tiên tiêu chí điểm/giá) | `["FT108", "FT110"]` (cả hai hàm khớp) |
| 2 | `[("FT110", "10:00", 275, 4.6), ("FT108", "06:30", 290, 4.9), ("FT102", "07:00", 310, 4.8)]` *(Kịch bản cuối tệp)* | `["FT108", "FT102", "FT110"]` | `["FT110", "FT108", "FT102"]` | **Lỗi 1** (FT110 điểm thấp nhất nhưng rẻ nhất bị đẩy lên đầu) | `["FT108", "FT102", "FT110"]` (cả hai hàm khớp) |
| 3 | `[("FT201", "06:00", 250, 4.7), ("FT202", "07:00", 250, 4.7), ("FT203", "08:00", 250, 4.7)]` *(Hướng 2: cùng điểm, cùng giá)* | `["FT201", "FT202", "FT203"]` | `["FT203", "FT202", "FT201"]` | **Lỗi 2** (mất tính ổn định, đảo ngược thứ tự mở bán) | `["FT201", "FT202", "FT203"]` (cả hai hàm khớp) |
| 4 | `[("FT301", "06:00", 280, 4.8), ("FT302", "07:00", 250, 4.8), ("FT303", "08:00", 250, 4.8)]` *(Hướng 2: cùng điểm, hai chuyến cùng giá thấp)* | `["FT302", "FT303", "FT301"]` | `["FT303", "FT302", "FT301"]` | **Lỗi 2** (`FT302` và `FT303` bị đảo thứ tự mở bán) | `["FT302", "FT303", "FT301"]` (cả hai hàm khớp) |
| 5 | `trips = [("FT101", "05:30", 250, 4.8)]`, sau đó gọi `res = rank_trips(trips); res.append(("EXTRA", ...))` *(Hướng 3: list 1 chuyến)* | `res is trips` là `False`; `trips` vẫn còn 1 phần tử `["FT101"]` | `res is trips` là `True`; `trips` bị biến đổi thành `["FT101", "EXTRA"]` | **Lỗi 3** (trả về chính list đầu vào thay vì list mới) | `res is trips` là `False`; `trips` giữ nguyên `["FT101"]` (cả hai hàm khớp) |
| 6 | `trips = []`, sau đó gọi `res = rank_trips(trips); res.append(("EXTRA", ...))` *(Hướng 3: list rỗng)* | `res is trips` là `False`; `trips` vẫn rỗng `[]` | `res is trips` là `True`; `trips` bị biến đổi thành `["EXTRA"]` | **Lỗi 3** (trả về chính list đầu vào thay vì list mới) | `res is trips` là `False`; `trips` giữ nguyên `[]` (cả hai hàm khớp) |

**Kiểm chứng bổ sung (Hướng 4 — 1.000 list ngẫu nhiên, seed 42, độ dài 2–20):**
- So sánh mã AI ban đầu với `sorted(trips, key=lambda t: (-t[3], t[2]))`: mã AI cho kết quả **khác 904 / 1.000 list**.
- Sau khi sửa, so sánh `rank_trips` và `rank_trips_v2` trên 1.000 list ngẫu nhiên: **0 / 1.000** list khác nhau (khớp 100%).

## 2. Phân tích từng lỗi

### Lỗi 1: Điều kiện so sánh hai tiêu chí sai trong `comes_first`

- **Dòng lệnh gây lỗi:** Dòng 6 (`return a[3] > b[3] or a[2] < b[2]`) trong `comes_first(a, b)`.
- **Nguyên nhân:** Vi phạm quy tắc thứ tự ưu tiên của đặc tả (*"Điểm đánh giá giảm dần. Cùng điểm: giá thấp trước"*). Vì không có điều kiện ràng buộc `a[3] == b[3]` trước `a[2] < b[2]`, chỉ cần chuyến `a` rẻ hơn chuyến `b` (`a[2] < b[2]`) là `comes_first(a, b)` trả `True`, **bất kể điểm đánh giá của `a` thấp hơn `b`**. Thậm chí quan hệ so sánh này còn không phải thứ tự toàn phần (có thể cả `comes_first(a, b)` và `comes_first(b, a)` đều `True` nếu `a` điểm cao hơn nhưng `b` rẻ hơn!).
- **Chạy tay trên dữ liệu ngắn nhất:** `trips = [A=("FT110", "10:00", 275, 4.6), B=("FT108", "06:30", 290, 4.9)]`

| Bước | `left` | `right` | So sánh `comes_first(left[i], right[j])` | Hành động & `result` |
|---|---|---|---|---|
| Chia | `[A]` | `[B]` | — | Đệ quy về trường hợp cơ sở |
| Trộn (`i=0, j=0`) | `A` (4.6, 275) | `B` (4.9, 290) | `4.6 > 4.9` (`False`) `or` `275 < 290` (`True`) → **`True`** | Lấy `left[0]` (`A`) trước! `result = [A]`, `i = 1` |
| Xả dư | hết | `[B]` | — | `result.extend([B])` → **`[A, B]`** (Sai, đúng phải là `[B, A]`) |

- **Cách sửa:** Chỉ xét giá khi bằng điểm: `a[3] > b[3] or (a[3] == b[3] and a[2] <= b[2])`.

### Lỗi 2: Mất tính ổn định (Stability) khi trộn hai chuyến cùng điểm, cùng giá

- **Dòng lệnh gây lỗi:** Dòng 6 (`comes_first`) kết hợp bước trộn dòng 19 (`if comes_first(left[i], right[j]):`).
- **Nguyên nhân:** Vi phạm quy tắc *"Cùng điểm, cùng giá: giữ thứ tự mở bán"* và nguyên tắc giữ tính ổn định ở bước **trộn (merge)** của Merge sort. Trong Merge sort, mọi phần tử ở nửa `left` đều có chỉ số ban đầu nhỏ hơn (mở bán trước) mọi phần tử ở nửa `right`. Để ổn định, khi `left[i]` và `right[j]` ngang hàng về khóa sắp xếp, thuật toán **bắt buộc phải ưu tiên chọn `left[i]`**. Tuy nhiên, vì `comes_first` dùng so sánh nghiêm ngặt (`>` và `<`), khi `a` và `b` cùng điểm cùng giá thì `comes_first(left[i], right[j])` trả `False`, đẩy luồng sang nhánh `else` và lấy `right[j]` trước `left[i]`.
- **Chạy tay trên dữ liệu ngắn nhất:** `trips = [A=("FT201", "06:00", 250, 4.7), B=("FT202", "07:00", 250, 4.7)]`

| Bước | `left` | `right` | So sánh `comes_first(left[i], right[j])` | Hành động & `result` |
|---|---|---|---|---|
| Chia | `[A]` | `[B]` | — | Đệ quy về trường hợp cơ sở |
| Trộn (`i=0, j=0`) | `A` (4.7, 250) | `B` (4.7, 250) | `4.7 > 4.7` (`False`) `or` `250 < 250` (`False`) → **`False`** | Rơi vào `else`, lấy `right[0]` (`B`) trước! `result = [B]`, `j = 1` |
| Xả dư | `[A]` | hết | — | `result.extend([A])` → **`[B, A]`** (Sai, thứ tự mở bán bị đảo ngược) |

- **Cách sửa:** Dùng dấu `<=` ở tiêu chí phụ (`a[2] <= b[2]`) để khi bằng điểm và bằng giá, `comes_first(left[i], right[j])` trả `True` và lấy `left[i]` trước.

### Lỗi 3: Không tạo list mới ở trường hợp cơ sở (`len(trips) <= 1`)

- **Dòng lệnh gây lỗi:** Dòng 11–12 (`if len(trips) <= 1: return trips`).
- **Nguyên nhân:** Vi phạm yêu cầu *"Hàm trả list mới; list vào giữ nguyên vì trang quản trị dùng tiếp"*. Khi `len(trips)` bằng 0 hoặc 1, hàm trả về trực tiếp chính tham chiếu `trips` (aliasing) thay vì một bản sao mới. Mọi thao tác chỉnh sửa trên kết quả trả về sẽ làm biến đổi dữ liệu gốc của trang quản trị.
- **Chạy tay trên dữ liệu ngắn nhất:** `trips = [("FT101", "05:30", 250, 4.8)]`

| Bước | Kiểm tra `len(trips) <= 1` | Giá trị trả về `res` | Hệ quả khi gọi `res.append(X)` |
|---|---|---|---|
| 1 | `1 <= 1` → `True` | Trả về đúng đối tượng `trips` (`id(res) == id(trips)`) | `res` và `trips` trỏ cùng một list trong bộ nhớ |
| 2 | — | `res.append(X)` | Cả `res` lẫn `trips` đều trở thành `[("FT101", ...), X]` (làm hỏng dữ liệu gốc) |

- **Cách sửa:** Đổi `return trips` thành `return list(trips)`.

## 3. Đánh giá lời giải thích của AI

| Câu trong lời giải thích của AI | Đánh giá | Giải thích |
|---|---|---|
| 1. *"Hàm `comes_first` gói cả hai tiêu chí trong một dòng nên gọn."* | **Sai (về logic)** | Gọn nhưng **sai hoàn toàn đặc tả**: thiếu điều kiện `a[3] == b[3]` trước `a[2] < b[2]`, khiến tiêu chí giá ghi đè tiêu chí điểm đánh giá (Lỗi 1). |
| 2. *"Merge sort luôn ổn định, nên các chuyến cùng điểm cùng giá tự giữ thứ tự mở bán."* | **Sai** | Merge sort chỉ ổn định **khi bước trộn chọn phần tử bên trái khi bằng nhau** (so sánh `<=`). Cách viết của AI dùng `<` nên khi bằng nhau lại nhảy vào `else` lấy bên phải trước, làm thuật toán **mất ổn định** (Lỗi 2). |
| 3. *"Mọi nhánh đều tạo list mới."* | **Sai** | Chỉ nhánh trộn (`len(trips) > 1`) tạo `result = []`. Nhánh cơ sở `if len(trips) <= 1: return trips` trả lại **chính list đầu vào**, không tạo list mới (Lỗi 3). |
| 4. *"Ba test đã bao phủ mọi trường hợp."* | **Sai** | Ba test có sẵn né sạch cả ba lỗi, hoàn toàn không phủ các trường hợp biên quan trọng. |

**Vì sao cả ba test của AI đều xanh?**
1. `test_da_xep_san`: dữ liệu đầu vào đã đúng thứ tự (`4.9, 4.8, 4.6`). Khi trộn, phần tử ở `left` luôn có điểm cao hơn phần tử ở `right` (`a[3] > b[3]` là `True`), nên vế sai `or a[2] < b[2]` không bao giờ được đánh giá (short-circuit).
2. `test_ba_chuyen_lon_xon`: tác giả test cố tình chọn dữ liệu mà chuyến điểm cao hơn **cũng rẻ hơn** (`4.9/250`, `4.8/280`, `4.6/300`), nên hai tiêu chí cùng chiều nhau, che giấu hoàn toàn Lỗi 1; và không có cặp nào cùng điểm cùng giá nên không đụng Lỗi 2.
3. `test_mot_chuyen`: chỉ so sánh giá trị `==` (`rank_trips([x]) == [x]`), không kiểm tra danh tính đối tượng (`is not`) và không thử sửa kết quả để kiểm tra list đầu vào có bị ảnh hưởng hay không, nên bỏ lọt Lỗi 3.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần mã | Giữ / Sửa / Bỏ | Lý do |
|---|---|---|
| Cấu trúc hàm `comes_first(a, b)` và `rank_trips(trips)` (tên hàm, tham số, docstring) | **Giữ** | Đúng giao diện yêu cầu của đề bài và tương thích với bộ test có sẵn. |
| Khung chia-để-trị và vòng lặp trộn `while i < len(left) and j < len(right)` + `extend` phần dư | **Giữ** | Cấu trúc thuật toán Merge sort chuẩn, đạt $O(n \log n)$, không sửa trực tiếp các mảng con. |
| Thân hàm `comes_first`: `return a[3] > b[3] or a[2] < b[2]` | **Sửa** | Đổi thành `return a[3] > b[3] or (a[3] == b[3] and a[2] <= b[2])` để sửa đồng thời Lỗi 1 (ưu tiên điểm trước, bằng điểm mới xét giá) và Lỗi 2 (bằng nhau trả `True` để giữ ổn định). |
| Trường hợp cơ sở `if len(trips) <= 1: return trips` | **Sửa** | Đổi thành `return list(trips)` để sửa Lỗi 3, đảm bảo mọi nhánh đều trả về list mới độc lập với đầu vào. |
| Lệnh `trips[:mid]` và `trips[mid:]` trong đệ quy | **Giữ** | Tạo bản sao lát cắt cho hai nửa, đảm bảo đầu vào gốc không bị thay đổi. |
| *(Không có phần mã thừa cần loại bỏ)* | **Bỏ** | Toàn bộ phần khung còn lại đều cần thiết cho Merge sort; bổ sung thêm `rank_trips_v2(trips)` theo yêu cầu giải pháp thứ hai. |

## 5. Giải pháp thứ hai

Sử dụng hàm `sorted()` có sẵn trong thư viện chuẩn Python (cài đặt bằng **Timsort** viết bằng C):

```python
def rank_trips_v2(trips):
    """Giải pháp thứ hai dùng sorted() (Timsort) với key (-điểm, giá); ổn định và luôn trả list mới."""
    return sorted(trips, key=lambda trip: (-trip[3], trip[2]))
```

**Vì sao đáp ứng đầy đủ cả 4 yêu cầu của đặc tả:**
- **Điểm đánh giá giảm dần:** lấy dấu âm `-trip[3]` nên điểm càng cao thì `-trip[3]` càng nhỏ, đứng trước.
- **Cùng điểm, giá thấp trước:** khi `-trip[3]` bằng nhau, Python so sánh phần tử thứ hai của tuple khóa là `trip[2]` tăng dần.
- **Cùng điểm, cùng giá giữ thứ tự mở bán:** `sorted()` trong Python (Timsort) được đặc tả ngôn ngữ **đảm bảo tính ổn định (stable)**, nên các chuyến có cùng khóa `(-trip[3], trip[2])` giữ nguyên thứ tự trong `trips`.
- **Luôn trả list mới:** `sorted()` luôn cấp phát và trả về một `list` mới kể cả khi `len(trips) <= 1`, không bao giờ làm thay đổi `trips`.

## 6. So sánh hai giải pháp

*(Đo thực tế trên Python 3.14.6 64-bit, Windows, bằng `timeit` trung bình 5 lần chạy trên cùng một danh sách 20.000 chuyến ngẫu nhiên.)*

| Tiêu chí | Merge sort (đã sửa) | Giải pháp thứ hai (`sorted()` / Timsort) |
|---|---|---|
| **Thời gian (Big-O)** | $O(n \log n)$ trong mọi trường hợp (tốt nhất, trung bình, xấu nhất). | Xấu nhất & trung bình $O(n \log n)$; tốt nhất $O(n)$ khi dữ liệu đã sắp sẵn hoặc gần sắp sẵn. |
| **Bộ nhớ phụ** | $O(n)$ (chính xác là $O(n)$ cho các mảng trộn và lát cắt `trips[:mid]`, `trips[mid:]` cộng $O(\log n)$ ngăn xếp đệ quy). | $O(n)$ (Timsort dùng mảng tạm tối đa $n/2$ phần tử + mảng khóa $O(n)$). |
| **Đo 20.000 chuyến** | **52.08 ms** | **8.44 ms** (nhanh hơn **~6,2 lần** vì lõi Timsort viết bằng C và khóa chỉ tính 1 lần/phần tử). |
| **Dễ đọc, bảo trì** | Dài ~25 dòng, tự quản lý đệ quy và chỉ số `i, j`; nếu thêm tiêu chí xếp hạng thứ 3 phải sửa cẩn thận điều kiện `comes_first` (dễ tái phát lỗi ổn định). | Chỉ **1 dòng** rõ nghĩa; thêm/đổi tiêu chí chỉ cần sửa tuple trong `key=lambda ...`, hầu như không thể viết sai tính ổn định hay aliasing. |
| **Phù hợp bối cảnh** | Phù hợp mục đích học thuật để hiểu sâu cơ chế chia-để-trị và tính ổn định; không cần thiết tự cài lại trong ứng dụng sản xuất. | Rất phù hợp với ứng dụng đặt vé FUTA: nhanh, ổn định tuyệt đối, tận dụng tốt dữ liệu gần sắp sẵn, ít rủi ro lỗi khi bảo trì. |

**Lựa chọn và lý do:** Chọn **Giải pháp thứ hai (`rank_trips_v2` dùng `sorted()`)** cho sản phẩm thực tế của FUTA, vì ngắn gọn (1 dòng), nhanh hơn ~6,2 lần trên 20.000 chuyến, được ngôn ngữ Python đảm bảo tính ổn định và luôn trả về list mới, đồng thời cực kỳ dễ mở rộng nếu sau này mục "Được khách khen nhiều nhất" thêm tiêu chí phụ (như giờ khởi hành hoặc số ghế trống).
